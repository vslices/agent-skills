import json
import tempfile
import unittest
from pathlib import Path
from cache import open_cache,sqlite3
from reader import Snapshot

@unittest.skipIf(sqlite3 is None,'sqlite unavailable')
class Observations(unittest.TestCase):
    def test_equivalence_and_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            reg=root/'registry.json'
            ident='12345678-1234-4234-8234-123456789abc'
            reg.write_text(json.dumps({'schemaVersion':2,'targets':['a'],'ids':{'a':ident},'artifacts':{'doc':{'kind':'document','target':ident,'perspective':None}}}))
            doc={'schemaVersion':'1.0.0','revision':1,'artifact':{'id':'doc','kind':'document','targetId':ident},'responsibility':{'target':'Alpha','typelessReason':'specific','question':{'text':'What?'}},'continuity':'example','rootId':'root','questions':[],'references':[]}
            path=root/'doc.json'
            path.write_text(json.dumps(doc))
            db=root/'.knowledge-reader'/'cache.sqlite3'
            def run(mode,strict=False):
                with open_cache(db,mode) as c:
                    s=Snapshot(reg,root,cache=c,strict=strict)
                    return s.envelope(s.get_artifact('doc')),dict(c.io)
            native,_=run('native')
            cold,io=run('auto')
            self.assertEqual(native,cold)
            self.assertEqual(io['reads'],2)
            warm,io=run('auto')
            self.assertEqual(native,warm)
            self.assertEqual(io['reads'],0)
            self.assertEqual(run('cached')[0],native)
            self.assertEqual(run('auto',True)[1]['reads'],2)
            doc['revision']=2
            path.write_text(json.dumps(doc))
            changed,io=run('auto')
            self.assertEqual(io['reads'],1)
            self.assertEqual(changed,run('native')[0])
            copy=root/'copy.json'
            copy.write_text(json.dumps(doc))
            self.assertEqual(run('auto')[0]['result']['status'],'ambiguous')
            copy.unlink()
            path.rename(root/'moved.json')
            self.assertEqual(run('auto')[0],run('native')[0])
            (root/'moved.json').unlink()
            self.assertEqual(run('auto')[0]['result']['status'],'not-found')
            self.assertEqual((db.parent/'.gitignore').read_text(),'*\n')

    def test_corrupt_database_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            db=root/'cache.sqlite3'
            db.write_bytes(b'not sqlite')
            with open_cache(db,'auto') as c:
                self.assertIsNone(c.db)
                self.assertEqual(c.load(b'{}',json.loads,'test'),{})
            with self.assertRaises(ValueError):
                with open_cache(db,'cached') as c:
                    c.observe(db,json.loads,'test')
            link=root/'link.sqlite3'
            link.symlink_to(db)
            with open_cache(link,'auto') as c:
                self.assertIsNone(c.db)
            self.assertEqual(db.read_bytes(),b'not sqlite')
