import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from tools.build_release import build


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.base=Path(self.temp.name);self.root=self.base/'repo';self.root.mkdir()
        self.git('init','-q')
        for name,value in {'.gitignore':'private/\ndata/\nconfig/*.json\n!config/*.example.json\n','backend/__init__.py':'VERSION="0.1.0-dev"\n','ROADMAP.md':'# synthetic roadmap\n','app.py':'# synthetic source\n','web/index.html':'synthetic','config/settings.example.json':'{}'}.items():
            path=self.root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(value)
        self.git('add','.');self.commit()

    def git(self,*args):return subprocess.check_output(['git','-C',str(self.root),*args],stderr=subprocess.STDOUT)
    def commit(self):self.git('-c','user.name=Synthetic','-c','user.email=test@example.invalid','commit','-qm','Synthetic fixture')

    def test_only_committed_public_files_and_reproducible_manifest(self):
        for folder in ['private','data']:
            path=self.root/folder/'sensitive.txt';path.parent.mkdir();path.write_text('must not ship')
        first=build(self.root,self.base/'out1');second=build(self.root,self.base/'out2')
        self.assertEqual(Path(first['path']).read_bytes(),Path(second['path']).read_bytes())
        self.assertEqual(first['sha256'],hashlib.sha256(Path(first['path']).read_bytes()).hexdigest())
        with tarfile.open(first['path']) as archive:
            prefix='BT-06_Weblogger-0.1.0-dev/'
            names=archive.getnames();self.assertFalse(any('sensitive' in name for name in names))
            manifest=json.load(archive.extractfile(prefix+'RELEASE.json'))
            for name,digest in manifest['sha256'].items():self.assertEqual(digest,hashlib.sha256(archive.extractfile(prefix+name).read()).hexdigest())
        with self.assertRaises(FileExistsError):build(self.root,self.base/'out1')

    def test_forced_tracked_private_configuration_is_refused(self):
        path=self.root/'config/receiver.json';path.write_text('{"synthetic_secret":true}')
        self.git('add','-f','config/receiver.json');self.commit()
        with self.assertRaises(ValueError):build(self.root,self.base/'output')
        self.assertFalse((self.base/'output').exists())

    def test_dirty_source_and_committed_symlink_are_refused(self):
        (self.root/'app.py').write_text('uncommitted source')
        with self.assertRaises(ValueError):build(self.root,self.base/'output')
        self.git('checkout','--','app.py');(self.root/'web/escape').symlink_to('/etc/passwd')
        self.git('add','web/escape');self.commit()
        with self.assertRaises(ValueError):build(self.root,self.base/'output')
        self.assertFalse((self.base/'output').exists())
