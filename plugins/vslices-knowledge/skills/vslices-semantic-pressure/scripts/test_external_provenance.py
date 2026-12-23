import json
import tempfile
import unittest
from pathlib import Path
from external_provenance import cite_json, resolve_json
from context import run_mutation

class ExternalProvenanceTests(unittest.TestCase):
    def test_roundtrip_and_reject_invalid(self):
        data = json.loads((Path(__file__).resolve().parent.parent / 'assets/context.example.json').read_text(encoding='utf-8'))
        old, new = {'value': 1}, {'value': 2}
        refs = [cite_json('json', 'source.json', v, '/value') for v in (old,new)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'context.json'
            path.write_text(json.dumps(data), encoding='utf-8')
            def add(i, ref):
                return dict(op='add', parent=data['id'], value=dict(type='source', id='external-'+str(i), uri='source.json', role='evidence', reference=ref), metadata=dict(actor='test', reason='test evidence'))
            run_mutation(path, [add(i, ref) for i,ref in enumerate(refs)], data['revision'], False)
            result = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual([s['reference'] for s in result['sources'][-2:]], refs)
            self.assertEqual(resolve_json(refs[0],old),1)
            with self.assertRaises(ValueError):
                resolve_json(refs[0],new)
            before = path.read_bytes()
            with self.assertRaises(ValueError):
                run_mutation(path,[add(2,dict(refs[0],snapshotSha256='bad'))],result['revision'],False)
            self.assertEqual(path.read_bytes(),before)
