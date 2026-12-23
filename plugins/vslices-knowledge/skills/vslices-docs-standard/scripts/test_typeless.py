import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from artifacts import operate as register
from authoring import prepare
from composition import (start_nexus, start_path, add_point, connect_points,
                         add_defined_path_question, node_reference, resolve_node,
                         add_reference, validate_reference)
from interrogation import start_document, add_question, answer
from provenance import cite_json, resolve_json
from targets import load, operate as target


class TypelessTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.registry = Path(tmp.name) / 'registry.json'
        target(self.registry, 'create', 'payment')
        self.ids = load(self.registry)[4]
        register(self.registry, 'register', 'custom-document', 'document', 'payment', typeless=True)
        register(self.registry, 'register', 'known-document', 'document', 'payment', 'behavior')
        register(self.registry, 'register', 'custom-nexus', 'nexus', 'payment')
        register(self.registry, 'register', 'custom-path', 'path', targets=['payment'])
        self.continuity = 'Organize the source-defined classifications.'
        self.reason = 'The registered types do not express this specific classification responsibility.'
        self.question = 'Which classifications are treated as comparable in the source?'
        self.purpose = 'Compose the classification perspectives around payments.'
        self.source = {'rule': 'The source groups local and external payment classifications.'}
        self.snapshots = {'input.json': self.source}
        self.refs = [cite_json('json', 'input.json', self.source, '/rule')]

    def test_document_requires_explicit_choice_at_registration(self):
        before = self.registry.read_bytes()
        for kwargs in ({}, {'perspective': 'behavior', 'typeless': True},
                       {'perspective': '', 'typeless': True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                register(self.registry, 'register', 'missing', 'document', 'payment', **kwargs)
        self.assertEqual(self.registry.read_bytes(), before)
        self.assertIsNone(load(self.registry)[2]['custom-document']['perspective'])
        target(self.registry, 'rekey', 'payment', new_key='payment-classification', reason='Rename')
        a = register(self.registry, 'for-target', 'payment-classification')['direct']
        self.assertIsNone(next(x for x in a if x['id'] == 'custom-document')['perspective'])
        doc = start_document(self.registry, 'custom-document', self.continuity,
                             question=self.question, reason=self.reason)
        self.assertEqual(doc['artifact']['targetId'], self.ids['payment'])
        self.assertEqual(doc['responsibility']['target'], 'payment-classification')

    def test_all_families_can_compose_with_evidence(self):
        before = self.registry.read_bytes()
        doc = start_document(self.registry, 'custom-document', self.continuity,
                             question=self.question, reason=self.reason)
        nexus = start_nexus(self.registry, 'custom-nexus', self.continuity, None,
                            purpose=self.purpose, reason=self.reason)
        path = start_path(self.registry, 'custom-path', self.continuity, None,
                          question=self.question, reason=self.reason)
        for instance in (doc, nexus, path):
            responsibility = instance['responsibility']
            self.assertNotIn('type', responsibility)
            self.assertNotIn('definition', responsibility)
            self.assertEqual(responsibility['typelessReason'], self.reason)
        self.assertNotIn('rootId', nexus)
        self.assertEqual(nexus['responsibility']['purpose'], self.purpose)
        for instance in (doc, path):
            self.assertEqual(instance['responsibility']['question'], {'text': self.question})
            self.assertEqual(resolve_node(instance, node_reference(instance, 'question', instance['rootId'])),
                             {'id': instance['rootId'], 'text': self.question})
        doc = answer(doc, None, self.source['rule'], self.refs, snapshots=self.snapshots)
        nexus = add_reference(nexus, node_reference(nexus), doc,
                              node_reference(doc, 'fragment', doc['rootAnswer']['fragments'][0]['id']),
                              'composes', 'Organizes the comparison', self.refs, snapshots=self.snapshots)
        path = add_question(path, 'Which classifications?', 'Organize the supplied part.')
        path = add_point(path, None, 'Local', self.refs, snapshots=self.snapshots)
        path = add_point(path, path['questions'][0]['id'], 'External', self.refs, snapshots=self.snapshots)
        path = connect_points(path, path['points'][0]['id'], path['points'][1]['id'],
                              'grouped-with', self.refs, snapshots=self.snapshots)
        path = add_reference(path, node_reference(path, 'question', path['rootId']),
                             nexus, node_reference(nexus), 'orients', 'Select perspectives',
                             self.refs, snapshots=self.snapshots)
        for instance in (nexus, path):
            validate_reference(instance['references'][0], [doc, nexus, path])
        self.assertEqual(resolve_json(path['connections'][0]['sources'][0], self.source), self.source['rule'])
        self.assertEqual(self.registry.read_bytes(), before)
        with self.assertRaisesRegex(ValueError, 'normative-definition-required'):
            add_defined_path_question(path, 'invented', self.reason)
        with self.assertRaisesRegex(ValueError, 'path-answers-use-graph'):
            answer(path, None, self.source['rule'], self.refs, snapshots=self.snapshots)

    def test_no_implicit_fallback_or_blank_custom_responsibility(self):
        for kwargs in ({}, {'question': self.question}, {'reason': self.reason},
                       {'question': '  ', 'reason': self.reason},
                       {'question': self.question, 'reason': '  '}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                start_document(self.registry, 'custom-document', self.continuity, **kwargs)
            with self.assertRaises(ValueError):
                start_path(self.registry, 'custom-path', self.continuity, None, **kwargs)
        for kwargs in ({}, {'purpose': self.purpose}, {'reason': self.reason},
                       {'purpose': ' ', 'reason': self.reason},
                       {'purpose': self.purpose, 'reason': ' '}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                start_nexus(self.registry, 'custom-nexus', self.continuity, None, **kwargs)
        for typ in ('typeless', 'invented', ''):
            with self.subTest(typ=typ), self.assertRaises(ValueError):
                prepare('payment', typ)
            with self.assertRaises(ValueError):
                start_nexus(self.registry, 'custom-nexus', self.continuity, typ)
            with self.assertRaises(ValueError):
                start_path(self.registry, 'custom-path', self.continuity, typ)
        with self.assertRaisesRegex(ValueError, 'unexpected-typeless-options'):
            start_document(self.registry, 'known-document', self.continuity,
                           question=self.question, reason=self.reason)
        with self.assertRaisesRegex(ValueError, 'unexpected-typeless-options'):
            start_nexus(self.registry, 'custom-nexus', self.continuity, 'capability', purpose=self.purpose)
        with self.assertRaisesRegex(ValueError, 'unexpected-typeless-options'):
            start_path(self.registry, 'custom-path', self.continuity, 'domain-context', reason=self.reason)

    def test_cli_requires_explicit_typeless(self):
        cli = [sys.executable, str(Path(__file__).with_name('authoring.py')), 'payment']
        for args in ([], ['--question', self.question, '--reason', self.reason], ['behavior', '--typeless']):
            self.assertNotEqual(subprocess.run(cli + args, capture_output=True).returncode, 0)
        result = subprocess.run(cli + ['--typeless', '--question', self.question, '--reason', self.reason],
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), prepare('payment', None, question=self.question, reason=self.reason))
