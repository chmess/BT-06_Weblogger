#!/usr/bin/env python3
"""Check upload limits and authentication in a disposable nginx/app pair."""
import base64
import http.client
import json
from pathlib import Path
import re
import secrets
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]


def stop(process):
    if process.poll() is None:process.terminate()
    try:process.wait(timeout=5)
    except subprocess.TimeoutExpired:process.kill();process.wait(timeout=5)


def main():
    nginx=shutil.which('nginx') or '/usr/sbin/nginx'
    with tempfile.TemporaryDirectory(prefix='bt06-proxy-') as temporary:
        root=Path(temporary)
        with socket.socket() as reserve:
            reserve.bind(('127.0.0.1',0));port=reserve.getsockname()[1]
        origin=f'http://127.0.0.1:{port}'
        app=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--root',str(root/'app'),'serve','--port','0',
            '--base-path','/klima','--public-origin',origin],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            if not select.select([app.stdout],[],[],10)[0]:raise RuntimeError('Testapp startet nicht.')
            match=re.search(r'127\.0\.0\.1:(\d+)/klima/',app.stdout.readline())
            if not match:raise RuntimeError('Testapp-Adresse fehlt.')
            upstream=match[1];password=secrets.token_hex(16)
            hashed=subprocess.run(['openssl','passwd','-apr1','-stdin'],input=password+'\n',text=True,capture_output=True,check=True).stdout.strip()
            (root/'users').write_text('synthetic:'+hashed+'\n')
            authorization='Basic '+base64.b64encode(('synthetic:'+password).encode()).decode()
            location=(ROOT/'docs/nginx-location.conf.example').read_text().replace('127.0.0.1:8766','127.0.0.1:'+upstream)
            results=[]
            for limit,expected in [('16k',413),('9m',200)]:
                config=f'''daemon off;
master_process off;
pid {root}/nginx.pid;
error_log {root}/error.log;
events {{}}
http {{
 access_log off;
 client_body_temp_path {root}/body;
 proxy_temp_path {root}/proxy;
 server {{
  listen 127.0.0.1:{port};
  auth_basic "Synthetic proxy test";
  auth_basic_user_file {root}/users;
  location /protected/ {{ proxy_pass http://127.0.0.1:{upstream}/klima/; }}
  {location.replace('client_max_body_size 9m;','client_max_body_size '+limit+';')}
 }}
}}
'''
                path=root/'nginx.conf';path.write_text(config)
                proxy=subprocess.Popen([nginx,'-p',str(root)+'/', '-c',str(path)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
                def request(route,body=None,authenticated=False,csrf=None,prefix='klima'):
                    connection=http.client.HTTPConnection('127.0.0.1',port,timeout=5)
                    headers={'Authorization':authorization} if authenticated else {}
                    if body is not None:headers.update({'Content-Type':'application/json','Origin':origin,'X-CSRF-Token':csrf or ''})
                    try:
                        connection.request('POST' if body is not None else 'GET','/'+prefix+'/api/'+route,body,headers)
                        response=connection.getresponse();return response.status,response.read()
                    finally:connection.close()
                try:
                    deadline=time.monotonic()+5
                    while True:
                        try:status,_=request('status',authenticated=False);break
                        except OSError:
                            if proxy.poll() is not None or time.monotonic()>deadline:raise RuntimeError('Isolierter nginx startet nicht.')
                            time.sleep(.03)
                    assert status==200,'Weblogger still requires authentication'
                    assert request('status',prefix='protected')[0]==401,'Sibling route authentication lost'
                    assert request('status',prefix='protected',authenticated=True)[0]==200
                    status,body=request('session');assert status==200
                    csrf=json.loads(body)['csrf_token']
                    assert request('settings/preview',b'{}')[0]==403,'CSRF protection lost'
                    status,body=request('settings/download');assert status==200
                    original=json.loads(body);document=json.loads(body);stamp=document['exported_at']
                    criteria={'air_threshold':70,'surface_threshold':80,'hysteresis':2,'minimum_minutes':60,'surface_mode':'none','surface_value':None}
                    document['sites']['sites']=[{'id':f'site-{index:032x}','name':f'Synthetic {index}','room':'Test',
                        'description':'X'*800,'criteria':criteria,'created_at':stamp,'updated_at':stamp} for index in range(25)]
                    payload=json.dumps({'document':document,'include_sites':True,'settings':document['settings']}).encode()
                    assert len(payload)>16384
                    status,body=request('settings/preview',payload,csrf=csrf);assert status==expected,(limit,status)
                    if status==200:assert json.loads(body)['added_sites']==25
                    status,_=request('settings',payload,csrf=csrf);assert status==413,'Application limit lost'
                    status,body=request('settings/download');assert status==200
                    current=json.loads(body)
                    assert current['settings']==original['settings'] and current['sites']==original['sites'],'Preview persisted data'
                    results.append({'proxy_limit':limit,'preview_status':expected,'payload_bytes':len(payload),
                                    'anonymous_status':200,'protected_route_anonymous':401,'csrf_status':403,
                                    'other_route_limit':413,'persistent_settings_unchanged':True})
                finally:
                    stop(proxy);proxy.stderr.close()
            print(json.dumps({'passed':True,'checks':results,'scope':'isolated synthetic nginx/app; anonymous Weblogger and authenticated sibling; no system configuration or real service changes'}))
        finally:
            stop(app);app.stdout.close();app.stderr.close()


if __name__=='__main__':main()
