import tempfile
import unittest
from pathlib import Path
from cache import open_cache, sqlite3

@unittest.skipIf(sqlite3 is None,'sqlite unavailable')
class CacheTests(unittest.TestCase):
    def test_read_through(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'cache.sqlite3'
            calls=[]
            def parse(raw):
                calls.append(raw)
                return {'value':raw.decode()}
            with open_cache(path,'native') as c:
                c.load(b'a',parse,'json')
            self.assertFalse(path.exists())
            with open_cache(path,'auto') as c:
                c.load(b'a',parse,'json')
                c.load(b'a',parse,'json')
                self.assertEqual(c.stats,{'hits':1,'misses':1})
            with open_cache(path,'auto') as c:
                self.assertEqual(c.load(b'a',parse,'json'),{'value':'a'})
                c.load(b'b',parse,'json')
                self.assertEqual(c.stats,{'hits':1,'misses':1})
            self.assertEqual(calls,[b'a',b'a',b'b'])
            with open_cache(path,'cached') as c:
                self.assertEqual(c.load(b'a',parse,'json'),{'value':'a'})
                with self.assertRaisesRegex(ValueError,'cache-content-missing'):
                    c.load(b'c',parse,'json')
