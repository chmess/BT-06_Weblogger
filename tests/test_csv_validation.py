"""Both original CSV readers reject malformed records without modifying files."""
import csv
import io
import tempfile
import unittest
from pathlib import Path

from backend.common.live_store import LIVE_FIELDS, LiveStore
from backend.common.storage import FIELDS, read_months


class CsvValidationTests(unittest.TestCase):
    def check_record(self, change, valid=False):
        for fields in (FIELDS, LIVE_FIELDS):
            with self.subTest(columns=len(fields)), tempfile.TemporaryDirectory() as temporary:
                root=Path(temporary);folder=root/'benchmark';path=folder/'2026'/'2026-01.csv'
                path.parent.mkdir(parents=True)
                values=['']*len(fields);values[fields.index('Zeitstempel')]='2026-01-01T00:00:00Z'
                change(values)
                output=io.StringIO(newline='');writer=csv.writer(output,delimiter=';',lineterminator='\n')
                writer.writerow(fields);writer.writerow(values)
                original=output.getvalue().encode();path.write_bytes(original)
                rows=read_months(folder) if fields is FIELDS else LiveStore(root).rows('benchmark')
                if valid:
                    result=list(rows);self.assertEqual(len(result),1)
                    self.assertEqual(result[0],dict(zip(fields,values)))
                else:
                    with self.assertRaises(ValueError):list(rows)
                self.assertEqual(path.read_bytes(),original)

    def test_empty_measurements_are_preserved(self):
        self.check_record(lambda values:None,valid=True)

    def test_missing_column_is_rejected(self):
        self.check_record(lambda values:values.pop())

    def test_extra_column_is_rejected(self):
        self.check_record(lambda values:values.append('unexpected'))

    def test_time_without_offset_is_rejected(self):
        self.check_record(lambda values:values.__setitem__(2,'2026-01-01T00:00:00'))

    def test_quoted_text_multiline_and_blank_lines_are_preserved(self):
        for fields in (FIELDS,LIVE_FIELDS):
            with self.subTest(columns=len(fields)), tempfile.TemporaryDirectory() as temporary:
                root=Path(temporary);folder=root/'benchmark';path=folder/'2026'/'2026-01.csv'
                path.parent.mkdir(parents=True)
                expected={key:'' for key in fields}
                expected.update(Zeitstempel='2026-01-01T00:00:00Z',Quelle='Text; "Zitat"\nzweite Zeile',Temperatur='-0,00')
                output=io.StringIO(newline='');writer=csv.DictWriter(output,fields,delimiter=';',lineterminator='\r\n')
                writer.writeheader();output.write('\r\n');writer.writerow(expected);output.write('\r\n\r\n')
                writer.writerow(expected)
                original=output.getvalue().encode();path.write_bytes(original)
                rows=read_months(folder) if fields is FIELDS else LiveStore(root).rows('benchmark')
                self.assertEqual(list(rows),[expected,expected]);self.assertEqual(path.read_bytes(),original)

    def test_missing_or_wrong_header_is_rejected_without_repair(self):
        for fields in (FIELDS,LIVE_FIELDS):
            for original in (b'',b'wrong;header\n'):
                with self.subTest(columns=len(fields),original=original), tempfile.TemporaryDirectory() as temporary:
                    root=Path(temporary);folder=root/'benchmark';path=folder/'2026'/'2026-01.csv'
                    path.parent.mkdir(parents=True);path.write_bytes(original)
                    rows=read_months(folder) if fields is FIELDS else LiveStore(root).rows('benchmark')
                    with self.assertRaises(ValueError):list(rows)
                    self.assertEqual(path.read_bytes(),original)
