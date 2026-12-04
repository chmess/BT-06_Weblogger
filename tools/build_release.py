#!/usr/bin/env python3
"""Package a clean committed source tree, excluding all private runtime data."""
import argparse
import ast
import gzip
import copy
import os
import tempfile
import hashlib
import io
import json
from pathlib import Path,PurePosixPath
import re
import subprocess
import tarfile

ROOT=Path(__file__).resolve().parents[1]
DIRECTORIES={'backend','docs','tests','tools','web'}
FILES={'.gitignore','AGENTS.md','CHANGELOG.md','PROJEKTBESCHREIBUNG.md','README.md','ROADMAP.md','app.py','install.sh','requirements-ble.txt','start.sh','status.sh','stop.sh','update.sh'}


def build(root,output):
    root=Path(root);output=Path(output)
    def git(*args):return subprocess.check_output(['git','-C',str(root),*args])
    if git('status','--porcelain','--untracked-files=normal').strip():raise ValueError('Nur einen sauberen, vollständig committed Stand paketieren.')
    commit=git('rev-parse','HEAD').decode().strip()
    tree=ast.parse(git('show','HEAD:backend/__init__.py').decode())
    version=next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='VERSION' for t in node.targets))
    if not isinstance(version,str) or not re.fullmatch(r'\d+\.\d+\.\d+(?:-dev)?',version):raise ValueError('Unbekanntes Versionsformat.')
    prefix='BT-06_Weblogger-'+version
    original=git('archive','--format=tar','HEAD')
    hashes={}
    with tarfile.open(fileobj=io.BytesIO(original)) as archive:
        members=archive.getmembers()
        for member in members:
            path=PurePosixPath(member.name)
            if path.is_absolute() or '..' in path.parts or not path.parts:raise ValueError('Unsicherer Archivpfad.')
            if not (member.isfile() or member.isdir()):raise ValueError('Links/Spezialdateien werden nicht paketiert.')
            if member.isdir():
                if path.parts[0] not in DIRECTORIES|{'config'}:raise ValueError('Unerwartetes Verzeichnis: '+member.name)
                continue
            allowed=(len(path.parts)==1 and member.name in FILES or path.parts[0] in DIRECTORIES
                     or path.parts[0]=='config' and len(path.parts)==2 and path.name.endswith('.example.json'))
            if not allowed or any(part in {'private','data','runtime','logs','simulation','test-results','__pycache__'} or part.startswith('.') for part in path.parts if part!='.gitignore') or path.suffix in {'.pyc','.pyo','.pdf','.pem','.key','.p12'}:
                raise ValueError('Nicht freigegebene Datei im Git-Stand: '+member.name)
            hashes[member.name]=hashlib.sha256(archive.extractfile(member).read()).hexdigest()
        manifest=json.dumps({'schema_version':1,'version':version,'commit':commit,'scope':'source only; no personal data, environment, BLE packages or private manuals','sha256':hashes},sort_keys=True,indent=2).encode()+b'\n'
        buffer=io.BytesIO()
        with tarfile.open(fileobj=buffer,mode='w',format=tarfile.PAX_FORMAT) as release:
            for member in members:
                entry=copy.copy(member);entry.name=prefix+'/'+member.name
                entry.pax_headers={k:v for k,v in member.pax_headers.items() if k not in {'path','linkpath'}}
                release.addfile(entry,archive.extractfile(member) if member.isfile() else None)
            entry=tarfile.TarInfo(prefix+'/RELEASE.json');entry.size=len(manifest);entry.mode=0o644;entry.mtime=int(git('show','-s','--format=%ct','HEAD'))
            release.addfile(entry,io.BytesIO(manifest))
    payload=gzip.compress(buffer.getvalue(),mtime=0)
    output.mkdir(parents=True,exist_ok=True)
    target=output/(prefix+'-'+commit[:7]+'.tar.gz')
    descriptor,pending=tempfile.mkstemp(prefix='.release-',dir=output)
    try:
        with os.fdopen(descriptor,'wb') as stream:stream.write(payload);stream.flush();os.fsync(stream.fileno())
        os.link(pending,target)
    finally:os.unlink(pending)
    digest=hashlib.sha256(payload).hexdigest()
    return {'path':str(target),'version':version,'commit':commit,'files':len(hashes),'sha256':digest}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(build(ROOT,args.output),ensure_ascii=False))


if __name__=='__main__':main()
