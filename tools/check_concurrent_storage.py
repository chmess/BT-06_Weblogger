#!/usr/bin/env python3
"""Synthetic receiver callbacks during parallel HTTP readers; never start BLE."""
import argparse
import codecs
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime,timedelta,timezone
import hashlib
import http.client
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import time
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from backend import VERSION
from backend.common.bt06 import MANUFACTURER_ID
from backend.common.live_store import LIVE_FIELDS
from backend.server import Application,make_server


def signature(path,size=None):
    digest=hashlib.sha256(codecs.BOM_UTF8);count=0
    with path.open('rb') as stream:
        while size is None or count<size:
            chunk=stream.read(65536 if size is None else min(65536,size-count))
            if not chunk:break
            digest.update(chunk);count+=len(chunk)
    if size is not None:assert count==size,'Original prefix truncated'
    return {'sha256':digest.hexdigest(),'bytes':count+3}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows',type=int,default=100000);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if not 10000<=args.rows<=200000:parser.error('10.000–200.000 künstliche Zeilen erforderlich.')
    artifacts=ROOT/'test-results';artifacts.mkdir(exist_ok=True)
    if shutil.disk_usage(artifacts).free<args.rows*512+64*1024*1024:raise RuntimeError('Zu wenig temporärer Speicher.')
    with tempfile.TemporaryDirectory(prefix='.concurrent-',dir=artifacts) as temporary:
        root=Path(temporary);app=Application(root,base_path='/klima');logger='bt06-12345678'
        path=root/'data'/logger/'2026'/'2026-01.csv';path.parent.mkdir(parents=True)
        start=datetime(2026,1,1,tzinfo=timezone.utc)
        with path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,LIVE_FIELDS,delimiter=';',lineterminator='\n');writer.writeheader()
            for index in range(args.rows):
                row=dict.fromkeys(LIVE_FIELDS,'');row.update(Schema='2',DatensatzID=f'synthetic-{index}',
                    Zeitstempel=(start+timedelta(seconds=index)).isoformat(),Temperatur='20,10',Feuchte='55,00',
                    Quelle='BLE-Advertising',Messstelle=logger,Qualitaet='SYNTHETISCHER_PARALLELTEST')
                writer.writerow(row)
        size=path.stat().st_size;initial=signature(path)
        # Configure only the in-memory callback selection. No start/resume or scanner.
        app.receiver.config['device']={'id':'12345678','address':'AA:BB:CC:DD:EE:FF','firmware':'2.05','name':'Synthetic'}
        payload=bytearray(24);payload[:3]=bytes.fromhex('090205');payload[4:8]=bytes.fromhex('12345678')
        payload[11],payload[12]=100,2;payload[15:19]=bytes.fromhex('c9002602')
        device=SimpleNamespace(address='AA:BB:CC:DD:EE:FF')
        advert=SimpleNamespace(manufacturer_data={MANUFACTURER_ID:bytes(payload)},rssi=-55)
        original_rows=app.live_store.rows;barrier=threading.Barrier(4,timeout=10);lock=threading.Lock()
        active=entered=0
        def tracked_rows(*positional,**keywords):
            nonlocal active,entered
            source=original_rows(*positional,**keywords);tracked=False
            try:
                for row in source:
                    if not tracked:
                        tracked=True
                        with lock:active+=1;entered+=1;number=entered
                        if number<=3:barrier.wait()
                    yield row
            finally:
                source.close()
                if tracked:
                    with lock:active-=1
        app.live_store.rows=tracked_rows
        server=make_server(app,0);thread=threading.Thread(target=server.serve_forever);thread.start()
        def get(route):
            connection=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=45);tick=time.monotonic()
            try:
                connection.request('GET','/klima/api/'+route);response=connection.getresponse()
                assert response.status==200,(route,response.status,response.read(500))
                length=int(response.getheader('Content-Length'))
                if route.startswith('export?'):
                    digest=hashlib.sha256();count=0
                    while True:
                        chunk=response.read(65536)
                        if not chunk:break
                        digest.update(chunk);count+=len(chunk)
                    assert count==length
                    data={'sha256':digest.hexdigest(),'bytes':count}
                else:
                    body=response.read();assert len(body)==length;data=json.loads(body)
                return data,round(time.monotonic()-tick,4)
            finally:connection.close()
        try:
            query='?source=live&logger='+logger;latencies=[];overlap=0;status_times=[]
            with ThreadPoolExecutor(max_workers=3) as pool:
                futures=[pool.submit(get,route+query) for route in ('history','statistics','export')]
                barrier.wait()
                while not all(future.done() for future in futures) and len(latencies)<200:
                    stamp=start+timedelta(seconds=args.rows-1+60*(len(latencies)+1));tick=time.monotonic()
                    app.receiver.on_advertisement(device,advert,now=stamp)
                    latencies.append(round((time.monotonic()-tick)*1000,3))
                    with lock:overlap+=int(active>0)
                    assert app.receiver.value['error'] is None,app.receiver.value['error']
                    if len(latencies)%5==0:status_times.append(round(get('status')[1]*1000,3))
                    time.sleep(.05)
                results=[future.result(timeout=45) for future in futures]
            assert entered==3 and overlap>0,'No completed writes during active CSV readers'
            assert results[0][0]['raw_count']==results[1][0]['raw_count']==args.rows
            assert results[2][0]==initial,'Download mixed in later appends'
            assert signature(path,size)==initial,'Original prefix changed'
            assert app.receiver.value['saved_this_session']==len(latencies)>0
            app.live_store.rows=original_rows
            count=sum(1 for _ in original_rows(logger));assert count==args.rows+len(latencies)
            assert get('history'+query)[0]['raw_count']==count,'Next chart missed new rows'
            assert get('export'+query)[0]==signature(path),'Final download differs from original CSV'
            report={'passed':True,'version':VERSION,'initial_rows':args.rows,'saved_during_requests':len(latencies),
                'writes_completed_while_readers_active':overlap,'receiver_callback_max_ms':max(latencies),
                'callback_ms':latencies,'reader_seconds':dict(zip(('chart','statistics','export'),[item[1] for item in results])),
                'status_ms':status_times,'original_prefix_and_download_exact':True,'next_query_rows':count,
                'scope':'isolated synthetic callbacks and loopback HTTP; no scanner, real BLE, proxy, endurance or power-loss test'}
            args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n')
            print(json.dumps({key:value for key,value in report.items() if key not in ('callback_ms','status_ms')}))
        finally:
            barrier.abort();server.shutdown();server.server_close();thread.join(5)


if __name__=='__main__':main()
