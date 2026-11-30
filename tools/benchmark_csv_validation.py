#!/usr/bin/env python3
"""Serial 50,000-row synthetic native CSV comparison; no API, BLE or real data."""
import argparse,csv,hashlib,json,statistics,sys,tempfile,time
from pathlib import Path
from datetime import datetime,timedelta,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.common.live_store import LiveStore,LIVE_FIELDS
from backend.common.storage import chart_data
from backend.common.statistics import summarize
from backend.common.risk import analyze
from backend.common.csv_download import prepared_csv,CHUNK_BYTES
from tools.benchmark_large import CRITERIA
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
with tempfile.TemporaryDirectory(prefix='bt06-validation-') as tmp:
 root=Path(tmp);p=root/'benchmark'/'2024'/'2024-01.csv';p.parent.mkdir(parents=True)
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,LIVE_FIELDS,delimiter=';',lineterminator='\n');w.writeheader()
  for i in range(50000):w.writerow({'Zeitstempel':(datetime(2024,1,1,tzinfo=timezone.utc)+timedelta(seconds=i*30+(3600 if i>25000 else 0))).isoformat(),'Temperatur':'' if i%10007==137 else f'{20+(i%401)/100:.2f}'.replace('.',','),'Feuchte':f'{50+(i%4000)/100:.2f}'.replace('.',','),'Qualitaet':'SYNTHETISCH'})
 store=LiveStore(root);report={}
 for mode in ('chart','statistics','risk','export'):
  times=[];hashes=[]
  for repeat in range(3):
   tick=time.perf_counter();rows=store.rows('benchmark')
   if mode=='export':
    digest=hashlib.sha256()
    with prepared_csv(rows,LIVE_FIELDS,root) as (stream,size):
     for chunk in iter(lambda:stream.read(CHUNK_BYTES),b''):digest.update(chunk)
    signature=digest.hexdigest()
   else:
    result=chart_data(rows,.5) if mode=='chart' else summarize(rows,.5) if mode=='statistics' else analyze(rows,.5,CRITERIA)
    signature=hashlib.sha256(json.dumps(result,sort_keys=True,allow_nan=False).encode()).hexdigest()
   times.append(round(time.perf_counter()-tick,4));hashes.append(signature)
  assert len(set(hashes))==1
  report[mode]={'seconds':times,'median_seconds':statistics.median(times),'sha256':hashes[0]}
 args.output.parent.mkdir(parents=True,exist_ok=True)
 args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
