import tempfile
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from backend.common.manuals import Manuals

ID='bt06-v1-4-en'
PDF=b'%PDF-1.4\n% synthetic manual fixture\n%%EOF\n'


class ManualTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.manuals=Manuals(self.root/'private/manuals')
    def tearDown(self):self.temp.cleanup()

    def test_missing_and_installed_manual_metadata_stays_local(self):
        self.assertFalse(self.manuals.list('/klima')[0]['available'])
        path=self.manuals.install(ID,PDF);self.assertEqual(self.manuals.read(ID),PDF)
        info=self.manuals.list('/klima')[0]
        self.assertTrue(info['available']);self.assertEqual(info['href'],'/klima/manuals/'+ID+'.pdf')
        self.assertEqual(info['language'],'Englisch');self.assertNotIn(str(self.root),str(info))
        self.assertEqual(path.stat().st_mode&0o777,0o600)

    def test_invalid_partial_or_oversized_pdf_never_replaces_original(self):
        self.manuals.install(ID,PDF)
        for data in (b'not pdf',b'%PDF-1.4 incomplete',b'%PDF-'+bytes(80)+b'%%EOF'):
            with patch('backend.common.manuals.MAX_BYTES',64),self.assertRaises(ValueError):self.manuals.install(ID,data)
            self.assertEqual(self.manuals.read(ID),PDF)

    def test_file_and_directory_symlinks_are_refused(self):
        other=self.root/'outside.pdf';other.write_bytes(PDF);self.manuals.root.mkdir(parents=True)
        (self.manuals.root/(ID+'.pdf')).symlink_to(other)
        self.assertFalse(self.manuals.list('')[0]['available'])
        with self.assertRaises(OSError):self.manuals.read(ID)
        redirected=Manuals(self.root/'redirect');redirected.root.symlink_to(self.manuals.root,target_is_directory=True)
        with self.assertRaises(ValueError):redirected.read(ID)

    def test_unknown_identifier_cannot_read_arbitrary_file(self):
        for identifier in ('../outside','bt07','/etc/passwd'):
            with self.assertRaises(KeyError):self.manuals.read(identifier)

    def test_cli_separate_relative_data_root_with_spaces_and_failed_reimport(self):
        script=Path(__file__).resolve().parents[1]/'tools/install_manual.py'
        source=self.root/'source.pdf';source.write_bytes(PDF)
        command=[sys.executable,str(script),ID,'--root','BT06 Daten','--file',str(source)]
        result=subprocess.run(command,cwd=self.root,capture_output=True,text=True,timeout=10)
        self.assertEqual(result.returncode,0,result.stderr)
        installed=Manuals(self.root/'BT06 Daten/private/manuals')
        self.assertEqual(installed.read(ID),PDF)
        source.write_bytes(b'not a PDF')
        failed=subprocess.run(command,cwd=self.root,capture_output=True,text=True,timeout=10)
        self.assertNotEqual(failed.returncode,0);self.assertEqual(installed.read(ID),PDF)
        self.assertFalse((self.root/'private/manuals').exists())

    def test_atomic_install_failure_preserves_existing_pdf(self):
        self.manuals.install(ID,PDF)
        with patch('backend.common.manuals.os.replace',side_effect=OSError('synthetic disk failure')):
            with self.assertRaises(OSError):self.manuals.install(ID,PDF.replace(b'fixture',b'changed'))
        self.assertEqual(self.manuals.read(ID),PDF);self.assertFalse(list(self.manuals.root.glob('.manual-*')))


if __name__=='__main__':unittest.main()
