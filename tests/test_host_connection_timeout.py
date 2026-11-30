import json
from pathlib import Path
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch

from tools import host_connection_timeout as host


class Adapter:
    def __init__(self,value=20000):self.value=value;self.writes=[];self.fail_set=False;self.fail_restore=False
    def read(self):return self.value
    def write(self,value):
        self.writes.append(value)
        if value==20000 and self.fail_restore:raise OSError('synthetic restoration failure')
        self.value=value
        if value==60000 and self.fail_set:raise TimeoutError('synthetic lost acknowledgement')


class HostTimeoutTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.journal=Path(self.temp.name)/'host-timeout.json'

    def test_success_changes_only_temporarily_and_records_verified_restoration(self):
        adapter=Adapter()
        with patch.object(host,'AdapterTimeout',return_value=adapter):
            with host.trial(0,60000,self.journal) as state:self.assertEqual(adapter.value,60000)
        self.assertEqual(adapter.writes,[60000,20000]);self.assertTrue(state['restored'])
        self.assertTrue(json.loads(self.journal.read_text())['restored'])

    def test_error_and_keyboard_interrupt_restore_original(self):
        for error in (RuntimeError,KeyboardInterrupt):
            adapter=Adapter()
            with patch.object(host,'AdapterTimeout',return_value=adapter),self.assertRaises(error):
                with host.trial(0,60000,self.journal):raise error('synthetic interruption')
            self.assertEqual(adapter.value,20000)

    def test_set_applied_but_ack_lost_still_restores(self):
        adapter=Adapter();adapter.fail_set=True
        with patch.object(host,'AdapterTimeout',return_value=adapter),self.assertRaises(TimeoutError):
            with host.trial(0,60000,self.journal):self.fail('must not start job')
        self.assertEqual(adapter.value,20000);self.assertTrue(json.loads(self.journal.read_text())['restored'])

    def test_foreign_change_is_not_overwritten(self):
        adapter=Adapter()
        with patch.object(host,'AdapterTimeout',return_value=adapter),self.assertRaises(RuntimeError):
            with host.trial(0,60000,self.journal):adapter.value=45000
        self.assertEqual(adapter.value,45000);self.assertEqual(adapter.writes,[60000])
        self.assertFalse(json.loads(self.journal.read_text())['restored'])

    def test_restore_failure_remains_visible_and_can_be_recovered(self):
        adapter=Adapter();adapter.fail_restore=True
        with patch.object(host,'AdapterTimeout',return_value=adapter),self.assertRaises(OSError):
            with host.trial(0,60000,self.journal):pass
        state=json.loads(self.journal.read_text());self.assertFalse(state['restored'])
        adapter.fail_restore=False;host.restore(adapter,state)
        self.assertEqual(adapter.value,20000);self.assertTrue(state['restored'])

    def test_disabled_or_already_long_window_does_not_write(self):
        with patch.object(host,'AdapterTimeout') as constructor:
            with host.trial(0,None,self.journal) as state:self.assertIsNone(state)
        constructor.assert_not_called()
        adapter=Adapter(65000)
        with patch.object(host,'AdapterTimeout',return_value=adapter):
            with host.trial(0,60000,self.journal):pass
        self.assertEqual(adapter.writes,[])

    def test_tlv_reader_and_single_parameter_writer(self):
        calls=[]
        def request(opcode,index,payload):
            calls.append((opcode,index,payload))
            return struct.pack('<HBH',0x001b,2,20000) if opcode==0x004b else b''
        adapter=host.AdapterTimeout(2,request);self.assertEqual(adapter.read(),20000);adapter.write(60000)
        self.assertEqual(calls,[(0x004b,2,b''),(0x004c,2,bytes.fromhex('1b000260ea'))])
        for data in (b'',b'\x1b',bytes.fromhex('1b000160'),bytes.fromhex('1b0002204e1b0002204e')):
            with self.assertRaises(RuntimeError):host.AdapterTimeout(0,lambda *args:data).read()

    def test_unapproved_management_operations_never_open_socket(self):
        with patch.object(host.socket,'socket') as opened:
            for opcode,payload in ((1,b''),(0x004b,b'x'),(0x004c,bytes.fromhex('1a0002204e'))):
                with self.assertRaises(ValueError):host.exchange(opcode,0,payload)
        opened.assert_not_called()

    def test_management_reply_is_matched_to_controller_and_command(self):
        def frame(event,index,opcode,status=0,data=b''):
            body=struct.pack('<HB',opcode,status)+data
            return struct.pack('<HHH',event,index,len(body))+body
        replies=iter([frame(1,1,0x004b),frame(1,0,0x004c),frame(1,0,0x004b,data=b'answer')])
        sock=Mock();sock.__enter__=Mock(return_value=sock);sock.__exit__=Mock(return_value=False);sock.fileno.return_value=123;sock.recv.side_effect=lambda _:next(replies)
        libc=SimpleNamespace(bind=Mock(return_value=0))
        with patch.object(host.socket,'socket',return_value=sock),patch.object(host.ctypes,'CDLL',return_value=libc):
            self.assertEqual(host.exchange(0x004b,0,b''),b'answer')
        sock.sendall.assert_called_once_with(bytes.fromhex('4b0000000000'))

    def test_bad_management_status_is_not_success(self):
        body=bytes.fromhex('4c000c');packet=struct.pack('<HHH',2,0,len(body))+body
        sock=Mock();sock.__enter__=Mock(return_value=sock);sock.__exit__=Mock(return_value=False);sock.fileno.return_value=123;sock.recv.return_value=packet
        with patch.object(host.socket,'socket',return_value=sock),patch.object(host.ctypes,'CDLL',return_value=SimpleNamespace(bind=Mock(return_value=0))),self.assertRaises(RuntimeError):
            host.exchange(0x004c,0,bytes.fromhex('1b000260ea'))
