"""Disposable content-addressed cache; canonical bytes remain authoritative."""
import json
import hashlib
from contextlib import contextmanager
from pathlib import Path
try:
    import sqlite3
except ImportError:
    sqlite3=None

VERSION='kr08-v1'

class Cache:
    def __init__(self, path, mode):
        self.mode=mode
        self.db=None
        self.memory={}
        self.stats={'hits':0,'misses':0}
        if mode=='native':
            return
        if sqlite3 is None:
            if mode=='cached':
                raise ValueError('sqlite-unavailable')
            return
        path=Path(path)
        if mode=='cached' and not path.is_file():
            raise ValueError('cache-unavailable')
        try:
            if mode=='cached':
                self.db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
            else:
                path.parent.mkdir(parents=True,exist_ok=True)
                self.db=sqlite3.connect(path)
                self.db.execute('CREATE TABLE IF NOT EXISTS content (version TEXT, digest TEXT, payload TEXT NOT NULL, PRIMARY KEY(version,digest))')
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

    def close(self):
        if self.db is not None:
            self.db.close()

@contextmanager
def open_cache(path,mode):
    cache=Cache(path,mode)
    try:
        yield cache
    finally:
        cache.close()
