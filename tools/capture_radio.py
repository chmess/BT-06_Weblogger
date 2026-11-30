#!/usr/bin/env python3
"""Bounded passive HCI capture; no scanner, connection or device commands."""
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

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.radio_trace import MAX_BYTES,analyze_capture,compare_phases
from backend.linux.receiver import Receiver


def stop(process):
    if process.poll() is None:process.send_signal(signal.SIGINT)
    try:process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        process.terminate()
        try:process.wait(timeout=2)
        except subprocess.TimeoutExpired:process.kill();process.wait(timeout=2)


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    if os.geteuid()!=0:raise SystemExit('Passiver HCI-Zugriff benötigt sudo in der normalen SSH-Sitzung.')
    config=json.loads((ROOT/'config/receiver.json').read_text());selected=config.get('device')
    Receiver.validate(config)
    if not selected or not re.fullmatch(r'hci[0-9]+',config['adapter']):raise SystemExit('Verifizierte Geräte-/Adapterauswahl fehlt.')
    private=ROOT/'private'
    if private.is_symlink():raise SystemExit('Privates Aufnahmeverzeichnis darf kein Symlink sein.')
    if shutil.disk_usage(private).free<2*MAX_BYTES+64*1024*1024:raise SystemExit('Zu wenig freier Speicher für die begrenzte Aufnahme.')
    owner=int(os.environ.get('SUDO_UID',os.getuid()));group=int(os.environ.get('SUDO_GID',os.getgid()))
    mask=os.umask(0o077);folder=Path(tempfile.mkdtemp(prefix='radio-',dir=private));index=int(config['adapter'][3:])
    def interrupted(signum,frame):raise KeyboardInterrupt()
    signal.signal(signal.SIGTERM,interrupted);signal.signal(signal.SIGHUP,interrupted)
    def capture(name,seconds,prompt):
        path=folder/(name+'.btsnoop')
        with (folder/(name+'.stderr')).open('wb') as errors:
            process=subprocess.Popen(['/usr/bin/btmon','--index',str(index),'--write',str(path),'--no-pager','--color','never'],stdout=subprocess.DEVNULL,stderr=errors)
            try:
                deadline=time.monotonic()+3
                while not path.exists() or path.stat().st_size<16:
                    if process.poll() is not None or time.monotonic()>deadline:raise RuntimeError('Passiver Monitor startet nicht; private Fehlerdatei prüfen.')
                    time.sleep(.05)
                print(prompt,flush=True);deadline=time.monotonic()+seconds
                while time.monotonic()<deadline:
                    if process.poll() is not None:raise RuntimeError('Passiver Monitor vorzeitig beendet.')
                    if path.stat().st_size>MAX_BYTES:raise RuntimeError('8-MiB-Aufnahmelimit erreicht.')
                    if shutil.disk_usage(folder).free<64*1024*1024:raise RuntimeError('Speicherreserve erreicht.')
                    time.sleep(.2)
            finally:stop(process)
        if process.returncode not in (0,-signal.SIGINT,128+signal.SIGINT):raise RuntimeError('Monitorabschluss nicht bestätigt.')
        with path.open('rb') as stream:os.fsync(stream.fileno())
        return analyze_capture(path,selected,index)
    try:
        print('Nur passiver Monitor. Empfang im Weblogger weiterlaufen lassen; Aufzeichnung und Einstellungen bleiben unverändert.',flush=True)
        baseline=capture('baseline',45,'45 Sekunden: keine Gerätetasten drücken.')
        button=capture('button',25,'JETZT kurz START, danach kurz STOP drücken. Nicht halten! Aufnahme läuft noch 25 Sekunden.')
        report={'baseline':baseline,'button':button,'comparison':compare_phases(baseline,button),
                'scope':'passive selected-device metadata; no commands or scan; no permanent radio-mode mapping inferred'}
        (folder/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report),flush=True)
    finally:
        for path in folder.iterdir():
            if path.is_file() and not path.is_symlink():os.chmod(path,0o600);os.chown(path,owner,group)
        os.chmod(folder,0o700);os.chown(folder,owner,group);os.umask(mask)
        print('Lokale private Belege: '+str(folder),flush=True)


if __name__=='__main__':main()
