"""Bounded derived JSON cache; file changes or unstable inputs never reuse a body."""
import hashlib
import os
import threading
from collections import OrderedDict
from datetime import timezone
from .storage import identifier,parse_time

MAX_FILES=4096
MAX_SOURCE_BYTES=256*1024*1024


def csv_version(root,loggers,start=None,end=None,extra=(),require_folders=False):
    begin=parse_time(start) if start else None;finish=parse_time(end) if end else None
    if begin and finish and begin>finish:raise ValueError('Beginn liegt nach dem Ende.')
    first=begin.astimezone(timezone.utc).strftime('%Y-%m') if begin else '0000-00'
    last=finish.astimezone(timezone.utc).strftime('%Y-%m') if finish else '9999-99'
    paths=list(extra)
    if root.is_symlink():return None
    for logger in sorted(loggers):
        folder=root/identifier(logger)
        if folder.is_symlink() or require_folders and not folder.is_dir():return None
        for path in folder.glob('*/*.csv'):
            if first<=path.stem<=last:
                paths.append(path)
                if len(paths)>MAX_FILES:return None
    return files_version(paths)


def files_version(paths):
    if len(paths)>MAX_FILES:return None
    digest=hashlib.sha256();sources=[];total=0
    try:
        for path in sorted(paths):
            if path.is_symlink() or path.parent.is_symlink():return None
            stat=path.stat()
            if not path.is_file():return None
            total+=stat.st_size
            if total>MAX_SOURCE_BYTES:return None
            sources.append((path,stat))
        remaining=MAX_SOURCE_BYTES
        for path,stat in sources:
            digest.update(os.fsencode(str(path))+b'\0')
            digest.update(','.join(str(value) for value in (stat.st_dev,stat.st_ino,stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns)).encode('ascii')+b'\0')
            with path.open('rb') as stream:
                content=hashlib.sha256()
                while True:
                    chunk=stream.read(min(1024*1024,remaining+1))
                    if not chunk:break
                    remaining-=len(chunk)
                    if remaining<0:return None
                    content.update(chunk)
            digest.update(content.digest())
    except OSError:return None
    return digest.digest()


class ChartCache:
    def __init__(self,max_entries=8,max_bytes=4*1024*1024):
        self.max_entries=max_entries;self.max_bytes=max_bytes;self.entries=OrderedDict();self.bytes=0
        self.lock=threading.Lock();self.compute_lock=threading.Lock();self.hits=0;self.misses=0;self.unstable=0

    def get(self,key,version,build):
        # Serializing misses avoids multiple full data copies for concurrent charts.
        with self.compute_lock:
            before=version()
            with self.lock:
                found=self.entries.get(key)
                if before is not None and found is not None and found[0]==before:
                    self.hits+=1;self.entries.move_to_end(key);return found[1]
                self.misses+=1
                if found is not None:self.bytes-=len(self.entries.pop(key)[1])
            body=build()
            if not isinstance(body,bytes):raise TypeError('Diagrammcache benötigt fertige JSON-Bytes.')
            after=version()
            with self.lock:
                if before is None or before!=after:self.unstable+=1
                elif self.max_entries>0 and len(body)<=self.max_bytes:
                    while self.entries and (len(self.entries)>=self.max_entries or self.bytes+len(body)>self.max_bytes):self.bytes-=len(self.entries.popitem(last=False)[1][1])
                    self.entries[key]=(after,body);self.bytes+=len(body)
            return body

    def status(self):
        with self.lock:return {'entries':len(self.entries),'bytes':self.bytes,'max_entries':self.max_entries,'max_bytes':self.max_bytes,
                               'hits':self.hits,'misses':self.misses,'unstable':self.unstable,'computing':self.compute_lock.locked(),'source_max_bytes':MAX_SOURCE_BYTES,'source_max_files':MAX_FILES,'scope':'host_and_simulation_charts'}
