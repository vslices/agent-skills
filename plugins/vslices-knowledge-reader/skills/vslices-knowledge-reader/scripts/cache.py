"""Disposable content-addressed cache; canonical bytes remain authoritative."""
import json
import hashlib
from contextlib import contextmanager
from pathlib import Path
try:
    import sqlite3
except ImportError:
    sqlite3=None

VERSION='kr08-v4'

class Cache:
    def __init__(self, path, mode):
        self.mode=mode
        self.db=None
        self.memory={}
        self.stats={'hits':0,'misses':0}
        self.io={'reads':0,'bytes':0,'observations':0,'payloads':0}
        if mode=='native':
            return
        if sqlite3 is None:
            if mode=='cached':
                raise ValueError('sqlite-unavailable')
            return
        path=Path(path)
        if path.is_symlink() or path.parent.is_symlink() or (path.parent/'.gitignore').is_symlink():
            if mode=='cached':raise ValueError('cache-unsafe-path')
            return
        if mode=='cached' and not path.is_file():
            raise ValueError('cache-unavailable')
        try:
            if mode=='cached':
                self.db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
            else:
                path.parent.mkdir(parents=True,exist_ok=True)
                ignore=path.parent/'.gitignore'
                if not ignore.exists():
                    ignore.write_text('*\n')
                self.db=sqlite3.connect(path)
                self.db.execute('CREATE TABLE IF NOT EXISTS content (version TEXT, digest TEXT, payload TEXT NOT NULL, PRIMARY KEY(version,digest))')
                self.db.execute('CREATE TABLE IF NOT EXISTS observed_v3 (version TEXT, path TEXT, stamp TEXT, digest TEXT, payload TEXT, summary TEXT, PRIMARY KEY(version,path))')
                self.db.commit()
        except (OSError,sqlite3.Error):
            if self.db is not None:
                self.db.close()
            self.db=None
            if mode=='cached':
                raise ValueError('cache-unavailable')

    def load(self, raw, parser, namespace):
        if self.mode=='native':
            return parser(raw)
        digest=hashlib.sha256(raw).hexdigest()
        version=VERSION+':'+namespace
        key=(version,digest)
        if key in self.memory:
            self.stats['hits']+=1
            return self.memory[key]
        if self.db is not None:
            try:
                row=self.db.execute('SELECT payload FROM content WHERE version=? AND digest=?',key).fetchone()
                if row:
                    value=json.loads(row[0])
                    self.memory[key]=value
                    self.stats['hits']+=1
                    return value
            except (sqlite3.Error,ValueError):
                if self.mode=='cached':
                    raise ValueError('cache-unreadable')
        self.stats['misses']+=1
        if self.mode=='cached':
            raise ValueError('cache-content-missing:'+digest)
        value=parser(raw)
        self.memory[key]=value
        if self.db is not None:
            try:
                self.db.execute('INSERT OR REPLACE INTO content VALUES (?,?,?)',(*key,json.dumps(value,ensure_ascii=True,allow_nan=False)))
                self.db.commit()
            except sqlite3.Error:
                self.db.rollback()
        return value

    def observe(self,path,parser,namespace,strict=False,summary=False):
        """Read a stable file or reuse a matching observation. Metadata is heuristic."""
        path=Path(path)
        version=VERSION+':'+namespace
        def stamp():
            s=path.stat()
            return json.dumps([s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns])
        before=stamp()
        if self.db is not None and not strict:
            try:
                row=self.db.execute('SELECT digest,'+('summary' if summary else 'payload')+' FROM observed_v3 WHERE version=? AND path=? AND stamp=?',(version,str(path),before)).fetchone()
                if row and stamp()==before:
                    value=json.loads(row[1])
                    self.io['observations']+=1
                    self.io['payloads']+=not summary
                    return row[0],value
            except (sqlite3.Error,ValueError):
                if self.mode=='cached':
                    raise ValueError('cache-unreadable')
        if self.mode=='cached':
            raise ValueError('cache-observation-missing:'+str(path))
        raw=path.read_bytes()
        self.io['reads']+=1
        self.io['bytes']+=len(raw)
        if stamp()!=before:
            raise ValueError('file-changed-during-read:'+str(path))
        digest=hashlib.sha256(raw).hexdigest()
        value=parser(raw)
        compact=self.summary(value) if namespace=='candidate' else value
        if self.db is not None:
            try:
                self.db.execute('INSERT OR REPLACE INTO observed_v3 VALUES (?,?,?,?,?,?)',(version,str(path),before,digest,json.dumps(value,ensure_ascii=True,allow_nan=False),json.dumps(compact,ensure_ascii=True,allow_nan=False)))
            except sqlite3.Error:
                self.db.rollback()
        return digest,compact if summary else value

    @staticmethod
    def summary(value):
        if 'instance' not in value:return value
        obj=value['instance']
        return {'instance':{k:obj[k] for k in ('artifact','responsibility','revision','tags') if k in obj}}

    def close(self):
        if self.db is not None:
            try:
                if self.mode!='cached':self.db.commit()
            except sqlite3.Error:
                if self.mode=='cached':raise
            finally:
                self.db.close()

@contextmanager
def open_cache(path,mode):
    cache=Cache(path,mode)
    try:
        yield cache
    finally:
        cache.close()
