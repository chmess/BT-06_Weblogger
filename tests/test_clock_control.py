import asyncio
import csv
import json
import tempfile
import unittest
from contextlib import asynccontextmanager
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock,Mock,patch

from backend.common.bt06_gatt import ProtocolError,ReadCommand,read_request
from backend.common.clock_control import clock_basis,clock_frame,clock_visibility,verify_clock
from backend.common.device_settings import DeviceSettingsStore
from backend.common.history_capture import decode_capture
from backend.common.history_store import HistoryStore
from backend.common.settings_commands import SAVE,FINISH,configuration_reply
from backend.linux.clock import ClockWorkflow,host_time_ready
from history_fixture import capture
from settings_fixture import observation
from test_history_jobs import config


def history_rows(base=2000):
    rows=capture();last=datetime(2024,3,31,0,50)
    calendar=last+timedelta(seconds=60)
    raw=bytes([calendar.year-base,calendar.month,calendar.day,calendar.hour,calendar.minute,calendar.second])
    rows[1]['DatenHex']=(b'\x26\x4c\x01\x01'+bytes.fromhex('16000210')+bytes(26)+b'#').hex()
    rows=[{'Richtung':'TX','DatenHex':read_request(ReadCommand.DEVICE_CLOCK).hex()},
          {'Richtung':'RX','DatenHex':(b'\x26\x72\x51\x01'+raw+b'#').hex()}]+rows
    for i,row in enumerate(rows):row['Hostzeit']=(datetime(2026,1,1,tzinfo=timezone.utc)+timedelta(milliseconds=i)).isoformat()
    return rows


def stopped(clock=None):
    sample=observation();sample['payloads']['log_status']=bytes.fromhex('16000205')+bytes(26)
    if clock:sample['payloads']['device_clock']=clock
    for row in sample['capture']:
        if row['Richtung']=='RX':
            raw=bytes.fromhex(row['DatenHex'])
            if raw[1:3]==b'\x4c\x01':row['DatenHex']=(raw[:4]+sample['payloads']['log_status']+b'#').hex()
            if raw[1:3]==b'\x72\x51':row['DatenHex']=(raw[:4]+sample['payloads']['device_clock']+b'#').hex()
    return sample


class ClockTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.store=HistoryStore(self.root/'data/history');self.serial=0
    def tearDown(self):self.temp.cleanup()
    def publish(self,rows):
        self.serial+=1;self.store=HistoryStore(self.root/f'history-{self.serial}')
        return self.store.publish('12345678',**decode_capture(rows))

    def test_unique_year_basis_from_independent_history_counter(self):
        for base in (1980,1980):
            with self.subTest(base=base):
                meta=self.publish(history_rows(base));proof=clock_basis(self.store,meta['logger'],meta['id'])
                self.assertEqual(proof['year_base'],base);self.assertEqual(proof['candidate_deltas_seconds'][str(base)],60)

    def test_stopped_old_or_missing_clock_never_establishes_basis(self):
        for variant in ('stopped','old','missing','duplicate'):
            rows=history_rows()
            if variant=='stopped':rows[3]['DatenHex']=(b'\x26\x4c\x01\x01'+bytes.fromhex('16000205')+bytes(26)+b'#').hex()
            if variant=='old':
                for row in rows[2:]:row['Hostzeit']=(datetime.fromisoformat(row['Hostzeit'])+timedelta(seconds=121)).isoformat()
            if variant=='missing':rows=rows[2:]
            if variant=='duplicate':rows=rows[:2]+[dict(r) for r in rows[:2]]+rows[2:]
            meta=self.publish(rows)
            with self.subTest(variant=variant),self.assertRaises(ProtocolError):clock_basis(self.store,meta['logger'],meta['id'])

    def test_tampered_original_blocks_basis(self):
        meta=self.publish(history_rows());path=self.store._folder(meta['logger'],meta['id'])/'capture.csv'
        path.write_text(path.read_text()+'x')
        with self.assertRaises(ValueError):clock_basis(self.store,meta['logger'],meta['id'])

    def test_fixed_clock_write_and_independent_getter_use_distinct_year_bases(self):
        frame,target=clock_frame(datetime(2024,2,29,0,2,3,tzinfo=timezone.utc),1980)
        self.assertEqual(frame,bytes.fromhex('2a0b43512c021d010203000023'))
        configuration_reply(frame,bytes.fromhex('2643510123'))
        for reply in ('2643350123','2643510323','264351010023'):
            with self.assertRaises(ProtocolError):configuration_reply(frame,bytes.fromhex(reply))
        self.assertEqual(verify_clock(bytes.fromhex('18021d010203'),2000,target,1),'2024-02-29T01:02:03')
        for raw,elapsed in ((bytes([4,2,29,1,2,3]),1),(bytes([24,2,28,1,2,3]),1),(bytes.fromhex('18021d010203'),11),(bytes.fromhex('18021d010203'),-1)):
            with self.assertRaises(ProtocolError):verify_clock(raw,2000,target,elapsed)

    def test_ambiguous_naive_or_out_of_range_time_blocks_frame(self):
        for instant in (datetime(2026,1,1),datetime(2026,10,25,0,30,tzinfo=timezone.utc),datetime(2100,1,1,tzinfo=timezone.utc),datetime(2026,3,29,0,59,30,tzinfo=timezone.utc)):
            with self.assertRaises(ProtocolError):clock_frame(instant,1980)
        for wrong_base in (True,2000):
            with self.assertRaises(ProtocolError):clock_frame(datetime.now(timezone.utc),wrong_base)

    def workflow(self):
        self.publish(history_rows())
        self.jobs=SimpleNamespace(start_task=lambda mode,operation:operation)
        self.receiver=SimpleNamespace(status=lambda:{'config':config(False)})
        @asynccontextmanager
        async def session(*args,**kwargs):
            if kwargs.get('identity_callback'):kwargs['identity_callback']({'device_id':'12345678','firmware':'2.05','recording':'gestoppt'})
            yield object()
        self.configuration=SimpleNamespace(session=session,full_history=AsyncMock(),send=AsyncMock())
        self.settings=DeviceSettingsStore(self.root/'data/device-settings')
        return ClockWorkflow(self.receiver,self.jobs,self.settings,self.store,self.configuration)

    def test_single_clock_write_readback_journal_and_consumed_token(self):
        for mismatch,initial,summary in ((False,False,False),(True,False,False),(False,True,False),(False,False,True)):
            with self.subTest(mismatch=mismatch,initial=initial,summary=summary):
                workflow=self.workflow();before=stopped();instant=datetime(2026,1,2,12,34,56,tzinfo=timezone.utc)
                frame,target=clock_frame(instant,1980);after=stopped(bytes([26,1,2,13,34,56]) if not mismatch else bytes([25,1,2,13,34,56]))
                if initial:
                    for sample in (before,after):
                        sample['payloads']['log_status']=bytes.fromhex('16000200')+bytes(26)
                        for row in sample['capture']:
                            if row['Richtung']=='RX' and row['DatenHex'].startswith('264c01'):
                                row['DatenHex']=(b'\x26\x4c\x01\x01'+sample['payloads']['log_status']+b'#').hex()
                    self.receiver.status=lambda:{'config':config(False),'latest':{'device_id':'12345678','firmware':'2.05','recording':'gestoppt'},'age_seconds':1}

                if summary:
                    after['payloads']['log_status']=bytes(8)
                    for row in after['capture']:
                        if row['Richtung']=='RX' and row['DatenHex'].startswith('264c01'):
                            row['DatenHex']=(b'\x26\x4c\x01\x01'+bytes(8)+b'#').hex()
                sent=[]
                async def send(client,raw,phase,journal):
                    sent.append((phase,raw));self.assertEqual(raw,{'clock':frame,'save':SAVE,'finish':FINISH}[phase])
                    journal.save(status='writing',may_have_changed=True);journal.note(phase,'TX',raw)
                    journal.note(phase,'RX',b'&'+raw[2:4]+b'\x01#')
                self.configuration.send.side_effect=send
                with patch('backend.linux.clock.host_time_ready'),patch('backend.linux.clock.retrieve_settings',new=AsyncMock(side_effect=[before,before,before,after])),patch.object(workflow,'protect',new=AsyncMock(return_value={'count':0})),patch('backend.linux.clock.datetime',wraps=datetime) as date:
                    date.now.return_value=instant
                    prepared=asyncio.run(workflow.prepare({'accept_unread_history_loss':True})(config(False),lambda *a,**k:None))
                    request={'token':prepared['token'],'confirm_clock_change':True,'confirm_history_loss':True}
                    operation=workflow.apply(request)
                    if mismatch:
                        with self.assertRaises(ProtocolError):asyncio.run(operation(config(False),lambda *a,**k:None))
                    else:self.assertEqual(asyncio.run(operation(config(False),lambda *a,**k:None))['kind'],'clock-verified')
                    self.assertEqual(self.configuration.send.await_count,3)
                    self.assertEqual([phase for phase,raw in sent],['clock','save','finish'])
                    with self.assertRaises(ValueError):workflow.apply(request)
                    journal=json.loads((workflow.root/'latest.json').read_text())
                    self.assertEqual(journal['status'],'uncertain' if mismatch else 'verified')
                    self.assertTrue(journal['readback_settings_capture'])
                    self.assertTrue(journal['before_settings_capture'])
                    self.assertEqual(prepared['setter_year_base'],1980)
                    self.assertEqual(journal['setter_year_base'],1980)
                    self.assertEqual(journal['year_basis']['year_base'],2000)
                    if initial:self.assertTrue(journal['initialization_status_accepted']);self.assertFalse(journal['recording_state_verified'])
                    if summary:self.assertFalse(journal['recording_state_verified'])

    def test_recording_or_foreign_selection_blocks_preparation(self):
        workflow=self.workflow()
        with patch('backend.linux.clock.host_time_ready'),patch('backend.linux.clock.retrieve_settings',new=AsyncMock(return_value=observation())):
            operation=workflow.prepare({'accept_unread_history_loss':True})
            with self.assertRaises(ProtocolError):asyncio.run(operation(config(False),lambda *a,**k:None))
            self.assertEqual(self.settings.latest('12345678')['values']['recording_code'],16)
            foreign=config(False);foreign['adapter']='hci1'
            with self.assertRaises(ProtocolError):asyncio.run(operation(foreign,lambda *a,**k:None))
        self.configuration.send.assert_not_called()

    def test_only_exact_scope_refusal_with_matching_stopped_status_is_accepted(self):
        workflow=self.workflow();before=stopped()
        for reply in ('266c000323','266c000523'):
            async def query(client,progress,on_failure):
                raws=[read_request(ReadCommand.LOG_STATUS),b'\x26\x4c\x01\x01'+before['payloads']['log_status']+b'#',read_request(ReadCommand.SELECT_ALL_HISTORY),bytes.fromhex(reply)]
                on_failure([{'Richtung':d,'DatenHex':r.hex()} for d,r in zip(['TX','RX','TX','RX'],raws)],'refused');raise ProtocolError('refused')
            with patch('backend.linux.clock.inventory',query):
                if reply=='266c000323':self.assertTrue(asyncio.run(workflow.protect(config(False),object(),lambda *a,**k:None,before))['unread_history_loss_accepted'])
                else:
                    with self.assertRaises(ProtocolError):asyncio.run(workflow.protect(config(False),object(),lambda *a,**k:None,before))

    def test_preparation_requires_literal_confirmation_and_selected_firmware(self):
        workflow=self.workflow()
        for value in ({},{'accept_unread_history_loss':1},{'accept_unread_history_loss':False}):
            with self.assertRaises(ValueError):workflow.prepare(value)
        with self.assertRaises(ProtocolError):workflow.evidence({'device':None})
        self.configuration.send.assert_not_called()

    def test_unsynchronized_host_blocks_before_job_or_bluetooth(self):
        workflow=self.workflow()
        with patch('backend.linux.clock.subprocess.run',return_value=SimpleNamespace(stdout='no\n')):
            with self.assertRaises(ProtocolError):workflow.prepare({'accept_unread_history_loss':True})
        self.configuration.send.assert_not_called()

    def test_present_history_is_fully_preserved_and_scope_changes_block(self):
        workflow=self.workflow();before=stopped();saved=self.store.snapshots()[0]
        transfer=decode_capture(history_rows());reply={'metadata':transfer['metadata'],'status':before['payloads']['log_status'],'capture':[]}
        self.configuration.full_history.return_value=saved
        with patch('backend.linux.clock.inventory',new=AsyncMock(side_effect=[reply,reply])):
            result=asyncio.run(workflow.protect(config(False),object(),lambda *a,**k:None,before))
            self.assertEqual(result['count'],3);self.assertFalse(result['unread_history_loss_accepted'])
        changed={**reply,'metadata':bytes(10)}
        with patch('backend.linux.clock.inventory',new=AsyncMock(side_effect=[reply,changed])):
            with self.assertRaises(ProtocolError):asyncio.run(workflow.protect(config(False),object(),lambda *a,**k:None,before))

    def test_expired_preparation_cannot_write(self):
        workflow=self.workflow();before=stopped()
        with patch('backend.linux.clock.host_time_ready'),patch('backend.linux.clock.retrieve_settings',new=AsyncMock(return_value=before)),patch.object(workflow,'protect',new=AsyncMock(return_value={'count':0})):
            prepared=asyncio.run(workflow.prepare({'accept_unread_history_loss':True})(config(False),lambda *a,**k:None))
        workflow.pending['deadline']=0
        with self.assertRaises(ValueError):workflow.apply({'token':prepared['token'],'confirm_clock_change':True,'confirm_history_loss':True})
        self.configuration.send.assert_not_called()

    def test_clock_job_modes_complete_with_normal_event_and_receiver_handling(self):
        from backend.linux.history_jobs import HistoryJobs
        from test_history_jobs import FakeReceiver
        receiver=FakeReceiver(False);events=Mock();settings=DeviceSettingsStore(self.root/'device-settings')
        jobs=HistoryJobs(receiver,self.store,settings,events)
        async def operation(config,progress):return {'kind':'clock-test','report':{'status':'verified'}}
        for mode in ('clock_prepare','clock_write'):
            jobs.start_task(mode,operation);jobs.worker.join(3)
            self.assertEqual(jobs.status()['state'],'done');self.assertIsNone(jobs.status()['error'])
        self.assertEqual(events.emit.call_count,2)

    def test_exact_initial_status_needs_fresh_inactive_advertising(self):
        sample=stopped();sample['payloads']['log_status']=bytes.fromhex('16000200')+bytes(26)
        inactive={'recording':'gestoppt','fresh':True}
        self.assertEqual(ClockWorkflow.stopped(sample,inactive)['recording_code'],0)
        for advertised in (None,{'recording':'gestoppt','fresh':False},{'recording':'zeichnet auf','fresh':True}):
            with self.assertRaises(ProtocolError):ClockWorkflow.stopped(sample,advertised)
        for raw in (bytes.fromhex('16000263')+bytes(26),bytes.fromhex('16000200')+bytes(25)+b'\x01',bytes(8)):
            sample['payloads']['log_status']=raw
            with self.assertRaises(ProtocolError):ClockWorkflow.stopped(sample,inactive)

    def test_initial_advertising_is_bound_to_fresh_selected_identity(self):
        workflow=self.workflow();identity={'device_id':'12345678','firmware':'2.05','recording':'gestoppt'}
        for age,changed in ((0,False),(91,False),(0,True)):
            latest={**identity,'device_id':'87654321'} if changed else dict(identity)
            self.receiver.status=lambda:{'config':config(False),'latest':latest,'age_seconds':age}
            self.assertEqual(workflow.advertising(identity)['fresh'],age==0 and not changed)

    def test_clock_staging_accepts_only_progressing_old_or_target_time(self):
        before=stopped();staged=deepcopy(before)
        frame,target=clock_frame(datetime(2026,1,2,12,34,56,tzinfo=timezone.utc),1980)
        self.assertEqual(clock_visibility(before,staged,2000,target,1),'old_until_save')
        staged['payloads']['device_clock']=bytes([26,1,2,13,34,56])
        self.assertEqual(clock_visibility(before,staged,2000,target,1),'target_visible')
        staged['payloads']['device_clock']=bytes([25,1,1,1,1,1])
        with self.assertRaises(ProtocolError):clock_visibility(before,staged,2000,target,1)
        with self.assertRaises(ProtocolError):clock_visibility(before,before,2000,target,11)

    def test_clock_commit_failures_never_advance_or_repeat(self):
        for failure in ('clock','save','finish','foreign_setting','foreign_clock'):
            with self.subTest(failure=failure):
                workflow=self.workflow();before=stopped();stage=deepcopy(before);sent=[]
                if failure=='foreign_setting':
                    stage['payloads']['broadcast_settings']=bytes([6,126,0])
                    for row in stage['capture']:
                        if row['Richtung']=='RX' and row['DatenHex'].startswith('267235'):
                            row['DatenHex']=(b'\x26\x72\x35\x01'+stage['payloads']['broadcast_settings']+b'#').hex()
                if failure=='foreign_clock':
                    stage['payloads']['device_clock']=bytes([25,1,1,1,1,1])
                    for row in stage['capture']:
                        if row['Richtung']=='RX' and row['DatenHex'].startswith('267251'):
                            row['DatenHex']=(b'\x26\x72\x51\x01'+stage['payloads']['device_clock']+b'#').hex()
                async def send(client,raw,phase,journal):
                    sent.append(phase);journal.save(status='writing',may_have_changed=True)
                    journal.note(phase,'TX',raw)
                    if phase==failure:raise ProtocolError('synthetic acknowledgement failure')
                self.configuration.send.side_effect=send
                with patch('backend.linux.clock.host_time_ready'),patch('backend.linux.clock.retrieve_settings',new=AsyncMock(side_effect=[before,before,stage])),patch.object(workflow,'protect',new=AsyncMock(return_value={'count':0})):
                    prepared=asyncio.run(workflow.prepare({'accept_unread_history_loss':True})(config(False),lambda *a,**k:None))
                    request={'token':prepared['token'],'confirm_clock_change':True,'confirm_history_loss':True}
                    with self.assertRaises(ProtocolError):asyncio.run(workflow.apply(request)(config(False),lambda *a,**k:None))
                    expected={'clock':['clock'],'save':['clock','save'],'finish':['clock','save','finish'],'foreign_setting':['clock'],'foreign_clock':['clock']}[failure]
                    self.assertEqual(sent,expected)
                    with self.assertRaises(ValueError):workflow.apply(request)
                    self.assertEqual(json.loads((workflow.root/'latest.json').read_text())['status'],'uncertain')


if __name__=='__main__':unittest.main()
