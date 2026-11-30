#!/usr/bin/env python3
"""Bounded read-only queries of a small existing local host CSV dataset."""
import argparse
import codecs
import csv
import hashlib
import io
from itertools import islice
import json
from pathlib import Path
import sys
import time
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from backend.common.live_store import LiveStore,LIVE_FIELDS
from backend.common.storage import identifier


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',required=True);parser.add_argument('--host')
    parser.add_argument('--seconds',type=int,default=90);parser.add_argument('--interval',type=int,default=10)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    parsed=urllib.parse.urlsplit(args.url)
    if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost','::1') or parsed.username or parsed.password or parsed.query or parsed.fragment:
        parser.error('Nur lokale HTTP-Basisadresse ohne Zugangsdaten/Query erlaubt.')
    if not 1<=args.seconds<=300 or args.interval<3:parser.error('1–300 Sekunden, Pause mindestens drei Sekunden.')
    base=args.url.rstrip('/')+'/api/'
    def get(route,raw=False):
        request=urllib.request.Request(base+route,headers={'Host':args.host} if args.host else {});tick=time.monotonic()
        with urllib.request.urlopen(request,timeout=15) as response:
            announced=int(response.headers['Content-Length'])
            if not 0<=announced<=16*1024*1024:raise RuntimeError('Antwort zu groß für echte Dienstprobe.')
            body=response.read(announced+1)
        if len(body)!=announced:raise RuntimeError('Unvollständige Antwort.')
        return body if raw else json.loads(body),round((time.monotonic()-tick)*1000,3)
    loggers=get('loggers')[0]['loggers']
    if len(loggers)!=1:raise RuntimeError('Genau eine vorhandene Hostquelle erforderlich; keine automatische Auswahl bei mehreren Loggern.')
    logger=identifier(loggers[0]['id']);paths=sorted((ROOT/'data'/logger).glob('*/*.csv'))
    if not paths or sum(path.stat().st_size for path in paths)>4*1024*1024:
        raise RuntimeError('Echter Hostbestand fehlt oder überschreitet das 4-MiB-Testbudget; isolierten Lasttest nutzen.')
    query='?'+urllib.parse.urlencode({'source':'live','logger':logger});rounds=[];started=time.monotonic();previous_count=0
    while True:
        before=get('live')[0];offset=time.monotonic()-started
        chart,chart_ms=get('history'+query);statistics,statistics_ms=get('statistics'+query);body,export_ms=get('export'+query,True)
        reader=csv.DictReader(io.StringIO(body.decode('utf-8-sig'),newline=''),delimiter=';')
        if reader.fieldnames!=LIVE_FIELDS:raise RuntimeError('Exportspalten stimmen nicht.')
        count=sum(1 for row in reader if validate_row(row))
        if not previous_count<=chart['raw_count']<=statistics['raw_count']<=count:raise RuntimeError('Abfrageanzahlen nicht konsistent.')
        digest=hashlib.sha256(codecs.BOM_UTF8)
        class HashSink:
            def write(self,text):digest.update(text.encode('utf-8'));return len(text)
        writer=csv.DictWriter(HashSink(),LIVE_FIELDS,delimiter=';',lineterminator='\n');writer.writeheader()
        rows=LiveStore(ROOT/'data').rows(logger)
        try:
            actual=0
            for row in islice(rows,count):writer.writerow(row);actual+=1
        finally:rows.close()
        if actual!=count or digest.digest()!=hashlib.sha256(body).digest():raise RuntimeError('Export weicht vom Original-CSV-Präfix ab.')
        after=get('live')[0]
        if before['error'] or after['error']:raise RuntimeError('Empfänger meldet einen Fehler.')
        if any(after[key]<before[key] for key in ('received_packets','saved_this_session')):raise RuntimeError('Empfängerzähler zurückgesetzt; Abfragerunde nicht bewertbar.')
        rounds.append({'offset_seconds':round(offset,3),'chart_ms':chart_ms,'statistics_ms':statistics_ms,'export_ms':export_ms,
            'chart_rows':chart['raw_count'],'statistics_rows':statistics['raw_count'],'export_rows':count,
            'received_delta_in_round':after['received_packets']-before['received_packets'],
            'saved_delta_in_round':after['saved_this_session']-before['saved_this_session'],
            'fresh_after_round':after['fresh']})
        previous_count=count;remaining=args.seconds-(time.monotonic()-started)
        if remaining<=0:break
        time.sleep(min(args.interval,remaining))
        if time.monotonic()-started>=args.seconds:break
    summary={'passed':True,'rounds':len(rounds),'elapsed_seconds':round(time.monotonic()-started,3),
        'first_chart_rows':rounds[0]['chart_rows'],'last_export_rows':rounds[-1]['export_rows'],
        'rounds_with_received_packets':sum(row['received_delta_in_round']>0 for row in rounds),
        'rounds_with_saved_values':sum(row['saved_delta_in_round']>0 for row in rounds),'original_export_prefixes_exact':True}
    for key in ('chart_ms','statistics_ms','export_ms'):summary[key+'_max']=max(row[key] for row in rounds)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps({'summary':summary,'rounds':rounds,'scope':'small real local host dataset; GET only; no artificial data, BLE commands, service control or proxy authentication'},indent=2)+'\n')
    print(json.dumps(summary))


def validate_row(row):
    if None in row or None in row.values():raise RuntimeError('Ungültige Exportzeile.')
    return True


if __name__=='__main__':main()
