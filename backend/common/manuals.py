"""Fixed manufacturer references and private local PDFs; no runtime network."""
import os
import stat
import tempfile
from pathlib import Path

MAX_BYTES=8*1024*1024
CATALOG={'bt06-v1-4-en':{'model':'BT06','title':'BT06 Bedienungsanleitung','version':'1.4','language':'Englisch',
    'source':"https://d.tzonedigital.com/f/d/BT%20Series/User%20Manual/BT06-User%27s%20Manual%20V1.4.pdf"}}


class Manuals:
    def __init__(self,root):self.root=Path(root)

    def path(self,identifier):
        if identifier not in CATALOG:raise KeyError('Unbekannte Anleitung.')
        if self.root.is_symlink() or self.root.parent.is_symlink():raise ValueError('Anleitungsverzeichnis darf kein Symlink sein.')
        return self.root/(identifier+'.pdf')

    @staticmethod
    def validate(data):
        if not 16<=len(data)<=MAX_BYTES or not data.startswith(b'%PDF-') or not data.rstrip().endswith(b'%%EOF'):
            raise ValueError('Keine vollständige PDF innerhalb des 8-MiB-Limits.')

    def read(self,identifier):
        path=self.path(identifier)
        with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),'rb') as stream:
            info=os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not 16<=info.st_size<=MAX_BYTES:raise ValueError('Ungültige lokale Anleitung.')
            data=stream.read(MAX_BYTES+1)
        self.validate(data);return data

    def list(self,base_path):
        result=[]
        for identifier,metadata in CATALOG.items():
            try:self.read(identifier);available=True
            except (OSError,ValueError):available=False
            result.append({'id':identifier,**metadata,'available':available,'href':base_path+'/manuals/'+identifier+'.pdf'})
        return result

    def install(self,identifier,data):
        destination=self.path(identifier);self.validate(data)
        self.root.mkdir(parents=True,exist_ok=True,mode=0o700)
        descriptor,name=tempfile.mkstemp(prefix='.manual-',dir=self.root)
        try:
            with os.fdopen(descriptor,'wb') as stream:stream.write(data);stream.flush();os.fsync(stream.fileno())
            os.replace(name,destination)
            descriptor=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(descriptor)
            finally:os.close(descriptor)
        finally:
            if os.path.exists(name):os.unlink(name)
        return destination
