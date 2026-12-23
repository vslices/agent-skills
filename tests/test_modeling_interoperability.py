"""Repository-only interoperability tests; no runtime cross-skill dependency."""
import copy
import importlib.util
import json
import unittest
from pathlib import Path
from skill_location import resolve_skill

ROOT = Path(__file__).resolve().parents[1]
KINDS = ('semantic-pressure', 'work-semantics-modeling', 'system-realizations-modeling', 'docs-standard')

def folder(kind):
    name = 'vslices-' + kind
    return resolve_skill(name)

def module(kind):
    file = folder(kind) / 'scripts' / ('provenance.py' if kind == 'docs-standard' else 'external_provenance.py')
    spec = importlib.util.spec_from_file_location(kind, file)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

class Interoperability(unittest.TestCase):
    def test_all_producers_and_consumers(self):
        modules = {k: module(k) for k in KINDS}
        fixtures = []
        for kind in KINDS[:-1]:
            snapshot = json.loads((folder(kind) / 'assets/context.example.json').read_text(encoding='utf-8'))
            pointer = '/topics/0' if kind == 'semantic-pressure' else '/elements/0'
            fixtures.append((kind, snapshot, pointer))
        fixtures.append(('json', {'id':'document','revision':1,'questions':[{'id':'q','text':'Example'}]}, '/questions/0/text'))
        for kind, snapshot, pointer in fixtures:
            revised = copy.deepcopy(snapshot)
            revised['revision'] += 1
            for producer, p in modules.items():
                ref = p.cite_json(kind, 'same.json', snapshot, pointer)
                later = p.cite_json(kind, 'same.json', revised, pointer)
                for consumer, c in modules.items():
                    with self.subTest(source=kind, producer=producer, consumer=consumer):
                        self.assertEqual(ref, c.cite_json(kind, 'same.json', snapshot, pointer))
                        self.assertEqual(p.resolve_json(ref,snapshot), c.resolve_json(ref,snapshot))
                        if hasattr(c, 'validate_reference_shape'):
                            c.validate_reference_shape(ref)
                        with self.assertRaises(ValueError):
                            c.resolve_json(ref,revised)
                        with self.assertRaises(ValueError):
                            c.resolve_json(dict(ref, anchors=[] if ref['anchors'] else [{'pointer':pointer,'id':'wrong'}]),snapshot)
                        modules['docs-standard'].validate_sources([ref,later],[('same.json',snapshot),('same.json',revised)])

if __name__ == '__main__':
    unittest.main()
