#!/usr/bin/env python3
"""Bounded loopback HTTP acceptance with synthetic native CSV on disposable storage."""
import argparse
import codecs
import csv
import hashlib
import http.client
import json
import os
import platform
import re
import resource
import select
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from backend.common.live_store import LIVE_FIELDS


def limit_child():
    resource.setrlimit(resource.RLIMIT_AS,(768*1024*1024,768*1024*1024))
    resource.setrlimit(resource.RLIMIT_CPU,(180,180))


def memory(pid):
    fields=dict(line.split(':',1) for line in (Path('/proc')/str(pid)/'status').read_text().splitlines() if ':' in line)
    return {'rss_kib':int(fields['VmRSS'].split()[0]),'peak_rss_kib':int(fields['VmHWM'].split()[0])}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--rows',type=int,default=1000000)
    parser.add_argument('--output',type=Path);args=parser.parse_args()
    if not 1<=args.rows<=1000000:parser.error('1 bis 1.000.000 Zeilen erforderlich.')
    artifacts=ROOT/'test-results';artifacts.mkdir(exist_ok=True)
    if shutil.disk_usage(artifacts).free<args.rows*512+64*1024*1024:raise RuntimeError('Zu wenig freier temporärer Speicher.')
    with tempfile.TemporaryDirectory(prefix='.http-benchmark-',dir=artifacts) as temporary:
        root=Path(temporary);logger='bt06-12345678';start=datetime(2024,1,1,tzinfo=timezone.utc);stream=None;month=None;started=time.perf_counter()
        try:
            for index in range(args.rows):
                stamp=start+timedelta(minutes=index+(60 if index>=args.rows//2 else 0));current=stamp.strftime('%Y-%m')
                if current!=month:
                    if stream:stream.flush();os.fsync(stream.fileno());stream.close()
                    folder=root/'data'/logger/stamp.strftime('%Y');folder.mkdir(parents=True,exist_ok=True)
                    stream=(folder/(current+'.csv')).open('w',encoding='utf-8',newline='');writer=csv.DictWriter(stream,LIVE_FIELDS,delimiter=';',lineterminator='\n');writer.writeheader();month=current
                row=dict.fromkeys(LIVE_FIELDS,'');row.update(Schema='2',DatensatzID='benchmark-'+str(index),Zeitstempel=stamp.isoformat(),
                    Temperatur='' if index%10007==137 else f'{20+(index%401)/100:.2f}'.replace('.',','),Feuchte=f'{50+(index%4000)/100:.2f}'.replace('.',','),
                    RSSI='-55',Quelle='BLE-Advertising',Messstelle=logger,Qualitaet='SYNTHETISCHER_HTTP_TEST',Batteriespannung='3,00',Firmware='2.05',Zeitbasis='Host-Empfang',Aufzeichnungsstatus='zeichnet auf',SpeicherVoll='0')
                writer.writerow(row)
        finally:
            if stream and not stream.closed:stream.flush();os.fsync(stream.fileno());stream.close()
        generated=time.perf_counter()-started;files=sorted((root/'data'/logger).glob('*/*.csv'));expected=hashlib.sha256(codecs.BOM_UTF8);expected.update((';'.join(LIVE_FIELDS)+'\n').encode('utf-8'))
        expected_size=3+len((';'.join(LIVE_FIELDS)+'\n').encode('utf-8'))
        for path in files:
            with path.open('rb') as source:
                source.readline()
                for chunk in iter(lambda:source.read(1024*1024),b''):expected.update(chunk);expected_size+=len(chunk)
        print(json.dumps({'phase':'generated','rows':args.rows,'files':len(files),'csv_download_bytes':expected_size,'seconds':round(generated,3)}),flush=True)
        process=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--root',str(root),'serve','--port','0','--base-path','/klima'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,preexec_fn=limit_child)
        try:
            if not select.select([process.stdout],[],[],15)[0]:raise RuntimeError('Testserver startet nicht.')
            line=process.stdout.readline();match=re.search(r'127\.0\.0\.1:(\d+)/klima/',line)
            if not match:raise RuntimeError('Keine gültige Testserveradresse.')
            port=int(match[1])
            def get(path,stream_csv=False):
                connection=http.client.HTTPConnection('127.0.0.1',port,timeout=5 if path=='status' else 180);tick=time.perf_counter()
                try:
                    connection.request('GET','/klima/api/'+path);response=connection.getresponse();announced=int(response.getheader('Content-Length'))
                    if response.status!=200:raise RuntimeError(f'HTTP {response.status}: '+response.read(500).decode(errors='replace'))
                    if stream_csv:
                        first=time.perf_counter()-tick;digest=hashlib.sha256();size=0
                        while True:
                            chunk=response.read(65536)
                            if not chunk:break
                            digest.update(chunk);size+=len(chunk)
                        if size!=announced:raise RuntimeError('Unvollständiger CSV-Download.')
                        return {'seconds':round(time.perf_counter()-tick,3),'first_byte_seconds':round(first,3),'bytes':size,'sha256':digest.hexdigest()}
                    body=response.read()
                    if len(body)!=announced:raise RuntimeError('Unvollständige JSON-Antwort.')
                    return time.perf_counter()-tick,body
                finally:connection.close()
            get('status');path='history?source=live&logger='+logger;status_times=[];status_samples=[]
            with ThreadPoolExecutor(max_workers=2) as pool:
                cold_started=time.monotonic()
                a=pool.submit(get,path)
                deadline=time.monotonic()+10;overlap_observed=False
                while True:
                    _,body=get('status')
                    if json.loads(body)['chart_cache']['computing']:overlap_observed=True;break
                    if a.done():break
                    if time.monotonic()>deadline:raise RuntimeError('Keine aktive Aufbereitung beobachtet.')
                    time.sleep(.05)
                b=pool.submit(get,path)
                deadline=cold_started+180
                while not a.done():
                    if time.monotonic()>deadline:raise RuntimeError('Diagrammaufbereitung überschreitet das Zeitbudget.')
                    offset=time.monotonic()-cold_started
                    seconds,body=get('status');status_times.append(seconds)
                    status_samples.append({'offset_seconds':round(offset,3),'latency_ms':round(seconds*1000,3),
                                           'cache_computing':json.loads(body)['chart_cache']['computing']})
                    time.sleep(.25)
                cold,first=a.result(timeout=180);queued,second=b.result(timeout=180)
            if first!=second:raise RuntimeError('Parallele Antworten unterscheiden sich.')
            data=json.loads(first)
            if data['raw_count']!=args.rows:raise RuntimeError('Diagrammzeilenanzahl stimmt nicht.')
            repeats=[]
            for _ in range(3):
                seconds,body=get(path)
                if body!=first:raise RuntimeError('Wiederholte Antwort unterscheidet sich.')
                repeats.append(round(seconds*1000,3))
            _,body=get('status');cache=json.loads(body)['chart_cache']
            if cache['misses']!=1 or cache['hits']!=4:raise RuntimeError('Parallele Abfrage wurde nicht korrekt wiederverwendet.')
            chart_memory=memory(process.pid);print(json.dumps({'phase':'chart','cold_seconds':round(cold,3),'queued_seconds':round(queued,3),'repeat_ms':repeats,
                'status_samples':len(status_times),'status_max_ms':round(max(status_times)*1000,3) if status_times else None}),flush=True)
            exported=get('export?source=live&logger='+logger,True)
            if exported['sha256']!=expected.hexdigest() or exported['bytes']!=expected_size:raise RuntimeError('CSV weicht von synthetischen Originalbytes ab.')
            final_memory=memory(process.pid)
            report={'version':json.loads(get('status')[1])['version'],'platform':platform.machine(),'python':platform.python_version(),
                    'rows':args.rows,'monthly_files':len(files),'generate_seconds':round(generated,3),'cold_http_seconds':round(cold,3),'queued_same_http_seconds':round(queued,3),
                    'warm_http_ms':repeats,'parallel_overlap_observed':overlap_observed,'status_during_cold_ms':[round(value*1000,3) for value in status_times],
                    'status_during_cold_samples':status_samples,'status_probe_pause_seconds':.25,
                    'chart_points':len(data['points']),'chart_response_sha256':hashlib.sha256(first).hexdigest(),'cache':cache,
                    'after_chart_memory':chart_memory,'after_csv_memory':final_memory,'csv':exported,
                    'scope':'isolated native-format synthetic monthly CSV; loopback HTTP; existing home filesystem; warm cache; no BLE/proxy/endurance'}
            if args.output:args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n')
            # Keep terminal output compact; detailed samples stay in the JSON file.
            print(json.dumps({key:value for key,value in report.items()
                              if key not in ('status_during_cold_ms','status_during_cold_samples')}),flush=True)
        finally:
            if process.poll() is None:process.terminate()
            try:process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill();process.wait(timeout=5);raise RuntimeError('Eigener Testserver musste beendet werden.')
            process.stdout.close();process.stderr.close()


if __name__=='__main__':main()
