import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.common.settings import DEFAULTS
from backend.server import Application, make_server
from backend.common.bt06 import decode


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.app = Application(cls.root, "/klima", ["http://deskpi.test", "http://10.43.0.1"])
        cls.server = make_server(cls.app, 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()
        cls.port = cls.server.server_port
        cls.origin = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.temp.cleanup()

    def request(self, path, body=None, headers=None, method=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        final_headers = dict(headers or {})
        if body is not None:
            body = json.dumps(body)
            final_headers.setdefault("Content-Type", "application/json")
        connection.request(method or ("POST" if body is not None else "GET"), path, body=body, headers=final_headers)
        response = connection.getresponse()
        result = response.status, dict(response.getheaders()), response.read()
        connection.close()
        return result

    def auth(self):
        return {"Origin": self.origin, "X-CSRF-Token": self.app.csrf}

    def test_risk_analysis_uses_original_device_calendar_and_validates_criteria(self):
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        with tempfile.TemporaryDirectory() as folder:
            store=HistoryStore(Path(folder));snapshot=store.publish('12345678',**decode_capture(capture()))
            query=f"source=device&logger={snapshot['logger']}&snapshot={snapshot['id']}&air_threshold=70&surface_threshold=80&hysteresis=2&minimum_minutes=60&surface_mode=none&surface_value="
            with patch.object(self.app,'history_store',store):
                status,_,payload=self.request('/klima/api/risk?'+query)
                self.assertEqual(status,200);value=json.loads(payload)
                self.assertFalse(value['clock_verified']);self.assertEqual(value['axis_basis'],'device_calendar')
                self.assertEqual(value['air']['sample_count'],3);self.assertIsNone(value['surface'])
                for invalid in (query+'&air_threshold=50',query+'&unexpected=1',query.replace('air_threshold=70','air_threshold=nan'),query.replace('surface_mode=none','surface_mode=fixed'),query+'&time_basis=assigned'):
                    self.assertEqual(self.request('/klima/api/risk?'+invalid)[0],400)
                self.assertEqual(self.request('/klima/api/history?'+query)[0],400)

    def test_combined_statistics_preserve_device_time_and_never_count_host_events(self):
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        with tempfile.TemporaryDirectory() as folder:
            store=HistoryStore(Path(folder));snapshot=store.publish('12345678',**decode_capture(capture()))
            base=f"source=device&logger={snapshot['logger']}&snapshot={snapshot['id']}"
            criteria='&air_threshold=70&surface_threshold=80&hysteresis=2&minimum_minutes=10&surface_mode=none&surface_value='
            with patch.object(self.app,'history_store',store),patch.object(self.app.events,'rows',side_effect=AssertionError('Host time must not be used')):
                before=self.request('/klima/api/export?'+base)[2]
                status,_,body=self.request('/klima/api/statistics?'+base+criteria)
                self.assertEqual(status,200,body);result=json.loads(body)
                self.assertEqual(result['events']['status'],'not_applicable')
                self.assertEqual(result['humidity_phases']['range'],result['range'])
                self.assertEqual(result['humidity_phases']['criteria']['minimum_minutes'],10)
                self.assertFalse(result['clock_verified'])
                self.assertEqual(self.request('/klima/api/export?'+base)[2],before)

    def test_statistics_retains_original_device_time_and_export_bytes(self):
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        with tempfile.TemporaryDirectory() as folder:
            store=HistoryStore(Path(folder));snapshot=store.publish('12345678',**decode_capture(capture()))
            query=f"source=device&logger={snapshot['logger']}&snapshot={snapshot['id']}"
            with patch.object(self.app,'history_store',store):
                before=self.request('/klima/api/export?'+query)[2]
                status,_,payload=self.request('/klima/api/statistics?'+query)
                self.assertEqual(status,200);value=json.loads(payload)
                self.assertFalse(value['clock_verified']);self.assertEqual(value['axis_basis'],'device_calendar')
                self.assertEqual(value['raw_count'],3)
                self.assertEqual(value['metrics']['temperature_c']['valid_samples'],3)
                self.assertEqual(value['metrics']['temperature_c']['observed_seconds'],1200)
                self.assertEqual(self.request('/klima/api/export?'+query)[2],before)
                for invalid in (query+'&unknown=1',query+'&source=device',query+'&time_basis=assigned',query+'&air_threshold=70'):
                    self.assertEqual(self.request('/klima/api/statistics?'+invalid)[0],400)

    def test_events_filters_limits_export_and_private_storage(self):
        from backend.common.events import EventStore,FIELDS
        import csv,io
        with tempfile.TemporaryDirectory() as folder:
            store=EventStore(Path(folder)/'events')
            store.append('application.started','info','Start.',at='2026-11-01T00:00:00Z')
            store.append('receiver.error','error','Testfehler.',source='receiver',logger='bt06-12345678',at='2026-11-01T00:01:00Z')
            path=next(store.root.glob('*/*.csv'));before=path.read_bytes()
            with patch.object(self.app,'events',store):
                status,_,payload=self.request('/klima/api/events?limit=1')
                self.assertEqual(status,200);result=json.loads(payload)
                self.assertTrue(result['truncated']);self.assertEqual(result['events'][0]['Typ'],'receiver.error')
                status,headers,payload=self.request('/klima/api/events/export?level=error&logger=bt06-12345678')
                self.assertEqual(status,200);self.assertIn('text/csv',headers['Content-Type'])
                records=list(csv.DictReader(io.StringIO(payload.decode('utf-8-sig')),delimiter=';'))
                self.assertEqual(list(records[0]),FIELDS);self.assertEqual(len(records),1)
                self.assertEqual(path.read_bytes(),before)
                for query in ('limit=501','limit=abc','type=unknown','level=critical','logger=../private','source=simulation','limit=1&limit=2'):
                    self.assertEqual(self.request('/klima/api/events?'+query)[0],400)
                self.assertEqual(self.request('/klima/api/events/export?limit=1')[0],400)

    def test_selection_and_climate_export_preserve_original_and_unverified_time(self):
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from backend.common.history_timezones import HistoryTimezones
        from history_fixture import capture
        import csv,io
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);store=HistoryStore(root/'history');snapshot=store.publish('12345678',**decode_capture(capture()))
            timezones=HistoryTimezones(root/'timezones.json',store)
            query=f"source=device&logger={snapshot['logger']}&snapshot={snapshot['id']}"
            with patch.object(self.app,'history_store',store),patch.object(self.app,'timezones',timezones):
                original=self.request('/klima/api/export?'+query)[2]
                status,_,payload=self.request('/klima/api/export/options?'+query)
                self.assertEqual(status,200);self.assertIn('GeraeteSekunden',json.loads(payload)['required_fields'])
                status,headers,payload=self.request('/klima/api/export?'+query+'&climate=1&fields=Taupunkt_C,AbsoluteFeuchte_g_m3')
                self.assertEqual(status,200);self.assertIn('_klima.csv',headers['Content-Disposition'])
                data=list(csv.DictReader(io.StringIO(payload.decode('utf-8-sig')),delimiter=';'))
                self.assertEqual(len(data),3);self.assertEqual(data[0]['Zeitstempel'],'')
                self.assertTrue(data[0]['Geraetekalender']);self.assertIn('Berechnungsstatus',data[0])
                self.assertEqual(data[0]['Exporttyp'],'AbgeleitetesKlima')
                self.assertEqual(self.request('/klima/api/export?'+query)[2],original)
                for extra in ('&climate=0','&fields=','&fields=unknown','&fields=Temperatur,Temperatur','&fields=Taupunkt_C'):
                    self.assertEqual(self.request('/klima/api/export?'+query+extra)[0],400)
                self.assertEqual(self.request('/klima/api/history?'+query+'&climate=1')[0],400)
                self.assertEqual(self.request('/klima/api/export/options?'+query+'&start=bad')[0],400)
                self.assertEqual(self.request('/klima/api/export/options?'+query+'&time_basis=assigned')[0],400)
                timezones.assign({'logger':snapshot['logger'],'snapshot':snapshot['id'],'timezone':'Europe/Berlin','timezone_confirmed':True})
                status,_,payload=self.request('/klima/api/export?'+query+'&time_basis=assigned&fields=Taupunkt_C&climate=1')
                self.assertEqual(status,200)
                mapped=list(csv.DictReader(io.StringIO(payload.decode('utf-8-sig')),delimiter=';'))
                self.assertTrue(mapped[0]['ZugeordneteZeit']);self.assertIn('DATUM_UNGEPRUEFT',mapped[0]['Zeitzuordnung'])
                self.assertEqual(mapped[0]['Zeitstempel'],'')

    def test_sites_are_session_protected_revision_bound_and_do_not_control_bluetooth(self):
        from backend.common.sites import SiteStore
        self.assertIs(self.app.live_store.sites,self.app.sites)
        with tempfile.TemporaryDirectory() as folder:
            store=SiteStore(Path(folder)/'sites.json')
            values={'name':'Testort','room':'Testraum','description':'Nur Testdaten','criteria':{'air_threshold':70,'surface_threshold':80,'hysteresis':2,'minimum_minutes':60,'surface_mode':'none','surface_value':None}}
            with patch.object(self.app,'sites',store),patch.object(self.app,'loggers',return_value=[{'id':'bt06-12345678','name':'Synthetic logger'}]),patch.object(self.app.receiver,'start',side_effect=AssertionError('No BLE action')):
                self.assertEqual(self.request('/klima/api/sites/save',{'revision':0,'id':None,'values':values})[0],403)
                status,_,raw=self.request('/klima/api/sites/save',{'revision':0,'id':None,'values':values},headers=self.auth())
                self.assertEqual(status,200);result=json.loads(raw);site_id=result['site']['id']
                self.assertEqual(self.request('/klima/api/sites/save',{'revision':0,'id':None,'values':values},headers=self.auth())[0],400)
                payload={'revision':result['revision'],'logger':'bt06-12345678','site_id':site_id}
                self.assertEqual(self.request('/klima/api/sites/assign',{**payload,'logger':'bt06-99999999'},headers=self.auth())[0],400)
                self.assertEqual(self.request('/klima/api/sites/assign',{**payload,'start':'2020-01-01T00:00:00Z'},headers=self.auth())[0],400)
                status,_,raw=self.request('/klima/api/sites/assign',payload,headers=self.auth());self.assertEqual(status,200)
                latest=json.loads(raw);self.assertEqual(len(latest['active_assignments']),1)
                history=json.loads(self.request('/klima/api/sites/assignments?logger=bt06-12345678')[2])
                self.assertEqual(history['assignments'][0]['site_snapshot']['name'],'Testort')
                payload.update(revision=latest['revision'],site_id=None)
                self.assertEqual(self.request('/klima/api/sites/assign',payload,headers=self.auth())[0],200)
                self.assertEqual(self.request('/klima/api/sites/assignments?limit=501')[0],400)
                self.assertEqual(self.request('/klima/api/sites?unknown=1')[0],400)

    def test_settings_bundle_preview_apply_preserves_sites_and_legacy_files(self):
        from backend.common.configuration import Configuration
        with tempfile.TemporaryDirectory() as folder:
            config=Configuration(Path(folder))
            values={'name':'Testort','room':'','description':'','criteria':{'air_threshold':70,'surface_threshold':80,'hysteresis':2,'minimum_minutes':60,'surface_mode':'none','surface_value':None}}
            config.sites.save({'revision':0,'id':None,'values':values})
            with patch.object(self.app,'configuration_store',config),patch.object(self.app,'settings',config.settings),patch.object(self.app,'sites',config.sites),patch.object(self.app.receiver,'start',side_effect=AssertionError('No BLE action')):
                document=json.loads(self.request('/klima/api/settings/download')[2])
                self.assertEqual(document['format'],'BT06_SETTINGS');self.assertEqual(len(document['sites']['sites']),1)
                legacy={**DEFAULTS,'theme':'light'};request={'document':legacy,'include_sites':True,'settings':legacy}
                self.assertEqual(self.request('/klima/api/settings/preview',request)[0],403)
                status,_,raw=self.request('/klima/api/settings/preview',request,headers=self.auth());self.assertEqual(status,200)
                plan=json.loads(raw);self.assertEqual(config.settings.get()['theme'],'dark')
                status,_,raw=self.request('/klima/api/settings/apply',{'token':plan['token']},headers=self.auth())
                self.assertEqual(status,200);loaded=json.loads(raw)
                self.assertEqual(loaded['settings']['theme'],'light');self.assertEqual(len(loaded['sites']['sites']),1)
                self.assertEqual(self.request('/klima/api/settings/apply',{'token':plan['token']},headers=self.auth())[0],400)
                bad={**document,'receiver':{'enabled':True}}
                self.assertEqual(self.request('/klima/api/settings/preview',{'document':bad,'include_sites':True,'settings':DEFAULTS},headers=self.auth())[0],400)
                self.assertEqual(self.request('/klima/api/settings/preview',{'document':{**document,'exported_at':False},'include_sites':True,'settings':DEFAULTS},headers=self.auth())[0],400)

    def test_climate_calculator_is_read_only_validated_and_session_protected(self):
        value={'temperature_c':20,'humidity_pct':50,'surface_temperature_c':10}
        self.assertEqual(self.request('/klima/api/climate/calculate',value)[0],403)
        status,_,raw=self.request('/klima/api/climate/calculate',value,headers=self.auth())
        self.assertEqual(status,200);result=json.loads(raw)
        self.assertAlmostEqual(result['dew_point_c'],9.26,delta=0.02)
        self.assertFalse(result['condensation_possible'])
        for invalid in ({**value,'humidity_pct':101},{**value,'surface_temperature_c':True},{**value,'unknown':True}):
            self.assertEqual(self.request('/klima/api/climate/calculate',invalid,headers=self.auth())[0],400)

    def test_auto_sync_settings_are_opt_in_and_protected(self):
        auto = json.loads(self.request('/klima/api/autosync')[2])
        self.assertFalse(auto['config']['enabled'])
        value = {'enabled': False, 'interval_minutes': 30}
        self.assertEqual(self.request('/klima/api/autosync', value)[0], 403)
        self.assertEqual(self.request('/klima/api/autosync', value, self.auth())[0], 200)
        self.assertEqual(self.request('/klima/api/autosync', {'enabled': True, 'interval_minutes': 30}, self.auth())[0], 400)
        self.assertFalse(json.loads(self.request('/klima/api/autosync')[2])['config']['enabled'])
        from test_history_jobs import config
        with patch.object(self.app.receiver, 'status', return_value={'config': config()}):
            enabled = {'enabled': True, 'interval_minutes': 30}
            status, _, body = self.request('/klima/api/autosync', enabled, self.auth())
            self.assertEqual(status, 200, body)
            self.assertEqual(json.loads(body)['config']['target']['id'], '12345678')
            with patch.object(self.app.sync, 'busy', return_value=True):
                self.assertEqual(self.request('/klima/api/autosync', value, self.auth())[0], 200)
        self.assertFalse(json.loads(self.request('/klima/api/autosync')[2])['config']['enabled'])

    def test_time_assignment_export_is_explicit_and_preserves_originals(self):
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        snapshot = self.app.history_store.publish('34567890', **decode_capture(capture()))
        query = f"source=device&logger={snapshot['logger']}&snapshot={snapshot['id']}"
        original = self.request('/klima/api/export?' + query)[2]
        self.assertEqual(self.request('/klima/api/export?' + query + '&time_basis=assigned')[0], 400)
        options = {'logger': snapshot['logger'], 'snapshot': snapshot['id'], 'timezone': 'Europe/Berlin', 'timezone_confirmed': True}
        self.assertEqual(self.request('/klima/api/time-assignment', options)[0], 403)
        status, _, payload = self.request('/klima/api/time-assignment', options, self.auth())
        self.assertEqual(status, 200, payload)
        self.assertFalse(json.loads(payload)['date_verified'])
        status, _, mapped = self.request('/klima/api/export?' + query + '&time_basis=assigned')
        self.assertEqual(status, 200, mapped)
        self.assertIn(b'ZugeordneteZeit', mapped)
        self.assertIn(b'+01:00', mapped)
        self.assertIn(b'ZEITZONE_BESTAETIGT_DATUM_UNGEPRUEFT', mapped)
        self.assertEqual(self.request('/klima/api/export?' + query)[2], original)
        self.assertEqual(self.request('/klima/api/history?' + query + '&time_basis=assigned')[0], 400)

    def test_paths_assets_and_mime_types(self):
        for path, mime in (("/klima/", "text/html"), ("/klima/assets/favicon.svg", "image/svg+xml"),
                           ("/klima/favicon.ico", "image/x-icon"), ("/klima/js/app.js", "text/javascript"),
                           ("/klima/assets/echarts.min.js", "text/javascript")):
            status, headers, content = self.request(path)
            self.assertEqual(status, 200, path)
            self.assertIn(mime, headers["Content-Type"])
            self.assertTrue(content)
        self.assertEqual(self.request("/klima")[0], 308)
        for path in ("/", "/klima/../config/settings.json", "/klima/private/profiles.json", "/klima/%2e%2e/config/settings.json"):
            self.assertEqual(self.request(path)[0], 404)

    def test_csrf_origin_and_host_protection(self):
        self.assertEqual(self.request("/klima/api/settings", DEFAULTS)[0], 403)
        self.assertEqual(self.request("/klima/api/settings", DEFAULTS, {"Origin": "http://evil.example", "X-CSRF-Token": self.app.csrf})[0], 403)
        self.assertEqual(self.request("/klima/api/status", headers={"Host": "evil.example"})[0], 403)
        self.assertEqual(self.request("/klima/api/settings", DEFAULTS, self.auth())[0], 200)
        self.assertEqual(json.loads(self.request("/klima/api/settings")[2]), DEFAULTS)
        self.assertEqual(self.request("/klima/api/settings", {**DEFAULTS, "humidity_warning": 95}, self.auth())[0], 400)
        self.assertEqual(json.loads(self.request("/klima/api/settings")[2]), DEFAULTS)

    def test_generate_history_export_and_isolation(self):
        original = self.root / "data/real.csv"
        original.parent.mkdir(exist_ok=True)
        original.write_text("do not change")
        status, _, payload = self.request("/klima/api/simulation", {"days": 1, "interval_minutes": 5, "scenario": "gaps"}, self.auth())
        self.assertEqual(status, 201, payload)
        run = json.loads(payload)
        query = f"run={run['id']}&logger={run['loggers'][0]['id']}"
        status, _, history = self.request("/klima/api/history?" + query)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(history)["source"], "Simulation")
        status, headers, export = self.request("/klima/api/export?" + query)
        self.assertEqual(status, 200)
        self.assertIn("text/csv", headers["Content-Type"])
        self.assertIn("attachment", headers["Content-Disposition"])
        self.assertTrue(export.startswith(b"\xef\xbb\xbfSchema;"))
        self.assertIn(b"Simulation", export)
        self.assertEqual(original.read_text(), "do not change")
        self.assertEqual(self.request("/klima/api/history?run=../real&logger=x")[0], 400)
        self.assertEqual(self.request("/klima/api/history?" + query + "&logger=duplicate")[0], 400)

    def test_busy_generation_rejected(self):
        self.app.generation_lock.acquire()
        try:
            self.assertEqual(self.request("/klima/api/simulation", {"days": 1}, self.auth())[0], 409)
        finally:
            self.app.generation_lock.release()

    def test_multiple_explicit_proxy_origins(self):
        for origin in ("http://deskpi.test", "http://10.43.0.1"):
            host = origin.removeprefix("http://")
            headers = {"Host": host, "Origin": origin, "X-CSRF-Token": self.app.csrf}
            self.assertEqual(self.request("/klima/api/status", headers={"Host": host})[0], 200)
            self.assertEqual(self.request("/klima/api/settings", DEFAULTS, headers)[0], 200)
        self.assertEqual(self.request("/klima/api/settings", DEFAULTS,
                                      {"Host": "deskpi.test", "Origin": "http://not-approved.test", "X-CSRF-Token": self.app.csrf})[0], 403)

    def test_chart_cache_reuses_identical_query_and_invalidates_changed_or_broken_csv(self):
        import csv
        from backend.common.simulation import generate
        from backend.common.chart_cache import ChartCache
        from backend.common.storage import chart_data,FIELDS
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);meta=generate(root,{'days':1,'interval_minutes':60})
            path=f"/klima/api/history?source=simulation&run={meta['id']}&logger={meta['loggers'][0]['id']}"
            cache=ChartCache()
            with patch.object(self.app,'simulation',root),patch.object(self.app,'chart_cache',cache),patch('backend.server.chart_data',wraps=chart_data) as build:
                code,_,first=self.request(path);self.assertEqual(code,200)
                self.assertEqual(self.request(path)[2],first);self.assertEqual(build.call_count,1)
                target=next((root/meta['id']/meta['loggers'][0]['id']).glob('*/*.csv'));original=target.read_bytes()
                with target.open() as stream:rows=list(csv.DictReader(stream,delimiter=';'))
                rows[0]['Temperatur']='31,23'
                with target.open('w',newline='') as stream:
                    writer=csv.DictWriter(stream,FIELDS,delimiter=';',lineterminator='\n');writer.writeheader();writer.writerows(rows)
                code,_,changed=self.request(path);self.assertEqual(code,200);self.assertNotEqual(changed,first);self.assertEqual(build.call_count,2)
                target.write_text('broken header\n');self.assertEqual(self.request(path)[0],400);self.assertEqual(build.call_count,3)
                target.write_bytes(original);self.assertEqual(self.request(path)[2],first);self.assertEqual(build.call_count,4)
                status=json.loads(self.request('/klima/api/status')[2]);self.assertGreaterEqual(status['chart_cache']['hits'],1)

    def test_current_host_window_keeps_single_pass_without_cache_hashing(self):
        from datetime import datetime,timezone
        from backend.common.storage import chart_data
        stamp=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
        rows=[{'Zeitstempel':stamp,'Temperatur':'20','Feuchte':'50'}]
        path='/klima/api/history?source=live&logger=bt06-12345678&end='+stamp
        with patch.object(self.app,'loggers',return_value=[{'id':'bt06-12345678'}]),patch.object(self.app.live_store,'rows',side_effect=lambda *args:iter(rows)),patch('backend.server.csv_version') as version,patch('backend.server.chart_data',wraps=chart_data) as build:
            self.assertEqual(self.request(path)[0],200);self.assertEqual(self.request(path)[0],200)
            self.assertEqual(build.call_count,2);version.assert_not_called()

    def test_device_history_chart_still_verifies_originals_on_each_request(self):
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        with tempfile.TemporaryDirectory() as folder:
            store=HistoryStore(Path(folder));meta=store.publish('12345678',**decode_capture(capture()))
            path=f"/klima/api/history?source=device&logger={meta['logger']}&snapshot={meta['id']}"
            with patch.object(self.app,'history_store',store):
                self.assertEqual(self.request(path)[0],200);self.assertEqual(self.request(path)[0],200)
                target=store.root/meta['logger']/meta['id']/'capture.csv';target.write_bytes(target.read_bytes()+b'broken')
                self.assertEqual(self.request(path)[0],400)

    def test_csv_preparation_failure_and_concurrency_never_return_partial_success(self):
        from backend.common.storage import FIELDS
        closed=[]
        def broken_rows(*args,**kwargs):
            try:
                yield dict.fromkeys(FIELDS,'')
                raise OSError('synthetic source failure')
            finally:closed.append(True)
        from backend.common.simulation import generate
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);meta=generate(root,{'days':1,'interval_minutes':60})
            path=f"/klima/api/export?source=simulation&run={meta['id']}&logger={meta['loggers'][0]['id']}"
            with patch.object(self.app,'simulation',root),patch('backend.server.rows_in_range',side_effect=broken_rows):
                code,headers,body=self.request(path)
                self.assertEqual(code,503);self.assertTrue(headers['Content-Type'].startswith('application/json'))
                self.assertNotIn('Content-Disposition',headers);self.assertEqual(closed,[True])
            with patch.object(self.app,'simulation',root):
                self.app.export_lock.acquire()
                try:self.assertEqual(self.request(path)[0],409)
                finally:self.app.export_lock.release()
                code,headers,body=self.request(path)
                self.assertEqual(code,200);self.assertEqual(int(headers['Content-Length']),len(body));self.assertTrue(body.startswith(b'\xef\xbb\xbf'))

    def test_csv_transport_failure_closes_connection_without_appended_error_json(self):
        from backend.common.simulation import generate
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);meta=generate(root,{'days':1,'interval_minutes':60})
            path=f"/klima/api/export?source=simulation&run={meta['id']}&logger={meta['loggers'][0]['id']}"
            def interrupted(source,target,length):
                target.write(source.read(5));raise OSError('synthetic transport failure')
            with patch.object(self.app,'simulation',root),patch('backend.server.shutil.copyfileobj',side_effect=interrupted):
                connection=http.client.HTTPConnection('127.0.0.1',self.port,timeout=10)
                try:
                    connection.request('GET',path);response=connection.getresponse();self.assertEqual(response.status,200)
                    with self.assertRaises(http.client.IncompleteRead) as failure:response.read()
                    self.assertEqual(len(failure.exception.partial),5);self.assertNotIn(b'error',failure.exception.partial)
                finally:connection.close()
            self.assertTrue(self.app.export_lock.acquire(blocking=False));self.app.export_lock.release()

    def test_simulation_diagnostics_validates_run_scope_lock_and_damage(self):
        from backend.common.simulation import generate
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);meta=generate(root,{'days':1,'interval_minutes':60,'end':'2026-11-01T00:00:00+00:00'})
            query='?run='+meta['id']
            with patch.object(self.app,'simulation',root),patch.object(self.app.receiver,'start') as start:
                code,_,body=self.request('/klima/api/diagnostics/simulation'+query)
                self.assertEqual(code,200);result=json.loads(body);self.assertEqual(result['state'],'ok');self.assertFalse(result['checksums_available'])
                for suffix in ('',query+'&repair=1',query+'&run=another','?run=../private'):
                    self.assertEqual(self.request('/klima/api/diagnostics/simulation'+suffix)[0],400)
                self.app.diagnostics_lock.acquire()
                try:self.assertEqual(self.request('/klima/api/diagnostics/simulation'+query)[0],409)
                finally:self.app.diagnostics_lock.release()
                path=next((root/meta['id']/meta['loggers'][0]['id']).glob('*/*.csv'));damaged=path.read_bytes()+b'bad';path.write_bytes(damaged)
                code,_,body=self.request('/klima/api/diagnostics/simulation'+query)
                self.assertEqual(code,200);self.assertEqual(json.loads(body)['state'],'error');self.assertEqual(path.read_bytes(),damaged)
                start.assert_not_called()

    def test_history_diagnostics_validates_scope_lock_and_corruption_without_bluetooth(self):
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        with tempfile.TemporaryDirectory() as folder:
            store=HistoryStore(Path(folder));meta=store.publish('12345678',**decode_capture(capture()))
            query=f"?logger={meta['logger']}&snapshot={meta['id']}"
            with patch.object(self.app,'history_store',store),patch.object(self.app.receiver,'start') as start:
                code,_,body=self.request('/klima/api/diagnostics/history'+query)
                self.assertEqual(code,200);result=json.loads(body)
                self.assertEqual(result['state'],'ok');self.assertEqual(result['rows_checked'],3);self.assertFalse(result['clock_verified'])
                self.assertEqual(self.request('/klima/api/diagnostics/history')[0],400)
                self.assertEqual(self.request('/klima/api/diagnostics/history'+query+'&repair=1')[0],400)
                self.assertEqual(self.request('/klima/api/diagnostics/history'+query+'&logger=another')[0],400)
                self.app.diagnostics_lock.acquire()
                try:self.assertEqual(self.request('/klima/api/diagnostics/history'+query)[0],409)
                finally:self.app.diagnostics_lock.release()
                path=store.root/meta['logger']/meta['id']/'capture.csv';damaged=path.read_bytes()+b'broken';path.write_bytes(damaged)
                code,_,body=self.request('/klima/api/diagnostics/history'+query)
                self.assertEqual(code,200);self.assertEqual(json.loads(body)['state'],'error');self.assertEqual(path.read_bytes(),damaged)
                start.assert_not_called()

    def test_live_exposes_session_warning_status_without_starting_receiver(self):
        self.assertIs(self.app.receiver.warnings,self.app.warnings)
        with patch.object(self.app.receiver,'start') as start:
            code,_,body=self.request('/klima/api/live')
        self.assertEqual(code,200);start.assert_not_called()
        warnings=json.loads(body)['warnings']
        self.assertEqual(warnings['scope'],'new_persisted_host_samples')
        self.assertEqual(warnings['entries'],[]);self.assertEqual(warnings['active_count'],0)

    def test_storage_diagnostics_is_read_only_serialized_and_rejects_parameters(self):
        with patch('backend.server.inspect_live',return_value={'state':'empty'}) as inspect,patch.object(self.app.receiver,'start') as start:
            code,_,body=self.request('/klima/api/diagnostics/storage')
            self.assertEqual(code,200);self.assertEqual(json.loads(body)['state'],'empty')
            inspect.assert_called_once_with(self.app.root/'data');start.assert_not_called()
            self.assertEqual(self.request('/klima/api/diagnostics/storage?repair=1')[0],400)
            inspect.reset_mock();self.app.diagnostics_lock.acquire()
            try:self.assertEqual(self.request('/klima/api/diagnostics/storage')[0],409)
            finally:self.app.diagnostics_lock.release()
            inspect.assert_not_called()
            self.assertEqual(self.request('/klima/api/diagnostics/storage',headers={'Host':'unapproved.test'})[0],403)

    def test_real_source_export_is_separate_and_requires_known_logger(self):
        from datetime import datetime, timezone
        payload = bytearray(24)
        payload[:3] = bytes.fromhex("090205")
        payload[4:8] = bytes.fromhex("12345678")
        payload[11], payload[12] = 100, 2
        payload[15:19] = bytes.fromhex("c9002602")
        reading = decode(payload).json()
        self.app.live_store.append(reading, -55, datetime.now(timezone.utc).isoformat())
        status, _, body = self.request("/klima/api/history?source=live&logger=bt06-12345678")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["source"], "BLE-Advertising")
        self.assertEqual(json.loads(body)["raw_count"], 1)
        status, headers, body = self.request("/klima/api/export?source=live&logger=bt06-12345678")
        self.assertEqual(status, 200)
        self.assertIn(b"Batteriespannung", body)
        self.assertIn(b"Host-Empfang", body)
        self.assertNotIn(b"Simulation", body)
        self.assertEqual(self.request("/klima/api/history?source=live&run=x&logger=bt06-12345678")[0], 400)
        self.assertEqual(self.request("/klima/api/history?source=live&logger=bt06-87654321")[0], 400)
        self.assertEqual(self.request("/klima/api/history?source=unknown&logger=bt06-12345678")[0], 400)

    def test_device_settings_are_read_only_explicit_and_share_radio_lock(self):
        from settings_fixture import observation
        from test_history_jobs import config
        self.assertEqual(self.request('/klima/api/device-settings/read', {})[0], 403)
        self.assertEqual(self.request('/klima/api/device-settings/read', {}, self.auth())[0], 400)
        saved = self.app.device_settings.save('45678901', observation())
        selected = config();selected['device']['id'] = '45678901'
        with patch.object(self.app.receiver, 'status', return_value={'config': selected}), patch('backend.linux.settings_reader.known_device') as radio:
            status, _, body = self.request('/klima/api/device-settings')
            self.assertEqual(status, 200)
            value = json.loads(body)
            self.assertTrue(value['read_only'])
            self.assertEqual(value['settings']['values']['record_interval_seconds'], 1230)
            radio.assert_not_called()
            with patch.object(self.app.sync, 'busy', return_value=True):
                self.assertEqual(self.request('/klima/api/device-settings/read', {}, self.auth())[0], 409)
            with patch.object(self.app.sync, 'start', return_value={'state': 'running'}) as start:
                self.assertEqual(self.request('/klima/api/device-settings/read', {}, self.auth())[0], 202)
                self.assertEqual(start.call_args.args[0], {'mode': 'settings'})
        self.assertEqual(self.request('/klima/api/device-settings/write', {}, self.auth())[0], 404)

    def test_settings_preview_requires_current_selected_capture_and_never_starts_bluetooth(self):
        from settings_fixture import observation
        from test_history_jobs import config
        saved = self.app.device_settings.save('56789012', observation())
        selected = config(); selected['device']['id'] = '56789012'
        value = {'base_capture': saved['capture'], 'changes': {'broadcast_interval_seconds': 1}}
        self.assertEqual(self.request('/klima/api/device-settings/preview', value)[0], 403)
        with patch.object(self.app.receiver, 'status', return_value={'config': selected}), patch.object(self.app.sync, 'start') as start, patch.object(self.app.receiver, 'stop') as stop:
            status, _, body = self.request('/klima/api/device-settings/preview', value, self.auth())
            self.assertEqual(status, 200, body)
            result = json.loads(body)
            self.assertFalse(result['write_available'])
            self.assertEqual(result['changes'][0]['after'], 1)
            start.assert_not_called(); stop.assert_not_called()
            self.assertEqual(self.app.device_settings.latest('56789012'), saved)
            with patch.object(self.app.sync, 'busy', return_value=True):
                self.assertEqual(self.request('/klima/api/device-settings/preview', value, self.auth())[0], 409)
            self.app.device_settings.save('56789012', observation())
            self.assertEqual(self.request('/klima/api/device-settings/preview', value, self.auth())[0], 400)
            selected['device']['id'] = '87654321'
            self.assertEqual(self.request('/klima/api/device-settings/preview', value, self.auth())[0], 400)
        for route in ('write', 'save'):
            self.assertEqual(self.request('/klima/api/device-settings/' + route, value, self.auth())[0], 404)

    def test_configuration_endpoints_require_explicit_preparation_confirmation_and_shared_lock(self):
        status, _, body = self.request('/klima/api/device-settings/configuration')
        self.assertEqual(status, 200)
        self.assertIsNone(json.loads(body)['prepared'])
        self.assertFalse(json.loads(body)['reset_available'])
        for route in ('prepare', 'apply', 'cancel', 'verify'):
            path = '/klima/api/device-settings/' + route
            self.assertEqual(self.request(path, {})[0], 403)
            with patch.object(self.app.sync, 'busy', return_value=True):
                self.assertEqual(self.request(path, {}, self.auth())[0], 409)
        self.assertEqual(self.request('/klima/api/device-settings/prepare', {}, self.auth())[0], 400)
        self.assertEqual(self.request('/klima/api/device-settings/apply', {'token':'invented','confirm_history_loss':True,'confirm_stop':True}, self.auth())[0], 400)
        self.assertEqual(self.request('/klima/api/device-settings/cancel', {}, self.auth())[0], 200)
        self.assertEqual(self.request('/klima/api/device-settings/verify', {}, self.auth())[0], 400)
        self.assertEqual(self.request('/klima/api/device-settings/verify', {'confirmed':True}, self.auth())[0], 400)
        for mode in ('configuration_prepare', 'configuration_write', 'configuration_verify'):
            self.assertEqual(self.request('/klima/api/sync', {'mode':mode}, self.auth())[0], 400)

    def test_recording_routes_are_protected_and_cannot_be_started_through_sync(self):
        status,_,body=self.request('/klima/api/recording')
        self.assertEqual(status,200);self.assertIsNone(json.loads(body)['prepared'])
        for action in ('prepare','start','verify','cancel'):
            path='/klima/api/recording/'+action
            self.assertEqual(self.request(path,{})[0],403)
            with patch.object(self.app.sync,'busy',return_value=True):
                self.assertEqual(self.request(path,{},self.auth())[0],409)
            self.assertEqual(self.request(path,{},self.auth())[0],200 if action=='cancel' else 400)
        for mode in ('recording_prepare','recording_start','recording_verify'):
            self.assertEqual(self.request('/klima/api/sync',{'mode':mode},self.auth())[0],400)

    def test_device_history_chart_export_and_snapshot_access(self):
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        result = self.app.history_store.publish('23456789', **decode_capture(capture()))
        query = f"source=device&logger={result['logger']}&snapshot={result['id']}"
        status, _, body = self.request('/klima/api/history?' + query)
        self.assertEqual(status, 200, body)
        chart = json.loads(body)
        self.assertFalse(chart['clock_verified'])
        self.assertEqual(chart['axis_basis'], 'device_calendar')
        self.assertEqual(chart['raw_count'], 3)
        status, headers, body = self.request('/klima/api/export?' + query)
        self.assertEqual(status, 200)
        self.assertIn(b'Geraetekalender', body)
        self.assertIn(b'ZEIT_UNGEPRUEFT', body)
        self.assertNotIn(b'Host-Empfang', body)
        self.assertEqual(len(json.loads(self.request('/klima/api/snapshots')[2])['snapshots']), 1)
        for invalid in (query+'&run=x', 'source=device&logger=bt06-23456789&snapshot=missing',
                        'source=live&logger=bt06-12345678&snapshot=x'):
            self.assertEqual(self.request('/klima/api/history?'+invalid)[0], 400)
        self.assertEqual(self.request('/klima/api/sync', {})[0], 403)
        self.assertEqual(self.request('/klima/api/sync', {}, self.auth())[0], 400)
        first_series = json.loads(self.request('/klima/api/series')[2])['series']
        self.assertEqual(len(first_series), 1)
        self.assertEqual(first_series[0]['count'], 3)
        original = decode_capture(capture())
        begin = int.from_bytes(original['metadata'][2:6], 'little')
        extended = self.app.history_store.publish('23456789', **decode_capture(capture(seconds=[begin + i * 600 for i in range(4)])))
        series = json.loads(self.request('/klima/api/series')[2])['series']
        self.assertEqual(len(series), 1)
        self.assertEqual(series[0]['id'], extended['id'])
        self.assertEqual(series[0]['member_count'], 2)
        self.assertEqual(len(json.loads(self.request('/klima/api/snapshots')[2])['snapshots']), 2)

    def test_history_job_locks_radio_controls_but_leaves_reads_available(self):
        with patch.object(self.app.sync, 'busy', return_value=True):
            for route in ('sync','ble','live/start','live/stop'):
                self.assertEqual(self.request('/klima/api/'+route, {}, self.auth())[0], 409)
            for route in ('sync','snapshots','series','status','live'):
                self.assertEqual(self.request('/klima/api/'+route)[0], 200)

    def test_capture_requires_explicit_verified_selection(self):
        self.assertEqual(self.request("/klima/api/live/start", {}, self.auth())[0], 400)
        self.assertEqual(self.request("/klima/api/live/start", {"device": "AA:BB:CC:DD:EE:FF"}, self.auth())[0], 400)
        self.app.bluetooth.candidates["AA:BB:CC:DD:EE:FF"] = "hci0"
        self.app.bluetooth.candidate_details["AA:BB:CC:DD:EE:FF"] = {"address": "AA:BB:CC:DD:EE:FF", "name": "Synthetic test logger", "bt06": {"device_id": "12345678", "firmware": "2.05"}}
        with patch.object(self.app.receiver, "start", return_value={"state": "starting"}) as start:
            status = self.request("/klima/api/live/start", {"device": "AA:BB:CC:DD:EE:FF", "adapter": "hci0", "save_interval_seconds": 60}, self.auth())[0]
            self.assertEqual(status, 202)
            self.assertEqual(start.call_args.args[0]["device"]["id"], "12345678")
        self.assertEqual(self.request("/klima/api/live/stop", {})[0], 403)

    def test_clock_routes_keep_csrf_and_dispatch_only_to_clock_workflow(self):
        status,_,payload=self.request('/klima/api/clock')
        self.assertEqual(status,200);self.assertIsNone(json.loads(payload)['prepared'])
        for route,method,body in (('prepare','prepare',{'accept_unread_history_loss':True}),('apply','apply',{'token':'synthetic','confirm_clock_change':True,'confirm_history_loss':True}),('cancel','cancel',{})):
            with patch.object(self.app.clock,method,return_value={'state':'running'}) as call:
                self.assertEqual(self.request('/klima/api/clock/'+route,body)[0],403);call.assert_not_called()
                self.assertEqual(self.request('/klima/api/clock/'+route,body,self.auth())[0],200 if route=='cancel' else 202)
                call.assert_called_once_with(body)
                with patch.object(self.app.sync,'busy',return_value=True):
                    self.assertEqual(self.request('/klima/api/clock/'+route,body,self.auth())[0],409)
                self.assertEqual(call.call_count,1)

    def test_selected_basis_and_single_automatic_read_keep_control_guards(self):
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        with tempfile.TemporaryDirectory() as folder:
            store=HistoryStore(Path(folder));seconds=[1700000000+i*600 for i in range(20)]
            first=store.publish('12345678',**decode_capture(capture(seconds)))
            store.publish('12345678',**decode_capture(capture([s+100000 for s in seconds])))
            selected={'device':{'id':'12345678'}}
            with patch.object(self.app,'history_store',store),patch.object(self.app.receiver,'status',return_value={'config':selected}),patch.object(self.app.bluetooth,'status',return_value={'state':'idle'}):
                self.assertFalse(json.loads(self.request('/klima/api/sync/basis')[2])['available'])
                request={'snapshot':first['id']}
                self.assertEqual(self.request('/klima/api/sync/basis',request)[0],403)
                self.assertEqual(self.request('/klima/api/sync/basis',{'snapshot':17},self.auth())[0],400)
                status,_,payload=self.request('/klima/api/sync/basis',request,self.auth())
                self.assertEqual(status,200);self.assertEqual(json.loads(payload)['resolved_snapshot'],first['id'])
                enabled=self.app.auto_sync.config['enabled']
                with patch.object(self.app.sync,'start',return_value={'state':'running'}) as start:
                    self.assertEqual(self.request('/klima/api/sync/test',{})[0],403);start.assert_not_called()
                    self.assertEqual(self.request('/klima/api/sync/test',{},self.auth())[0],202)
                    start.assert_called_once_with({'mode':'incremental'},automatic=True)
                    self.assertEqual(self.app.auto_sync.config['enabled'],enabled)
                with patch.object(self.app.sync,'busy',return_value=True):
                    for route,body in (('sync/basis',request),('sync/test',{})):
                        self.assertEqual(self.request('/klima/api/'+route,body,self.auth())[0],409)

    def test_memory_inventory_uses_selected_verified_history_and_failure_keeps_settings_visible(self):
        from types import SimpleNamespace
        from backend.common.history_store import HistoryStore
        from backend.common.history_capture import decode_capture
        from history_fixture import capture
        with tempfile.TemporaryDirectory() as folder:
            store=HistoryStore(Path(folder));store.publish('12345678',**decode_capture(capture([1700000000+i*600 for i in range(20)])))
            settings=SimpleNamespace(latest=lambda device:{'values':{'record_interval_seconds':600}})
            with patch.object(self.app,'history_store',store),patch.object(self.app,'device_settings',settings),patch.object(self.app.receiver,'status',return_value={'config':{'device':{'id':'12345678'}}}):
                status,_,payload=self.request('/klima/api/device-settings');data=json.loads(payload)
                self.assertEqual(status,200);self.assertEqual(data['memory_estimate']['archived_count'],20)
                self.assertIsNone(data['memory_estimate']['remaining_seconds'])
                for error in (ValueError,KeyError,TypeError,OSError):
                    with patch.object(store,'incremental_base',side_effect=error('synthetic damaged archive')):
                        status,_,payload=self.request('/klima/api/device-settings');data=json.loads(payload)
                        self.assertEqual(status,200);self.assertEqual(data['settings']['values']['record_interval_seconds'],600)
                        self.assertIn('inventory_error',data['memory_estimate']);self.assertNotIn('archived_count',data['memory_estimate'])

    def test_event_site_filter_matches_export_without_reassigning_legacy_rows(self):
        import csv,io
        from backend.common.events import EventStore
        with tempfile.TemporaryDirectory() as folder:
            events=EventStore(Path(folder));a='site-'+'a'*32;b='site-'+'b'*32
            for site in [None,a,b,a]:
                events.append('receiver.error','error','Synthetic site event.',logger='bt06-12345678',details={'site_id':site} if site else {})
            with patch.object(self.app,'events',events):
                status,_,body=self.request('/klima/api/events?site='+a+'&limit=1')
                result=json.loads(body);self.assertEqual(status,200);self.assertTrue(result['truncated'])
                self.assertEqual(json.loads(result['events'][0]['DetailsJSON'])['site_id'],a)
                status,_,body=self.request('/klima/api/events/export?site='+a)
                rows=list(csv.DictReader(io.StringIO(body.decode('utf-8-sig')),delimiter=';'))
                self.assertEqual(status,200);self.assertEqual(len(rows),2)
                self.assertTrue(all(json.loads(row['DetailsJSON'])['site_id']==a for row in rows))
                for query in ['site=bad','site=','site='+a+'&site='+b]:
                    for route in ['events','events/export']:
                        self.assertEqual(self.request('/klima/api/'+route+'?'+query)[0],400)

    def test_battery_note_requires_csrf_confirmation_and_selected_logger(self):
        from test_live import config
        value={'logger':'bt06-12345678','confirm_replacement':True}
        with patch.object(self.app.receiver,'config',config()):
            self.assertEqual(self.request('/klima/api/live/battery-replacement',value)[0],403)
            for invalid in ({},dict(value,confirm_replacement=False),dict(value,logger='bt06-87654321')):
                self.assertEqual(self.request('/klima/api/live/battery-replacement',invalid,self.auth())[0],400)
            status,_,body=self.request('/klima/api/live/battery-replacement',value,self.auth())
            self.assertEqual(status,201,body);event=json.loads(body)['event']
            self.assertEqual(event['Typ'],'device.battery_replaced');self.assertEqual(event['Quelle'],'user')
            status,_,body=self.request('/klima/api/events?type=device.battery_replaced')
            self.assertEqual(status,200);self.assertEqual(json.loads(body)['events'][0]['EreignisID'],event['EreignisID'])
            status,headers,body=self.request('/klima/api/events/export?type=device.battery_replaced')
            self.assertEqual(status,200);self.assertIn(b'device.battery_replaced',body)
            with patch.object(self.app.events,'append',side_effect=OSError('synthetic disk failure')):
                self.assertEqual(self.request('/klima/api/live/battery-replacement',value,self.auth())[0],503)

    def test_private_manual_download_has_pdf_mime_and_bounded_registered_route(self):
        from backend.common.manuals import Manuals
        with tempfile.TemporaryDirectory() as folder:
            manuals=Manuals(Path(folder)/'manuals');pdf=b'%PDF-1.4\n% synthetic manual fixture\n%%EOF\n'
            manuals.install('bt06-v1-4-en',pdf)
            with patch.object(self.app,'manuals',manuals):
                status,_,body=self.request('/klima/api/manuals');info=json.loads(body)['manuals'][0]
                self.assertEqual(status,200);self.assertTrue(info['available']);self.assertNotIn(folder,body.decode())
                status,headers,body=self.request(info['href'])
                self.assertEqual(status,200);self.assertEqual(headers['Content-Type'],'application/pdf');self.assertEqual(body,pdf)
                self.assertIn('attachment',headers['Content-Disposition']);self.assertEqual(headers['X-Content-Type-Options'],'nosniff')
                for path in ('/klima/manuals/unknown.pdf','/klima/manuals/../outside.pdf',info['href']+'?path=/etc/passwd'):
                    self.assertEqual(self.request(path)[0],404)
                (manuals.root/'bt06-v1-4-en.pdf').unlink()
                self.assertEqual(self.request(info['href'])[0],404)
                self.assertFalse(json.loads(self.request('/klima/api/manuals')[2])['manuals'][0]['available'])


if __name__ == "__main__":
    unittest.main()
