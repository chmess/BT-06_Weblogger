#!/usr/bin/env python3
"""Bounded read-only status/resource observation; never control services or BLE."""
import argparse
from datetime import datetime,timezone
import json
import math
import os
from pathlib import Path
import sys
import time
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.process_status import process_identity


def resources(pid,expected_start=None):
    folder=Path('/proc')/str(pid)
    before=(folder/'stat').read_text().rsplit(') ',1)[1].split()
    start=int(before[19])
    if expected_start is not None and start!=expected_start:raise RuntimeError('Process identity changed')
    fields=dict(line.split(':',1) for line in (folder/'status').read_text().splitlines() if ':' in line)
    after=(folder/'stat').read_text().rsplit(') ',1)[1].split()
    if int(after[19])!=start:raise RuntimeError('Process changed during read')
    return {'start_ticks':start,'cpu_ticks':int(after[11])+int(after[12]),
            'rss_kib':int(fields['VmRSS'].split()[0]),'peak_rss_kib':int(fields['VmHWM'].split()[0]),
            'threads':int(fields['Threads']),'monotonic':time.monotonic()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',required=True);parser.add_argument('--host');parser.add_argument('--pid',type=int)
    parser.add_argument('--seconds',type=float,default=120);parser.add_argument('--interval',type=float,default=5)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if not math.isfinite(args.seconds) or not math.isfinite(args.interval) or not 1<=args.seconds<=86400 or args.interval<1 or math.ceil(args.seconds/args.interval)+1>5000:
        parser.error('1–86.400 Sekunden, Intervall mindestens 1 Sekunde, höchstens 5.000 Stichproben.')
    parsed=urllib.parse.urlsplit(args.url)
    if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        parser.error('HTTP(S)-Basisadresse ohne Zugangsdaten/Query erforderlich.')
    expected=None
    if args.pid is not None:
        if args.pid<=0 or process_identity(args.pid)!={'command':'serve','data_root':ROOT}:parser.error('PID ist kein verifizierter Server dieses Projekt-/Datenverzeichnisses.')
        expected=resources(args.pid)['start_ticks']
    base=args.url.rstrip('/')+'/api/';samples=[];started=time.monotonic();previous_uptime=None;restart=False
    def get(route):
        tick=time.monotonic();request=urllib.request.Request(base+route,headers={'Host':args.host} if args.host else {})
        with urllib.request.urlopen(request,timeout=5) as response:body=response.read(2*1024*1024+1)
        if len(body)>2*1024*1024:raise ValueError('Status response too large')
        return json.loads(body),round((time.monotonic()-tick)*1000,3)
    while True:
        sample={'offset_seconds':round(time.monotonic()-started,3),'errors':[]}
        try:
            status,latency=get('status');sample.update(version=status['version'],uptime_seconds=status['uptime_seconds'],status_ms=latency,
                configuration_error=bool(status['configuration']['error']),event_error=bool(status['event_log']['error']),
                event_failures=status['event_log']['failed_this_session'],free_bytes=status['free_bytes'])
            if previous_uptime is not None and status['uptime_seconds']<previous_uptime:restart=True
            previous_uptime=status['uptime_seconds']
        except Exception as exc:sample['errors'].append('status: '+type(exc).__name__)
        try:
            live,latency=get('live');sample.update(live_ms=latency,receiver_state=live['state'],receiver_error=bool(live['error']),
                received_packets=live['received_packets'],saved_values=live['saved_this_session'],fresh=live['fresh'],
                warning_error=bool(live.get('warnings',{}).get('error')))
        except Exception as exc:sample['errors'].append('live: '+type(exc).__name__)
        if args.pid is not None:
            try:sample['process']=resources(args.pid,expected)
            except Exception as exc:sample['errors'].append('process: '+type(exc).__name__)
        samples.append(sample)
        remaining=args.seconds-(time.monotonic()-started)
        if remaining<=0:break
        time.sleep(min(args.interval,remaining))
    process=[sample['process'] for sample in samples if 'process' in sample]
    summary={'samples':len(samples),'elapsed_seconds':round(time.monotonic()-started,3),'restart_observed':restart,
        'failed_samples':sum(bool(sample['errors']) for sample in samples),
        'reported_error_samples':sum(any(sample.get(key) for key in ('configuration_error','event_error','receiver_error','warning_error','event_failures')) for sample in samples),
        'status_max_ms':max((sample['status_ms'] for sample in samples if 'status_ms' in sample),default=None),
        'receiver_states':sorted({sample['receiver_state'] for sample in samples if 'receiver_state' in sample})}
    for field in ('received_packets','saved_values'):
        values=[sample[field] for sample in samples if field in sample]
        summary[field+'_delta']=values[-1]-values[0] if len(values)>1 and not restart else None
    if process:
        summary.update(rss_start_kib=process[0]['rss_kib'],rss_end_kib=process[-1]['rss_kib'],rss_max_kib=max(item['rss_kib'] for item in process),threads_max=max(item['threads'] for item in process))
        if len(process)>1:
            summary['cpu_percent_one_core']=round((process[-1]['cpu_ticks']-process[0]['cpu_ticks'])/os.sysconf('SC_CLK_TCK')/(process[-1]['monotonic']-process[0]['monotonic'])*100,3)
    summary['passed']=not summary['failed_samples'] and not summary['reported_error_samples'] and not restart
    report={'at':datetime.now(timezone.utc).isoformat(),'summary':summary,'samples':samples,
        'scope':'bounded GET status/live and optional verified process reads; probe load included; no service control, BLE commands or measurement/configuration writes'}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(summary))
    if not summary['passed']:raise SystemExit(1)


if __name__=='__main__':main()
