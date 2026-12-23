import copy
import json
from pathlib import Path
import unittest

from provenance import cite_json, resolve_json, validate_sources

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / 'tests'))
from skill_location import resolve_skill

class ProvenanceTests(unittest.TestCase):
    def test_real_upstream_context_examples(self):
        cases = [
            ('semantic-pressure', '/topics/0/questions/0/answers/0/text', ['topic-1','question-1','answer-1']),
            ('work-semantics-modeling', '/elements/0/interpretations/0/value/name', ['element-1','interpretation-1']),
            ('system-realizations-modeling', '/elements/0/interpretations/0/value/name', ['element-1','interpretation-1']),
        ]
        for kind, pointer, ids in cases:
            with self.subTest(kind=kind):
                name = 'vslices-' + kind
                path = resolve_skill(name) / 'assets' / 'context.example.json'
                snapshot = json.loads(path.read_text(encoding='utf-8'))
                source = cite_json(kind, str(path), snapshot, pointer)
                self.assertEqual([a['id'] for a in source['anchors']], ids)
                self.assertEqual(source['revision'], snapshot['revision'])
                self.assertEqual(source['contextId'], snapshot['contextId'])
                self.assertIsInstance(resolve_json(source, snapshot), str)

    def test_explicit_open_question_without_answer_id(self):
        snapshot = {'schemaVersion':'1.0.0','contextId':'c','revision':0,'topics':[{'id':'t','questions':[{'id':'q','currentAnswerId':None,'answers':[]}]}]}
        source = cite_json('semantic-pressure','c.json',snapshot,'/topics/0/questions/0/currentAnswerId')
        self.assertEqual([a['id'] for a in source['anchors']], ['t','q'])
        self.assertIsNone(resolve_json(source, snapshot))

    def test_pointer_escaping_and_array_indices(self):
        snapshot = {'a/b': {'a~b': [False, {'': 4}]}}
        source = cite_json('json','x',snapshot,'/a~1b/a~0b/1/')
        self.assertEqual(resolve_json(source,snapshot), 4)
        for pointer in ('', 'a', '/a~2b', '/a~1b/a~0b/01', '/a~1b/a~0b/2', '/a~1b/a~0b/-'):
            with self.subTest(pointer=pointer), self.assertRaises(ValueError):
                cite_json('json','x',snapshot,pointer)

    def test_snapshot_and_anchor_mismatch(self):
        snapshot = {'items':[{'id':'a','value':1}], 'other':2}
        source = cite_json('json','x',snapshot,'/items/0/value')
        reordered = {'other':2, 'items':[{'value':1,'id':'a'}]}
        self.assertEqual(resolve_json(source,reordered),1)
        changed = copy.deepcopy(snapshot)
        changed['other'] = 3
        with self.assertRaisesRegex(ValueError,'source-reference-mismatch'):
            resolve_json(source,changed)
        bad = copy.deepcopy(source)
        bad['anchors'][0]['id'] = 'b'
        with self.assertRaisesRegex(ValueError,'source-reference-mismatch'):
            resolve_json(bad,snapshot)

    def test_model_headers(self):
        snapshot = {'schemaVersion':'1.0.0','contextId':'c','revision':0,'kind':'work-semantics','elements':[]}
        with self.assertRaisesRegex(ValueError,'model-kind-mismatch'):
            cite_json('system-realizations-modeling','x',snapshot,'/elements')
        for revision in (True, -1, '0'):
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                cite_json('work-semantics-modeling','x',{**snapshot,'revision':revision},'/elements')

    def test_multiple_revisions_at_same_locator(self):
        old, new = {'value': 1}, {'value': 2}
        a = cite_json('json', 'x', old, '/value')
        b = cite_json('json', 'x', new, '/value')
        validate_sources([a, b], [('x', old), ('x', new)])
        validate_sources([a], {'x': old})
        with self.assertRaisesRegex(ValueError, 'source-reference-mismatch'):
            validate_sources([a, b], {'x': new})
