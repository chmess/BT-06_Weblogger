"""Corroboration for the exact observed BT06 zero-detail initial state."""
from .bt06_gatt import ProtocolError
from .device_settings import decode_settings

INITIAL_STATUS=bytes.fromhex('16000200')+bytes(26)


def selected_advertising(status,identity):
    latest=status.get('latest') or {};age=status.get('age_seconds');selected=status['config'].get('device') or {}
    fresh=(type(age) in (int,float) and 0<=age<=90
           and latest.get('device_id')==identity.get('device_id')==selected.get('id')
           and latest.get('firmware')==identity.get('firmware')==selected.get('firmware')
           and latest.get('recording')==identity.get('recording'))
    return {**identity,'fresh':fresh}


def initial_state_values(observation,advertised):
    if observation['payloads'].get('log_status')!=INITIAL_STATUS:raise ProtocolError('Kein belegter Initialstatus.')
    decoded=decode_settings(observation['payloads'])
    if observation['read_errors'] or decoded['decode_errors'] or len(observation['payloads'])!=8:
        raise ProtocolError('Initialzustand nicht vollständig gelesen; Schreiben gesperrt.')
    if not advertised or advertised.get('fresh') is not True or advertised.get('recording') not in ('initialisiert','gestoppt'):
        raise ProtocolError('Initialstatus ohne bestätigtes frisches inaktives Advertising; Schreiben gesperrt.')
    return decoded['values']
