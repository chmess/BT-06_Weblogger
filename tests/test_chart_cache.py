import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
from backend.common.chart_cache import ChartCache,csv_version


class ChartCacheTests(unittest.TestCase):
    def test_identical_version_reuses_immutable_body_and_lru_stays_bounded(self):
        cache=ChartCache(max_entries=2,max_bytes=6);build=Mock(return_value=b'one')
        self.assertEqual(cache.get('a',lambda:1,build),b'one');self.assertEqual(cache.get('a',lambda:1,build),b'one');build.assert_called_once()
        cache.get('b',lambda:1,lambda:b'two');cache.get('a',lambda:1,build);cache.get('c',lambda:1,lambda:b'tri')
        self.assertEqual(set(cache.entries),{'a','c'});self.assertEqual(cache.status()['bytes'],6)
        cache.get('large',lambda:1,lambda:b'oversized');self.assertNotIn('large',cache.entries)
        self.assertEqual(cache.get('a',lambda:2,lambda:b'new'),b'new')

    def test_changes_during_compute_and_unavailable_versions_never_cache(self):
        cache=ChartCache();versions=iter((1,2))
        self.assertEqual(cache.get('key',lambda:next(versions),lambda:b'body'),b'body');self.assertEqual(cache.status()['entries'],0)
        cache.get('key',lambda:1,lambda:b'old');self.assertEqual(cache.get('key',lambda:None,lambda:b'fresh'),b'fresh');self.assertEqual(cache.status()['entries'],0)

    def test_failed_build_is_not_cached_and_releases_compute_gate(self):
        cache=ChartCache()
        with self.assertRaises(ValueError):cache.get('key',lambda:1,Mock(side_effect=ValueError('invalid CSV')))
        self.assertFalse(cache.status()['computing']);self.assertEqual(cache.get('key',lambda:1,lambda:b'ok'),b'ok')

    def test_concurrent_identical_requests_build_once_without_blocking_status(self):
        cache=ChartCache();entered=threading.Event();release=threading.Event();calls=[];results=[]
        def build():
            calls.append(True);entered.set();self.assertTrue(release.wait(3));return b'result'
        def query():results.append(cache.get('key',lambda:1,build))
        a=threading.Thread(target=query);a.start();self.assertTrue(entered.wait(2));b=threading.Thread(target=query);b.start()
        self.assertTrue(cache.status()['computing']);release.set();a.join(3);b.join(3)
        self.assertFalse(a.is_alive() or b.is_alive());self.assertEqual(calls,[True]);self.assertEqual(results,[b'result',b'result'])

    def test_file_changes_replacement_addition_and_deletion_invalidate(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'demo-room/2026/2026-01.csv';path.parent.mkdir(parents=True);path.write_text('one')
            first=csv_version(root,['demo-room']);stamp=path.stat();path.write_text('two');os.utime(path,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
            second=csv_version(root,['demo-room']);self.assertNotEqual(first,second)
            alternate=path.with_suffix('.new');alternate.write_text('two');os.replace(alternate,path);third=csv_version(root,['demo-room']);self.assertNotEqual(second,third)
            other=path.with_name('2026-02.csv');other.write_text('new');fourth=csv_version(root,['demo-room']);self.assertNotEqual(third,fourth)
            other.unlink();self.assertNotEqual(fourth,csv_version(root,['demo-room']))

    def test_month_scope_manifest_symlinks_and_cap_are_respected(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'demo-room/2026/2026-01.csv';path.parent.mkdir(parents=True);path.write_text('one')
            manifest=root/'manifest.json';manifest.write_text('metadata')
            before=csv_version(root,['demo-room'],extra=[manifest]);manifest.write_text('changed');self.assertNotEqual(before,csv_version(root,['demo-room'],extra=[manifest]))
            self.assertIsNotNone(csv_version(root,['demo-room'],start='2026-02-01T00:00:00Z'))
            self.assertNotEqual(csv_version(root,['demo-room']),csv_version(root,['demo-room'],start='2026-02-01T00:00:00Z'))
            with patch('backend.common.chart_cache.MAX_FILES',0):self.assertIsNone(csv_version(root,['demo-room']))
            with patch('backend.common.chart_cache.MAX_SOURCE_BYTES',1):self.assertIsNone(csv_version(root,['demo-room']))
            self.assertIsNone(csv_version(root,['missing'],require_folders=True))
            path.unlink();path.symlink_to(manifest);self.assertIsNone(csv_version(root,['demo-room']))
