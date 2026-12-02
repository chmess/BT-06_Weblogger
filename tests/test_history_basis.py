import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from backend.common.history_store import HistoryStore
from backend.common.history_capture import decode_capture
from history_fixture import capture


class BasisTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.store=HistoryStore(self.root/'history')
        self.seconds=[1700000000+i*600 for i in range(20)]
        self.base=self.publish(self.seconds);self.other=self.publish([s+100000 for s in self.seconds]);self.logger=self.base['logger']
    def tearDown(self):self.temp.cleanup()
    def publish(self,seconds,values=None):return self.store.publish('12345678',**decode_capture(capture(seconds,values)))

    def test_explicit_choice_preserves_both_cycles_and_survives_restart(self):
        before={str(p.relative_to(self.store.root)):p.read_bytes() for p in self.store.root.rglob('*') if p.is_file()}
        self.assertIsNone(self.store.incremental_base(self.logger))
        self.store.select_incremental_base(self.logger,self.base['id'])
        self.store=HistoryStore(self.store.root)
        self.assertEqual(self.store.incremental_base(self.logger)['snapshot'],self.base['id'])
        for name,raw in before.items():self.assertEqual((self.store.root/name).read_bytes(),raw)
        self.assertEqual(len(self.store.snapshots()),2)
        self.store.select_incremental_base(self.logger,None)
        self.assertIsNone(self.store.incremental_base(self.logger))

    def test_choice_follows_unique_prefix_and_blocks_divergent_descendants(self):
        self.store.select_incremental_base(self.logger,self.base['id'])
        seconds=self.seconds+[self.seconds[-1]+600];extended=self.publish(seconds)
        self.assertEqual(self.store.incremental_base(self.logger)['snapshot'],extended['id'])
        values=[bytes.fromhex('c8005802')]*20+[bytes.fromhex('c9005802')]
        self.publish(seconds,values)
        self.assertIsNone(self.store.incremental_base(self.logger))
        self.store.select_incremental_base(self.logger,extended['id'])
        self.assertEqual(self.store.incremental_base(self.logger)['snapshot'],extended['id'])

    def test_missing_short_or_invalid_choice_is_blocked(self):
        short=self.publish([s+200000 for s in self.seconds[:15]])
        for value in (17,'../wrong','f'*64,short['id']):
            with self.subTest(value=value),self.assertRaises(ValueError):self.store.select_incremental_base(self.logger,value)
        self.assertIsNone(self.store.incremental_base(self.logger))

    def test_corrupt_selection_never_silently_chooses_another_cycle(self):
        self.store.select_incremental_base(self.logger,self.base['id']);path=self.store.root/'incremental-bases.json'
        for value in ('invalid',json.dumps({'schema_version':1,'selections':{self.logger:17}})):
            path.write_text(value)
            with self.assertRaises(ValueError):self.store.incremental_base(self.logger)
            self.assertEqual(path.read_text(),value)

    def test_selection_write_failure_retains_original_choice(self):
        self.store.select_incremental_base(self.logger,self.base['id'])
        with patch('backend.common.history_store.atomic_json',side_effect=OSError('synthetic disk failure')):
            with self.assertRaises(OSError):self.store.select_incremental_base(self.logger,self.other['id'])
        self.assertEqual(self.store.incremental_status(self.logger)['selected_snapshot'],self.base['id'])


if __name__=='__main__':unittest.main()
