#!/usr/bin/env python3
"""Passive HCI trace around one existing read-only settings job, without buttons."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from backend import VERSION
from backend.linux.receiver import Receiver
from tools.capture_radio import stop
from tools.host_connection_timeout import trial
from tools.radio_trace import MAX_BYTES,analyze_capture


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:8766/klima/')
    parser.add_argument('--host-connect-timeout-ms',type=int,choices=[60000],help='Expliziter temporärer Adaptertest; Originalwert wird zurückgesetzt')
    args=parser.parse_args()
    parsed=urllib.parse.urlsplit(args.url)
    if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost','::1') or parsed.username or parsed.password or parsed.query or parsed.fragment:
        parser.error('Nur lokale HTTP-Adresse ohne Zugangsdaten/Query erlaubt.')
    if os.geteuid()!=0:raise SystemExit('HCI-Monitor benötigt sudo in der normalen SSH-Sitzung.')
    config=json.loads((ROOT/'config/receiver.json').read_text());Receiver.validate(config)
    if not config['device']:raise SystemExit('Verifizierter Logger fehlt.')
    origin=urllib.parse.urlunsplit((parsed.scheme,parsed.netloc,'','',''));base=args.url.rstrip('/')+'/api/'
    def api(route,data=None,token=None):
        headers={}
        if data is not None:headers={'Origin':origin,'Content-Type':'application/json','X-CSRF-Token':token}
        request=urllib.request.Request(base+route,data=data,headers=headers)
        with urllib.request.urlopen(request,timeout=5) as response:body=response.read(2*1024*1024+1)
        if len(body)>2*1024*1024:raise RuntimeError('Unerwartet große Statusantwort.')
        return json.loads(body)
    live=api('live');selected=live['config'].get('device')
    if not selected or any(selected.get(key)!=config['device'].get(key) for key in ('id','address','firmware')) or live['config']['adapter']!=config['adapter']:
        raise SystemExit('Dienst und lokale Geräteauswahl stimmen nicht überein.')
    if api('sync')['state']=='running':raise SystemExit('Anderer Geräteauftrag läuft; keine Aufnahme gestartet.')
    if args.host_connect_timeout_ms is not None and api('status')['version']!=VERSION:
        raise SystemExit('Dienst vor dem Host-Fristtest auf den aktuellen Programmstand neu starten.')
    token=api('session')['csrf_token'];private=ROOT/'private'
    if private.is_symlink():raise SystemExit('Privates Aufnahmeverzeichnis darf kein Symlink sein.')
    if shutil.disk_usage(private).free<MAX_BYTES+64*1024*1024:raise SystemExit('Aufnahmebudget nicht verfügbar.')
    owner=int(os.environ.get('SUDO_UID',os.getuid()));group=int(os.environ.get('SUDO_GID',os.getgid()))
    mask=os.umask(0o077);folder=Path(tempfile.mkdtemp(prefix='connection-',dir=private));index=int(config['adapter'][3:])
    def interrupted(signum,frame):raise KeyboardInterrupt()
    signal.signal(signal.SIGTERM,interrupted);signal.signal(signal.SIGHUP,interrupted)
    def budget(process):
        if process.poll() is not None:raise RuntimeError('Passiver Monitor vorzeitig beendet.')
        if raw.exists() and raw.stat().st_size>MAX_BYTES:raise RuntimeError('8-MiB-Aufnahmelimit erreicht.')
        if shutil.disk_usage(folder).free<64*1024*1024:raise RuntimeError('Speicherreserve erreicht.')
    raw=folder/'connection.btsnoop';phases=[]
    try:
        with (folder/'monitor.stderr').open('wb') as errors:
            process=subprocess.Popen(['/usr/bin/btmon','--index',str(index),'--write',str(raw),'--no-pager','--color','never'],stdout=subprocess.DEVNULL,stderr=errors)
            try:
                deadline=time.monotonic()+3
                while not raw.exists() or raw.stat().st_size<16:
                    budget(process)
                    if time.monotonic()>deadline:raise RuntimeError('Monitor startet nicht.')
                    time.sleep(.05)
                print('Bitte KEINE Gerätetasten drücken. 20 Sekunden passive Vorphase, danach genau ein rein lesender Einstellungsabruf.',flush=True)
                deadline=time.monotonic()+20
                while time.monotonic()<deadline:budget(process);time.sleep(.2)
                if api('sync')['state']=='running':raise RuntimeError('Zwischenzeitlich anderer Geräteauftrag gestartet.')
                current=api('live')['config']
                if current['adapter']!=config['adapter'] or current.get('device')!=live['config']['device']:
                    raise RuntimeError('Geräteauswahl während der Vorphase geändert; kein Leseauftrag gestartet.')
                with trial(index,args.host_connect_timeout_ms,folder/'host-timeout.json') as host_trial:
                    job=api('device-settings/read',b'{}',token);started_at=job.get('started_at');deadline=time.monotonic()+195
                    if not isinstance(started_at,str):raise RuntimeError('Leseauftrag konnte nicht eindeutig zugeordnet werden.')
                    while True:
                        budget(process);job=api('sync')
                        if job.get('mode')!='settings' or job.get('started_at')!=started_at:raise RuntimeError('Leseauftrag wurde durch einen anderen Auftrag ersetzt.')
                        phase=job.get('phase')
                        if not phases or phases[-1]!=phase:
                            phases.append(phase);print('Lesephase: '+str(phase),flush=True)
                        if job['state']!='running':break
                        if time.monotonic()>deadline:raise RuntimeError('Zeitbudget erreicht; laufender App-Auftrag endet über sein eigenes Zeitlimit.')
                        time.sleep(1)
                time.sleep(2)
            finally:stop(process)
        if process.returncode not in (0,-signal.SIGINT,128+signal.SIGINT):raise RuntimeError('Monitorabschluss nicht bestätigt.')
        with raw.open('rb') as stream:os.fsync(stream.fileno())
        live=api('live')
        report={'read_state':job['state'],'received_queries':job.get('received'),'expected_queries':job.get('expected'),
                'read_error':bool(job.get('error')),'resume_error':bool(job.get('resume_error')),'phases':phases,
                'receiver_state_after':live['state'],'receiver_error_after':bool(live['error']),
                'advertising':analyze_capture(raw,selected,index),
                'host_timeout_trial':host_trial,
                'scope':'passive HCI trace plus one settings-read job; optional explicit temporary host timeout; no logger setters, buttons or retries'}
        (folder/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
    finally:
        for path in folder.iterdir():
            if path.is_file() and not path.is_symlink():os.chmod(path,0o600);os.chown(path,owner,group)
        os.chmod(folder,0o700);os.chown(folder,owner,group);os.umask(mask)
        print('Lokale private Belege: '+str(folder),flush=True)


if __name__=='__main__':main()
