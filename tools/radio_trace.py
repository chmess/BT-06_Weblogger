"""Offline selected-device advertising metadata; never opens Bluetooth sockets.

Formats checked against BlueZ src/shared/btsnoop.{c,h} and monitor/bt.h.
No manufacturer implementation, addresses or measurement values in reports.
"""
import re
import struct
from backend.common.bt06 import MANUFACTURER_ID,advertised_reading

MAX_BYTES=8*1024*1024


def _identity(data,selected):
    manufacturer=[];offset=0
    while offset<len(data):
        size=data[offset];offset+=1
        if not size:break
        if offset+size>len(data):raise ValueError('Unvollständiges Advertising-Feld.')
        field=data[offset:offset+size];offset+=size
        if field[0]==255 and len(field)>=3 and int.from_bytes(field[1:3],'little')==MANUFACTURER_ID:
            manufacturer.append(field[3:])
    if len(manufacturer)!=1:return False
    reading=advertised_reading({MANUFACTURER_ID:manufacturer[0]})
    return bool(reading and reading['device_id']==selected['id'] and reading['firmware']==selected['firmware'])


def _reports(event):
    if len(event)<2 or event[1]!=len(event)-2:raise ValueError('Unvollständiges HCI-Ereignis.')
    if event[0]!=62:return
    parameters=event[2:]
    if not parameters:raise ValueError('Unvollständiges LE-Ereignis.')
    kind=parameters[0]
    if kind not in (2,13):return
    if len(parameters)<2:raise ValueError('Unvollständiger LE-Berichtszähler.')
    count=parameters[1];offset=2
    for _ in range(count):
        size=9 if kind==2 else 24
        if offset+size>len(parameters):raise ValueError('Unvollständiger Advertising-Bericht.')
        raw=parameters[offset:offset+size];offset+=size
        if kind==2:
            event_type=raw[0];address=raw[2:8];length=raw[8];tail=1
            response=event_type==4;connectable=event_type in (0,1) if event_type in (0,1,2,3) else None
            primary=secondary=None;incomplete=False
        else:
            event_type=int.from_bytes(raw[:2],'little');address=raw[3:9];length=raw[23];tail=0
            response=bool(event_type&8);connectable=None if response else bool(event_type&1)
            if event_type&0xff80:connectable=None
            primary,secondary=raw[9:11];incomplete=bool(event_type&96)
        if offset+length+tail>len(parameters):raise ValueError('Advertising-Nutzdaten fehlen.')
        data=parameters[offset:offset+length];offset+=length+tail
        yield address,data,connectable,response,primary,secondary,incomplete
    if offset!=len(parameters):raise ValueError('Unerwartete zusätzliche Advertising-Daten.')


def analyze_capture(path,selected,adapter_index=0):
    if not re.fullmatch(r'[0-9]{8}',selected.get('id','')) or not re.fullmatch(r'(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}',selected.get('address','')):
        raise ValueError('Geräteauswahl nicht eindeutig.')
    if path.stat().st_size>MAX_BYTES:raise ValueError('Funkbeleg überschreitet das 8-MiB-Limit.')
    wanted=bytes.fromhex(selected['address'].replace(':',''))[::-1]
    result={'records':0,'selected_reports':0,'connectable_reports':0,'nonconnectable_reports':0,
            'scan_response_reports':0,'unknown_reports':0,'incomplete_reports':0,'dropped_records':0}
    primary=set();secondary=set()
    with path.open('rb') as stream:
        header=stream.read(16)
        if len(header)!=16 or header[:8]!=b'btsnoop\0':raise ValueError('Kein vollständiger BTSnoop-Beleg.')
        version,link=struct.unpack('>II',header[8:])
        if version!=1 or link not in (1002,2001):raise ValueError('Nicht unterstütztes BTSnoop-Format.')
        if link==1002 and adapter_index!=0:raise ValueError('H4-Beleg enthält keine Controllerzuordnung.')
        while True:
            header=stream.read(24)
            if not header:break
            if len(header)!=24:raise ValueError('Abgeschnittener BTSnoop-Kopf.')
            original,included,flags,drops,_=struct.unpack('>IIIIQ',header)
            if original!=included or included>65535:raise ValueError('Abgeschnittenes/zu großes BTSnoop-Paket.')
            if stream.tell()+included>MAX_BYTES:raise ValueError('Funkbeleg wächst über das 8-MiB-Limit.')
            packet=stream.read(included)
            if len(packet)!=included:raise ValueError('Abgeschnittenes BTSnoop-Paket.')
            result['records']+=1
            if result['records']>50000:raise ValueError('Zu viele Funkdatensätze.')
            result['dropped_records']=max(result['dropped_records'],drops)
            if link==2001:
                if flags>>16!=adapter_index or flags&65535!=3:continue
                event=packet
            else:
                if not packet or packet[0]!=4:continue
                event=packet[1:]
            for address,data,connectable,response,first,second,incomplete in _reports(event):
                if address!=wanted:continue
                if incomplete:result['incomplete_reports']+=1;continue
                if not _identity(data,selected):continue
                result['selected_reports']+=1
                if response:result['scan_response_reports']+=1
                elif connectable is True:result['connectable_reports']+=1
                elif connectable is False:result['nonconnectable_reports']+=1
                else:result['unknown_reports']+=1
                if first is not None:primary.add(first)
                if second is not None:secondary.add(second)
    return {**result,'primary_phy_codes':sorted(primary),'secondary_phy_codes':sorted(secondary),
            'capture_complete':not result['dropped_records'] and not result['incomplete_reports']}


def compare_phases(baseline,button):
    if not all(item['capture_complete'] and item['selected_reports'] and not item['unknown_reports'] for item in (baseline,button)):
        return 'insufficient_evidence'
    if baseline['nonconnectable_reports'] and not baseline['connectable_reports'] and button['connectable_reports']:
        return 'nonconnectable_before_button_connectable_after_button'
    return 'no_exclusive_button_window_demonstrated'
