import json
import tempfile
import unittest
from pathlib import Path
from reader import Snapshot

class NativeTests(unittest.TestCase):
    def test_scope_and_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            ident='12345678-1234-4234-8234-123456789abc'
            other='12345678-1234-4234-8234-123456789abd'
            registry=root/'registry.json'
            registry.write_text(json.dumps({'schemaVersion':2,'targets':['a','b'],'ids':{'a':ident,'b':other},'names':{'a':{'name':'Alpha','aliases':['Shared']},'b':{'name':'Beta','aliases':['Shared']}},'history':[{'from':'old','to':'a','reason':'rename'}],'artifacts':{'doc':{'kind':'document','target':ident,'perspective':None}}}))
            doc={'schemaVersion':'1.0.0','revision':1,'artifact':{'id':'doc','kind':'document','targetId':ident},'responsibility':{'target':'Alpha','typelessReason':'specific','question':{'text':'What?'}},'continuity':'example','rootId':'root','questions':[],'references':[]}
            path=root/'doc.json'
            path.write_text(json.dumps(doc))
            before={p.name:p.read_bytes() for p in root.iterdir()}
            s=Snapshot(registry,root)
            self.assertEqual(s.find_target('shared')['status'],'ambiguous')
            self.assertEqual(s.find_target('old')['matches'][0]['id'],ident)
            self.assertEqual(s.find_target(ident)['status'],'found')
            self.assertEqual(s.get_artifact('doc')['matches'][0]['instance'],doc)
            self.assertEqual(s.get_artifact('missing')['status'],'not-found')
            self.assertEqual(before,{p.name:p.read_bytes() for p in root.iterdir()})
            (root/'copy.json').write_text(json.dumps(doc))
            t=Snapshot(registry,root)
            self.assertEqual(t.get_artifact('doc')['status'],'ambiguous')
            self.assertNotEqual(s.digest,t.digest)
            doc['revision']=2
            path.write_text(json.dumps(doc))
            self.assertNotEqual(t.digest,Snapshot(registry,root).digest)

if __name__=='__main__':
    unittest.main()
