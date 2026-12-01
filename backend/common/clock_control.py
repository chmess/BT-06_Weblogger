"""Clock evidence and fixed BT06 calendar frame; no Bluetooth access."""
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo

from .bt06_gatt import ProtocolError,ReadCommand,device_clock,read_reply
from .history_capture import read_capture
from .history_protocol import HistoryDecoder
from .storage import parse_time


def clock_basis(store,logger,snapshot):
    meta=store._verify(logger,snapshot)
    if meta.get('firmware')!='2.05' or not meta.get('full_read_verified') or meta.get('transfer_scope')!='full' or meta.get('storage','full')!='full':
        raise ProtocolError('Jahresnachweis benötigt einen vollständigen Originalstand.')
    transfer=read_capture(store._folder(logger,snapshot)/'capture.csv')
    if transfer.get('selection') is not None:raise ProtocolError('Bereichsauslesung ist kein Jahresnachweis.')
    clocks=[];statuses=[];times=[]
    for row in transfer['capture']:
        times.append(parse_time(row['Hostzeit']))
        raw=bytes.fromhex(row['DatenHex'])
        if row['Richtung']=='RX' and raw[:3]==b'\x26\x72\x51':clocks.append(read_reply(ReadCommand.DEVICE_CLOCK,raw))
        if row['Richtung']=='RX' and raw[:3]==b'\x26\x4c\x01':statuses.append(read_reply(ReadCommand.LOG_STATUS,raw))
    if (len(clocks)!=1 or len(statuses)!=1 or len(statuses[0])!=30 or statuses[0][:4]!=b'\x16\x00\x02\x10'
            or times!=sorted(times) or not 0<=(times[-1]-times[0]).total_seconds()<=120):
        raise ProtocolError('Kein eindeutiger zeitnaher Uhr-/Aufzeichnungsbeleg.')
    metadata=transfer['metadata'];settings=transfer['settings']
    if len(metadata)!=10 or len(settings)!=15 or settings[6] not in (0,1):raise ProtocolError('Historienformat unbekannt.')
    count=int.from_bytes(metadata[:2],'little');interval=int.from_bytes(settings[:2],'little')
    if not count or not 1<=interval<=64800:raise ProtocolError('Historienumfang/-intervall ungeeignet.')
    decoder=HistoryDecoder(count,unit='F' if settings[6] else 'C')
    for chunk in transfer['chunks']:decoder.feed(chunk)
    records=decoder.finish();last=records[-1].device_seconds
    if (count!=meta['count'] or records[0].device_seconds!=int.from_bytes(metadata[2:6],'little')
            or last!=int.from_bytes(metadata[6:10],'little') or any(b.device_seconds-a.device_seconds!=interval for a,b in zip(records,records[1:]))):
        raise ProtocolError('Originalhistorie widerspricht Umfang oder Zeitraster.')
    calendar=datetime(1970,1,1)+timedelta(seconds=last)
    span=(times[-1]-times[0]).total_seconds()
    deltas={str(base):(device_clock(clocks[0],year_base=base)-calendar).total_seconds() for base in (1980,2000)}
    matches=[int(base) for base,delta in deltas.items() if -span<=delta<=interval+span]
    if len(matches)!=1:raise ProtocolError('Kalenderjahr nicht unabhängig zuordenbar.')
    return {'year_base':matches[0],'snapshot':snapshot,'count':count,'interval_seconds':interval,
            'clock_payload_hex':clocks[0].hex(),'history_last_calendar':calendar.isoformat(),
            'candidate_deltas_seconds':deltas,'scope':'selected-device historical getter correlation; not setter verification'}


def clock_frame(instant,setter_year_base):
    # Manufacturer SetDateTime uses 1980. This is independent of the getter
    # correlation; hardware converts write year 26 into getter year 6.
    if type(setter_year_base) is not int or setter_year_base!=1980:
        raise ProtocolError('Uhrsetter benötigt Herstellerbasis 1980, unabhängig vom Getter.')
    if not isinstance(instant,datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise ProtocolError('Hostzeit benötigt einen UTC-Offset.')
    local=instant.astimezone(ZoneInfo('Europe/Berlin')).replace(microsecond=0)
    # A timezone-free device calendar cannot distinguish the repeated DST hour.
    if local.replace(fold=0).utcoffset()!=local.replace(fold=1).utcoffset():raise ProtocolError('Mehrdeutige deutsche Ortszeit; Uhr nicht setzen.')
    if any((local.astimezone(timezone.utc)+timedelta(seconds=s)).astimezone(local.tzinfo).utcoffset()!=local.utcoffset() for s in (-60,60)):
        raise ProtocolError('Zeitumstellung unmittelbar bevorstehend; Uhr nicht setzen.')
    if not 0<=local.year-setter_year_base<=99:raise ProtocolError('Jahr außerhalb des belegten Kalenderbereichs.')
    payload=bytes([local.year-setter_year_base,local.month,local.day,local.hour,local.minute,local.second,0,0])
    return b'\x2a\x0b\x43\x51'+payload+b'#',local


def verify_clock(payload,year_base,target,elapsed):
    if not 0<=elapsed<=10:raise ProtocolError('Uhrprüfung zu spät oder Hostzeit unstetig; nicht wiederholen.')
    actual=device_clock(payload,year_base=year_base)
    difference=(actual-target.replace(tzinfo=None)).total_seconds()
    if not -1<=difference<=elapsed+2:raise ProtocolError('Uhr-Rücklesung widerspricht dem gesetzten Kalender; nicht wiederholen.')
    return actual.isoformat()


def clock_visibility(before,staged,year_base,target,elapsed):
    """Only a progressing old clock or the requested clock may precede Save."""
    if not 0<=elapsed<=10:raise ProtocolError('Uhr-Zwischenprüfung zu spät; kein Save.')
    try:
        verify_clock(staged['payloads']['device_clock'],year_base,target,elapsed)
        return 'target_visible'
    except ProtocolError:
        def clock_time(observation):
            rows=[row for row in observation['capture'] if row['Richtung']=='RX' and row['DatenHex'].startswith('26725101')]
            if len(rows)!=1:raise ProtocolError('Uhr-Zwischenbeleg nicht eindeutig; kein Save.')
            return parse_time(rows[0]['Hostzeit'])
        host_delta=(clock_time(staged)-clock_time(before)).total_seconds()
        old=device_clock(before['payloads']['device_clock'],year_base=year_base)
        current=device_clock(staged['payloads']['device_clock'],year_base=year_base)
        if not 0<=host_delta<=120 or not -1<=(current-old).total_seconds()<=host_delta+2:
            raise ProtocolError('Uhr-Zwischenstand entspricht weder Alt- noch Zielzeit; kein Save.')
        return 'old_until_save'
