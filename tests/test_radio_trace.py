import contextlib
import io
import json
from itertools import count
from pathlib import Path
import signal
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import Mock,patch

from tools.radio_trace import analyze_capture,compare_phases
from tools import capture_radio,capture_connection,host_connection_timeout

SELECTED={'id':'12345678','address':'AA:BB:CC:DD:EE:FF','firmware':'2.05'}
ADDRESS=bytes.fromhex('ffeeddccbbaa')
PAYLOAD=bytes.fromhex('090205001234567800000064020000c9002602000000000000')


def ad(payload=PAYLOAD):return bytes([len(payload)+3,255])+bytes.fromhex('23ff')+payload


def event(kind=3,extended=False,address=ADDRESS,payload=PAYLOAD):
    data=ad(payload)
    if extended:
        report=struct.pack('<H',kind)+b'\0'+address+bytes([3,1,0,0,200])+bytes(9)+bytes([len(data)])
        parameters=bytes([13,1])+report+data
    else:parameters=bytes([2,1,kind,0])+address+bytes([len(data)])+data+bytes([200])
    return bytes([62,len(parameters)])+parameters


def trace(packet,monitor=False,index=0,drops=0):
    wire=packet if monitor else b'\4'+packet
    flags=(index<<16)|3 if monitor else 3
    return b'btsnoop\0'+struct.pack('>II',1,2001 if monitor else 1002)+struct.pack('>IIIIQ',len(wire),len(wire),flags,drops,0x00dcddb30f2f8000)+wire


class RadioTraceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.path=self.root/'trace.btsnoop'

    def analyze(self,raw,index=0):
        self.path.write_bytes(raw);result=analyze_capture(self.path,SELECTED,index)
        self.assertEqual(self.path.read_bytes(),raw);return result

    def test_legacy_connectable_nonconnectable_and_response_are_distinct(self):
        for kind in range(5):
            result=self.analyze(trace(event(kind)))
            self.assertEqual(result['connectable_reports'],int(kind in (0,1)))
            self.assertEqual(result['nonconnectable_reports'],int(kind in (2,3)))
            self.assertEqual(result['scan_response_reports'],int(kind==4))
            self.assertEqual(result['primary_phy_codes'],[])

    def test_monitor_index_and_extended_phy(self):
        raw=trace(event(1,extended=True),monitor=True,index=2)
        result=self.analyze(raw,2);self.assertEqual(result['connectable_reports'],1)
        self.assertEqual(result['primary_phy_codes'],[3]);self.assertEqual(result['secondary_phy_codes'],[1])
        self.assertEqual(self.analyze(raw,0)['selected_reports'],0)

    def test_scan_response_is_not_a_connection_proof(self):
        result=self.analyze(trace(event(9,extended=True),monitor=True))
        self.assertEqual(result['scan_response_reports'],1);self.assertEqual(result['connectable_reports'],0)

    def test_unrelated_le_event_is_ignored(self):
        result=self.analyze(trace(bytes.fromhex('3e0111')))
        self.assertEqual(result['selected_reports'],0)

    def test_reserved_event_bits_remain_unknown(self):
        result=self.analyze(trace(event(0x8001,extended=True),monitor=True))
        self.assertEqual(result['unknown_reports'],1);self.assertEqual(result['connectable_reports'],0)
        good=self.analyze(trace(event(0)))
        self.assertEqual(compare_phases(result,good),'insufficient_evidence')

    def test_address_device_and_firmware_must_all_match(self):
        cases=[event(address=bytes(6)),event(payload=PAYLOAD[:4]+bytes.fromhex('23456789')+PAYLOAD[8:]),event(payload=b'\x09\x03\x00'+PAYLOAD[3:])]
        for packet in cases:self.assertEqual(self.analyze(trace(packet))['selected_reports'],0)

    def test_fragmented_or_dropped_capture_cannot_prove_button_window(self):
        incomplete=self.analyze(trace(event(33,extended=True),monitor=True))
        self.assertFalse(incomplete['capture_complete']);self.assertEqual(incomplete['selected_reports'],0)
        dropped=self.analyze(trace(event(),drops=1));self.assertFalse(dropped['capture_complete'])
        good=self.analyze(trace(event(0)))
        self.assertEqual(compare_phases(dropped,good),'insufficient_evidence')

    def test_phase_comparison_requires_observed_reports(self):
        baseline=self.analyze(trace(event(3)));button=self.analyze(trace(event(0)))
        self.assertEqual(compare_phases(baseline,button),'nonconnectable_before_button_connectable_after_button')
        self.assertEqual(compare_phases(button,button),'no_exclusive_button_window_demonstrated')
        empty=self.analyze(trace(event(address=bytes(6))))
        self.assertEqual(compare_phases(empty,button),'insufficient_evidence')

    def test_truncated_headers_packets_and_advertising_are_rejected(self):
        valid=trace(event())
        for raw in (valid[:8],valid[:30],valid[:-1],valid+bytes(5)):
            with self.assertRaises(ValueError):self.analyze(raw)
        packet=bytearray(event());packet[1]-=1
        with self.assertRaises(ValueError):self.analyze(trace(packet))

    def test_native_btmon_decodes_same_synthetic_reports(self):
        self.path.write_bytes(trace(event(3)))
        result=subprocess.run(['/usr/bin/btmon','--read',str(self.path),'--no-pager','--color','never'],capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,0);self.assertIn('ADV_NONCONN_IND',result.stdout)
        self.path.write_bytes(trace(event(1,extended=True),monitor=True))
        result=subprocess.run(['/usr/bin/btmon','--read',str(self.path),'--no-pager','--color','never'],capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,0);self.assertIn('Primary PHY: LE Coded',result.stdout)

    def test_collector_uses_only_own_passive_monitors_and_private_files(self):
        (self.root/'config').mkdir();(self.root/'private').mkdir()
        config={'schema_version':1,'enabled':True,'device':{**SELECTED,'name':'Synthetic'},'adapter':'hci0','save_interval_seconds':60}
        (self.root/'config/receiver.json').write_text(json.dumps(config))
        clock=count();children=[]
        class Monitor:
            def __init__(child,args,**kwargs):
                self.assertEqual(args[0],'/usr/bin/btmon');self.assertNotIn('--mgmt',args)
                path=Path(args[args.index('--write')+1]);path.write_bytes(trace(event(3 if path.stem=='baseline' else 0),monitor=True))
                child.returncode=None;child.signals=[];children.append(child)
            def poll(child):return child.returncode
            def send_signal(child,value):child.signals.append(value);child.returncode=0
            def wait(child,timeout=None):return child.returncode
        with patch('sys.argv',['capture_radio.py']),patch.object(capture_radio,'ROOT',self.root),patch('os.geteuid',return_value=0),patch('os.chown'),patch('signal.signal'),patch('time.monotonic',side_effect=lambda:next(clock)),patch('time.sleep'),patch('subprocess.Popen',Monitor),contextlib.redirect_stdout(io.StringIO()):
            capture_radio.main()
        self.assertEqual(len(children),2);self.assertTrue(all(child.signals==[signal.SIGINT] for child in children))
        folder=next((self.root/'private').iterdir());report=json.loads((folder/'report.json').read_text())
        self.assertEqual(report['comparison'],'nonconnectable_before_button_connectable_after_button')
        self.assertEqual(folder.stat().st_mode&0o777,0o700)
        self.assertTrue(all(path.stat().st_mode&0o777==0o600 for path in folder.iterdir()))
        self.assertNotIn(SELECTED['address'],json.dumps(report));self.assertNotIn(SELECTED['id'],json.dumps(report))

    def test_collector_refuses_unprivileged_capture(self):
        with patch('sys.argv',['capture_radio.py']),patch('os.geteuid',return_value=1000),self.assertRaises(SystemExit):capture_radio.main()

    def test_connection_capture_submits_only_one_settings_read_and_preserves_failure(self):
        for state,host_trial in [('done',False),('error',False),('done',True),('error',True)]:
            with self.subTest(state=state,host_trial=host_trial):
                root=self.root/(state+('-host' if host_trial else ''));(root/'config').mkdir(parents=True);(root/'private').mkdir()
                config={'schema_version':1,'enabled':True,'device':{**SELECTED,'name':'Synthetic'},'adapter':'hci0','save_interval_seconds':60}
                (root/'config/receiver.json').write_text(json.dumps(config));clock=count();posts=[];children=[]
                current={'ms':20000};writes=[]
                adapter=Mock();adapter.read.side_effect=lambda:current['ms']
                def set_timeout(value):writes.append(value);current['ms']=value
                adapter.write.side_effect=set_timeout
                def request(req,**kwargs):
                    if req.full_url.endswith('/status'):data={'version':capture_connection.VERSION}
                    elif req.full_url.endswith('/live'):data={'config':config,'state':'receiving','error':None}
                    elif req.full_url.endswith('/session'):data={'csrf_token':'synthetic-token'}
                    elif req.full_url.endswith('/device-settings/read'):
                        self.assertEqual(req.data,b'{}');self.assertEqual(req.get_method(),'POST');posts.append(req.full_url);data={'state':'running','started_at':'synthetic-start'}
                    elif req.full_url.endswith('/sync'):
                        data={'state':state if posts else 'idle','mode':'settings','started_at':'synthetic-start','phase':'finished','received':8 if state=='done' else 0,'expected':8,
                              'error':None if state=='done' else 'synthetic timeout','resume_error':None}
                    else:self.fail('Unexpected API request')
                    return io.BytesIO(json.dumps(data).encode())
                class Monitor:
                    def __init__(child,args,**kwargs):
                        self.assertEqual(args[0],'/usr/bin/btmon');Path(args[args.index('--write')+1]).write_bytes(trace(event(0),monitor=True))
                        child.returncode=None;child.signals=[];children.append(child)
                    def poll(child):return child.returncode
                    def send_signal(child,value):child.signals.append(value);child.returncode=0
                    def wait(child,timeout=None):return child.returncode
                with patch('sys.argv',['capture_connection.py']+(['--host-connect-timeout-ms','60000'] if host_trial else [])),patch.object(host_connection_timeout,'AdapterTimeout',return_value=adapter),patch.object(capture_connection,'ROOT',root),patch('os.geteuid',return_value=0),patch('os.chown'),patch('signal.signal'),patch('time.monotonic',side_effect=lambda:next(clock)),patch('time.sleep'),patch('subprocess.Popen',Monitor),patch('urllib.request.urlopen',side_effect=request),contextlib.redirect_stdout(io.StringIO()):
                    capture_connection.main()
                self.assertEqual(len(posts),1);self.assertEqual(len(children),1);self.assertEqual(children[0].signals,[signal.SIGINT])
                report=json.loads(next((root/'private').glob('connection-*/report.json')).read_text())
                self.assertEqual(report['read_state'],state);self.assertEqual(report['read_error'],state=='error')
                self.assertEqual(current['ms'],20000);self.assertEqual(writes,[60000,20000] if host_trial else [])
                if host_trial:self.assertTrue(report['host_timeout_trial']['restored'])
                else:self.assertIsNone(report['host_timeout_trial'])
                self.assertNotIn(SELECTED['address'],json.dumps(report));self.assertNotIn('synthetic-token',json.dumps(report))

    def test_connection_capture_refuses_existing_job_before_starting_monitor(self):
        (self.root/'config').mkdir();(self.root/'private').mkdir()
        config={'schema_version':1,'enabled':True,'device':{**SELECTED,'name':'Synthetic'},'adapter':'hci0','save_interval_seconds':60}
        (self.root/'config/receiver.json').write_text(json.dumps(config))
        def request(req,**kwargs):return io.BytesIO(json.dumps({'config':config} if req.full_url.endswith('/live') else {'state':'running'}).encode())
        with patch('sys.argv',['capture_connection.py']),patch.object(capture_connection,'ROOT',self.root),patch('os.geteuid',return_value=0),patch('urllib.request.urlopen',side_effect=request),patch('subprocess.Popen') as start,self.assertRaises(SystemExit):
            capture_connection.main()
        start.assert_not_called();self.assertEqual(list((self.root/'private').iterdir()),[])

    def test_host_trial_refuses_old_service_before_monitor_or_management(self):
        (self.root/'config').mkdir();(self.root/'private').mkdir()
        config={'schema_version':1,'enabled':True,'device':{**SELECTED,'name':'Synthetic'},'adapter':'hci0','save_interval_seconds':60}
        (self.root/'config/receiver.json').write_text(json.dumps(config))
        def request(req,**kwargs):
            if req.full_url.endswith('/live'):data={'config':config}
            elif req.full_url.endswith('/sync'):data={'state':'idle'}
            elif req.full_url.endswith('/status'):data={'version':'old'}
            else:self.fail('Unexpected API request')
            return io.BytesIO(json.dumps(data).encode())
        with patch('sys.argv',['capture_connection.py','--host-connect-timeout-ms','60000']),patch.object(capture_connection,'ROOT',self.root),patch('os.geteuid',return_value=0),patch('urllib.request.urlopen',side_effect=request),patch('subprocess.Popen') as start,patch.object(host_connection_timeout,'AdapterTimeout') as adapter,self.assertRaises(SystemExit):
            capture_connection.main()
        start.assert_not_called();adapter.assert_not_called()
        self.assertEqual(list((self.root/'private').iterdir()),[])
