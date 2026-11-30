"""Restricted Linux management access to LE autoconnect timeout only.

BlueZ mgmt-protocol: read/set default system configuration, TLV 0x001b.
No radio access on import. Each request uses its own bounded control socket.
"""
import argparse
from contextlib import contextmanager
import ctypes
import json
import os
from pathlib import Path
import socket
import struct
import sys
import time

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from backend.common.settings import atomic_json


def exchange(opcode,index,payload):
    if not 0<=index<65535:raise ValueError('Ungültiger Adapterindex.')
    if opcode==0x004b:
        if payload:raise ValueError('Leseauftrag muss leer sein.')
    elif opcode==0x004c:
        if len(payload)!=5 or payload[:3]!=struct.pack('<HB',0x001b,2) or not int.from_bytes(payload[3:],'little'):
            raise ValueError('Nur LE-Verbindungsfrist darf geändert werden.')
    else:raise ValueError('Managementbefehl nicht freigegeben.')
    class Address(ctypes.Structure):
        _fields_=[('family',ctypes.c_ushort),('device',ctypes.c_ushort),('channel',ctypes.c_ushort)]
    with socket.socket(socket.AF_BLUETOOTH,socket.SOCK_RAW|socket.SOCK_CLOEXEC,socket.BTPROTO_HCI) as channel:
        # Python 3.13 does not expose the HCI channel through its bind tuple.
        address=Address(socket.AF_BLUETOOTH,65535,3);libc=ctypes.CDLL(None,use_errno=True)
        libc.bind.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_uint];libc.bind.restype=ctypes.c_int
        if libc.bind(channel.fileno(),ctypes.byref(address),ctypes.sizeof(address)):
            raise OSError(ctypes.get_errno(),'Bluetooth-Managementkanal nicht verfügbar')
        channel.settimeout(5);channel.sendall(struct.pack('<HHH',opcode,index,len(payload))+payload)
        deadline=time.monotonic()+5
        while True:
            remaining=deadline-time.monotonic()
            if remaining<=0:raise TimeoutError('Managementantwort fehlt.')
            channel.settimeout(remaining);packet=channel.recv(65541)
            if len(packet)<6:raise RuntimeError('Unvollständige Managementantwort.')
            event,controller,size=struct.unpack_from('<HHH',packet)
            if len(packet)!=size+6:raise RuntimeError('Managementlänge widersprüchlich.')
            if controller!=index or event not in (1,2):continue
            if size<3:raise RuntimeError('Managementstatus fehlt.')
            command,status=struct.unpack_from('<HB',packet,6)
            if command!=opcode:continue
            if status:raise RuntimeError(f'Managementbefehl 0x{opcode:04x} abgewiesen, Status 0x{status:02x}.')
            if event!=1:raise RuntimeError('Abschlussantwort fehlt.')
            return packet[9:]


class AdapterTimeout:
    def __init__(self,index,request=exchange):self.index=index;self.request=request
    def read(self):
        data=self.request(0x004b,self.index,b'');offset=0;found=None
        while offset<len(data):
            if len(data)-offset<3:raise RuntimeError('Parameterkopf unvollständig.')
            kind,size=struct.unpack_from('<HB',data,offset);offset+=3
            if offset+size>len(data):raise RuntimeError('Parameterwert unvollständig.')
            value=data[offset:offset+size];offset+=size
            if kind==0x001b:
                if found is not None or size!=2:raise RuntimeError('Verbindungsfrist nicht eindeutig.')
                found=int.from_bytes(value,'little')
        if found is None or not 1<=found<=65535:raise RuntimeError('Gültige LE-Verbindungsfrist nicht verfügbar.')
        return found
    def write(self,value):
        if type(value) is not int or not 1<=value<=65535:raise ValueError('Ungültige Verbindungsfrist.')
        reply=self.request(0x004c,self.index,struct.pack('<HBH',0x001b,2,value))
        if reply:raise RuntimeError('Unerwartete Set-Antwort.')


def restore(adapter,state):
    current=adapter.read();original=state['original_ms'];temporary=state['temporary_ms']
    if current==temporary and current!=original:adapter.write(original)
    elif current!=original:raise RuntimeError('Hostwert zwischenzeitlich fremd geändert; kein Überschreiben.')
    if adapter.read()!=original:raise RuntimeError('Originalfrist nicht wiederhergestellt.')
    state.update(restored=True,after_ms=original)


@contextmanager
def trial(index,value,journal):
    if value is None:
        yield None;return
    if value!=60000:raise ValueError('Nur der vorbereitete 60-Sekunden-Test ist freigegeben.')
    adapter=AdapterTimeout(index);original=adapter.read()
    state={'schema_version':1,'adapter_index':index,'original_ms':original,'temporary_ms':max(original,value),
           'changed':original<value,'restored':False}
    atomic_json(journal,state)
    try:
        if state['changed']:adapter.write(value)
        if adapter.read()!=state['temporary_ms']:raise RuntimeError('Temporäre Frist nicht bestätigt.')
        yield state
    finally:
        restore(adapter,state);atomic_json(journal,state)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--restore',type=Path,required=True);args=parser.parse_args()
    if os.geteuid()!=0:parser.error('Wiederherstellung benötigt sudo in der normalen SSH-Sitzung.')
    path=args.restore.resolve()
    if path.name!='host-timeout.json' or not path.is_relative_to(ROOT/'private'):parser.error('Nur ein privater Testbeleg ist erlaubt.')
    metadata=path.stat();state=json.loads(path.read_text())
    if state.get('schema_version')!=1 or type(state.get('adapter_index')) is not int or not 0<=state['adapter_index']<65535:
        parser.error('Ungültiger Host-Testbeleg.')
    if any(type(state.get(key)) is not int or not 1<=state[key]<=65535 for key in ('original_ms','temporary_ms')):parser.error('Ungültige Fristen.')
    restore(AdapterTimeout(state['adapter_index']),state);atomic_json(path,state);os.chown(path,metadata.st_uid,metadata.st_gid)
    print('Originale Host-Verbindungsfrist geprüft/wiederhergestellt.')


if __name__=='__main__':main()
