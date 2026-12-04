import json
import tempfile
import unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from backend.common.events import EventStore
from backend.common.sites import SiteStore
from test_sites import CRITERIA


class EventSiteTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.now=datetime(2026,1,1,tzinfo=timezone.utc)
        self.sites=SiteStore(self.root/'sites.json',clock=lambda:self.now)
        self.events=EventStore(self.root/'events',self.sites.resolve)
        self.ids=[]
        for name in ['Ort A','Ort B']:
            self.now+=timedelta(seconds=1)
            result=self.sites.save({'revision':self.sites.snapshot()['revision'],'id':None,'values':{'name':name,'room':'','description':'','criteria':CRITERIA}})
            self.ids.append(result['site']['id'])

    def assign(self,logger,site):
        self.now+=timedelta(seconds=1)
        self.sites.assign({'revision':self.sites.snapshot()['revision'],'logger':logger,'site_id':site})

    def emit(self,logger='bt06-12345678',details=None):
        return self.events.append('receiver.error','error','Synthetisches Ereignis.',logger=logger,details=details,at=self.now.isoformat())

    def test_persisted_site_survives_logger_move_and_resolver_replacement(self):
        legacy=self.emit();self.assign('bt06-12345678',self.ids[0]);first=self.emit()
        self.assign('bt06-12345678',self.ids[1]);second=self.emit()
        self.assign('bt06-87654321',self.ids[0]);replacement=self.emit('bt06-87654321')
        raw={p:p.read_bytes() for p in self.events.root.glob('*/*.csv')}
        self.events.site_resolver=lambda *args:None
        filtered=self.events.query(site=self.ids[0])['events']
        self.assertEqual({e['EreignisID'] for e in filtered},{first['EreignisID'],replacement['EreignisID']})
        self.assertEqual(self.events.query(site=self.ids[1])['events'],[second])
        self.assertEqual(len(self.events.query()['events']),4)
        self.assertNotIn('site_id',json.loads(legacy['DetailsJSON']))
        self.assertEqual(raw,{p:p.read_bytes() for p in raw})

    def test_explicit_old_site_and_details_are_not_overwritten(self):
        self.assign('bt06-12345678',self.ids[1]);details={'site_id':self.ids[0],'assignment_id':'previous'}
        result=self.emit(details=details)
        self.assertEqual(json.loads(result['DetailsJSON']),details)
        self.assertEqual(details,{'site_id':self.ids[0],'assignment_id':'previous'})
        self.assertEqual(self.events.query(site=self.ids[0])['events'],[result])

    def test_filter_precedes_limit_and_csv_rows_match_all_hits(self):
        for i in range(4):
            self.assign('bt06-12345678',self.ids[i%2]);self.emit()
        result=self.events.query(limit=1,site=self.ids[0],logger='bt06-12345678',level='error',event_type='receiver.error')
        self.assertTrue(result['truncated']);self.assertEqual(len(result['events']),1)
        rows=list(self.events.rows(site=self.ids[0]));self.assertEqual(len(rows),2)
        self.assertEqual(result['events'][0],rows[-1])
        for value in ['', '../private', 7]:
            with self.assertRaises(ValueError):self.events.query(site=value)
            with self.assertRaises(ValueError):list(self.events.rows(site=value))
