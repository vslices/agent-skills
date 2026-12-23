"""Curated integration and fidelity regressions; not independent agent evaluation."""
import json
from pathlib import Path
import tempfile
import unittest
from copy import deepcopy

from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, add_question, answer, answer_fragments, limit
from provenance import cite_json, resolve_json

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / 'tests'))
from skill_location import resolve_skill

class AuthoringIntegrationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.registry = Path(tmp.name) / 'targets.json'
        target(self.registry, 'create', 'examples')
        register(self.registry, 'register', 'example-context', 'document', 'examples', 'context')
        self.continuity = 'Document the supplied example contexts as distinct examples.'

    def start(self):
        return start_document(self.registry, 'example-context', self.continuity)

    def test_identity_and_read_only_registry(self):
        before = self.registry.read_bytes()
        instance = self.start()
        self.assertEqual(before, self.registry.read_bytes())
        self.assertEqual(instance['artifact']['id'], 'example-context')
        self.assertEqual(instance['responsibility']['type'], 'context')
        self.assertEqual(instance['continuity'], self.continuity)
        self.assertNotIn('rootAnswer', instance)
        target(self.registry, 'rekey', 'examples', new_key='model-examples', reason='rename')
        self.assertEqual(self.start()['artifact'], instance['artifact'])
        self.assertEqual(self.start()['responsibility']['target'], 'model-examples')

    def test_invalid_association(self):
        register(self.registry, 'register', 'group', 'nexus', 'examples')
        register(self.registry, 'register', 'invalid', 'document', 'examples', 'invented')
        before = self.registry.read_bytes()
        for artifact_id, continuity in [('missing', self.continuity), ('group', self.continuity),
                                        ('invalid', self.continuity), ('example-context', '')]:
            with self.subTest(artifact_id=artifact_id), self.assertRaises(ValueError):
                start_document(self.registry, artifact_id, continuity)
        self.assertEqual(before, self.registry.read_bytes())

    def test_same_instance_incremental_identity(self):
        doc = self.start()
        doc = add_question(doc, 'Which source?', 'Separate sources', doc['rootId'])
        q = doc['questions'][0]['id']
        doc = add_question(doc, 'Which passage?', 'Localize source', q)
        leaf = doc['questions'][1]['id']
        source = [{'kind':'document','locator':'example.md#rule'}]
        doc = answer(doc, doc['rootId'], 'Root statement.', source)
        doc = answer(doc, leaf, 'Leaf statement.', source)
        original = deepcopy(doc)
        fragment = doc['questions'][1]['answer']['fragments'][0]
        edited = answer_fragments(doc, leaf, [{**fragment, 'text':'Reworded leaf.'}], snapshots={})
        self.assertEqual(doc, original)
        self.assertEqual(edited['rootAnswer'], doc['rootAnswer'])
        self.assertEqual(edited['questions'][0], doc['questions'][0])
        self.assertEqual(edited['questions'][1]['parent'], q)
        self.assertEqual(edited['questions'][1]['answer']['id'], doc['questions'][1]['answer']['id'])
        self.assertEqual(edited['questions'][1]['answer']['fragments'][0]['id'], fragment['id'])
        for bad in ([fragment, fragment], [doc['rootAnswer']['fragments'][0]]):
            with self.assertRaisesRegex(ValueError, 'invalid-or-duplicate-fragment-id'):
                answer_fragments(doc, leaf, bad)
        self.assertEqual(doc, original)

    def test_source_qualified_reorganization(self):
        doc = self.start()
        snapshots = {}
        # The examples intentionally share context and element IDs; the locator and
        # source kind distinguish them. None establishes a current interpretation.
        cases = [
            ('semantic-pressure', 'Registration', '/topics/0/questions/0',
             'Posiblemente según orden de llegada.',
             'Registration order remains open; arrival order is an unapproved hypothesis.'),
            ('work-semantics-modeling', 'Work actor', '/elements/0', 'Example',
             'Example is a proposed actor, not a defined current actor.'),
            ('system-realizations-modeling', 'System scope', '/elements/0', 'Example',
             'Example is a proposed scope, not an established realization.'),
        ]
        for kind, label, pointer, original, wording in cases:
            name = 'vslices-' + kind
            locator = name + '/assets/context.example.json'
            snapshot = json.loads((resolve_skill(name) / 'assets/context.example.json').read_text(encoding='utf-8'))
            snapshots[locator] = snapshot
            ref = cite_json(kind, locator, snapshot, pointer)
            value = resolve_json(ref, snapshot)
            if kind == 'semantic-pressure':
                self.assertIsNone(value['currentAnswerId'])
                self.assertEqual(value['answers'][0]['state'], 'Pending')
                self.assertEqual(value['answers'][0]['text'], original)
                self.assertEqual(value['answers'][0]['provenance'], 'Hipótesis, no aprobada')
                refs = [ref, cite_json(kind, locator, snapshot, '/topics/0/summary/text')]
            else:
                self.assertIsNone(value['currentInterpretationId'])
                self.assertEqual(value['interpretations'][0]['state'], 'Pending')
                self.assertEqual(value['interpretations'][0]['value']['name'], original)
                self.assertEqual(value['kind'], 'actor' if kind == 'work-semantics-modeling' else 'scope')
                refs = [ref]
            doc = add_question(doc, label + '?', 'Organize supplied example')
            q = doc['questions'][-1]['id']
            doc = answer(doc, q, wording, refs, snapshots=snapshots)
            if kind == 'semantic-pressure':
                doc = limit(doc, q, 'partial', 'The source explicitly leaves order open.', refs, snapshots=snapshots)
        self.assertEqual(len(doc['questions']), 3)
        self.assertEqual([q['answer']['fragments'][0]['text'] for q in doc['questions']], [c[4] for c in cases])
        self.assertEqual(doc['questions'][0]['limitation']['status'], 'partial')
        self.assertNotIn('limitation', doc['questions'][1])
        self.assertNotIn('limitation', doc['questions'][2])
        for q in doc['questions']:
            for f in q['answer']['fragments']:
                for ref in f['sources']:
                    resolve_json(ref, snapshots[ref['locator']])
        self.assertNotIn('rootLimitation', doc)  # No debt from unaddressed root.

    def test_rule_exception_and_unaccepted_alternative(self):
        doc = self.start()
        snapshot = {'rule':'Approval required for external transfers.',
                    'exception':'Internal transfers exempt.',
                    'alternative':'A separate proposal would require all transfers to be approved.',
                    'status':'Proposal not accepted.'}
        refs = {k: cite_json('json','policy.json',snapshot,'/'+k) for k in snapshot}
        snapshots = {'policy.json':snapshot}
        doc = answer_fragments(doc, None, [
            {'text':'External transfers require approval; internal transfers are exempt.',
             'sources':[refs['rule'],refs['exception']]},
            {'text':'An unaccepted proposal would require approval for every transfer.',
             'sources':[refs['alternative'],refs['status']]},
        ], snapshots=snapshots)
        self.assertEqual(len(doc['rootAnswer']['fragments']), 2)
        self.assertEqual([s['pointer'] for s in doc['rootAnswer']['fragments'][0]['sources']], ['/rule','/exception'])
        # An unaccepted alternative is not automatically a conflict.
        self.assertNotIn('rootLimitation', doc)
        self.assertEqual(resolve_json(refs['status'],snapshot),'Proposal not accepted.')
        changed = {**snapshot,'exception':'Internal transfers require approval.'}
        with self.assertRaisesRegex(ValueError,'source-reference-mismatch'):
            answer_fragments(doc,None,doc['rootAnswer']['fragments'],snapshots={'policy.json':changed})
