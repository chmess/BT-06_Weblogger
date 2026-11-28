import os
import tempfile
import threading
import unittest
from pathlib import Path
from backend.common.bt06 import decode
from backend.common.live_store import LiveStore,PrefixReader
from test_live import frame


class LiveSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.store=LiveStore(self.root);self.reading=decode(frame()).json();self.logger='bt06-12345678'
        self.store.append(self.reading,-55,'2026-01-01T00:00:00+00:00')
        self.store.append(self.reading,-55,'2026-01-01T00:01:00+00:00')

    def test_append_finishes_while_reader_is_open_and_new_row_waits_for_next_request(self):
        rows=self.store.rows(self.logger);first=next(rows);done=threading.Event();errors=[]
        def append():
            try:self.store.append(self.reading,-55,'2026-01-01T00:02:00+00:00')
            except Exception as exc:errors.append(exc)
            finally:done.set()
        worker=threading.Thread(target=append);worker.start()
        try:self.assertTrue(done.wait(2),'Schreiber wird vom langsamen Leser blockiert')
        finally:rows.close() if not done.is_set() else None;worker.join(2)
        self.assertEqual(errors,[]);remaining=list(rows);self.assertEqual(len([first,*remaining]),2)
        self.assertEqual(len(list(self.store.rows(self.logger))),3)

    def test_month_created_after_capture_is_not_mixed_into_current_request(self):
        rows=self.store.rows(self.logger);next(rows)
        self.store.append(self.reading,-55,'2026-02-01T00:00:00+00:00')
        self.assertEqual(len(list(rows)),1);self.assertEqual(len(list(self.store.rows(self.logger))),3)

    def test_replaced_or_truncated_later_month_fails_without_repair(self):
        self.store.append(self.reading,-55,'2026-02-01T00:00:00+00:00')
        rows=self.store.rows(self.logger);next(rows)
        path=self.root/self.logger/'2026/2026-02.csv';replacement=path.with_suffix('.new');replacement.write_bytes(path.read_bytes());os.replace(replacement,path)
        with self.assertRaises(ValueError):list(rows)
        rows=self.store.rows(self.logger);next(rows);path.write_bytes(b'')
        with self.assertRaises(ValueError):list(rows)
        self.assertEqual(path.read_bytes(),b'')

    def test_incomplete_tail_and_invalid_range_fail_and_month_filter_stays_exact(self):
        self.assertEqual(len(list(self.store.rows(self.logger,'2026-01-01T00:01:00Z'))),1)
        self.assertEqual(list(self.store.rows(self.logger,'2026-02-01T00:00:00Z')),[])
        with self.assertRaises(ValueError):list(self.store.rows(self.logger,'2026-02-01T00:00:00Z','2026-01-01T00:00:00Z'))
        path=next((self.root/self.logger).glob('*/*.csv'));original=path.read_bytes();path.write_bytes(original[:-1])
        with self.assertRaises(ValueError):list(self.store.rows(self.logger))
        self.assertEqual(path.read_bytes(),original[:-1])
