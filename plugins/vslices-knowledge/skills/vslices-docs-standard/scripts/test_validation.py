"""DS-07 adversarial and positive validation of explicit persisted scopes."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, add_question, answer, limit
from composition import (start_nexus, start_path, add_defined_path_question, add_point,
                         connect_points, add_reference, node_reference, composition_inventory)
from provenance import cite_json
from vocabulary import inventory
from persistence import save
from validation import validate_scope, read_json


class ValidationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.registry = self.dir / 'registry.json'
        target(self.registry, 'create', 'payment')
        target(self.registry, 'create', 'other')
        register(self.registry, 'register', 'doc', 'document', 'payment', 'behavior')
        register(self.registry, 'register', 'nexus', 'nexus', 'payment')
        register(self.registry, 'register', 'path', 'path', targets=['payment'])
        self.registry_data = read_json(self.registry)
        self.continuity = 'Reorganizar pagos'
        self.snapshot = {'rules': [{'id': 'rule1', 'text': 'Autorización'},
                                   {'id': 'rule2', 'text': 'Excepción'}]}
        self.source = [cite_json('json', 'rules', self.snapshot, '/rules/0/text')]
        self.other = [cite_json('json', 'rules', self.snapshot, '/rules/1/text')]
        self.snapshots = [('rules', self.snapshot)]
        kwargs = {'snapshots': dict(self.snapshots)}
        doc = start_document(self.registry, 'doc', self.continuity)
        doc = answer(doc, None, 'Autorización', self.source, **kwargs)
        doc = add_question(doc, '¿Cuándo?', 'Condición')
        doc = add_question(doc, '¿Excepción?', 'Excepción', doc['questions'][0]['id'])
        doc = limit(doc, doc['questions'][1]['id'], 'conflicting', 'Posiciones', positions=[
            {'text': 'Una', 'sources': self.source}, {'text': 'Otra', 'sources': self.other}], **kwargs)
        nexus = start_nexus(self.registry, 'nexus', self.continuity, 'capability')
        ref = node_reference(doc, 'fragment', doc['rootAnswer']['fragments'][0]['id'])
        nexus = add_reference(nexus, node_reference(nexus), doc, ref, 'composes', 'Componer', self.source, **kwargs)
        path = start_path(self.registry, 'path', self.continuity, 'domain-context')
        path = add_defined_path_question(path, 'domain-capabilities', 'Organizar capacidad')
        path = add_point(path, None, 'Pago', self.source, **kwargs)
        path = add_point(path, path['questions'][0]['id'], 'Autorización', self.other,
                         target_id=self.registry_data['ids']['payment'], **kwargs)
        a, b = [p['id'] for p in path['points']]
        path = connect_points(path, a, b, 'requires', self.source, **kwargs)
        path = limit(path, path['questions'][0]['id'], 'partial', 'Parcial', self.other, **kwargs)
        path = add_reference(path, node_reference(path, 'point', a), nexus, node_reference(nexus),
                             'orients', 'Orientar', self.source, **kwargs)
        self.instances = {i['artifact']['id']: save(self.dir / (i['artifact']['id'] + '.json'), i)
                          for i in (doc, nexus, path)}

    def report(self, instances=None, snapshots=None, **kwargs):
        return validate_scope(self.registry_data, self.instances if instances is None else instances,
                              snapshots=self.snapshots if snapshots is None else snapshots, **kwargs)

    def codes(self, report):
        return {item['code'] for item in report['diagnostics']}

    def bad(self, mutate, *codes):
        instances = deepcopy(self.instances)
        mutate(instances)
        result = self.report(instances)
        self.assertEqual(result['status'], 'invalid', result)
        self.assertTrue(set(codes) <= self.codes(result), result)
        return result

    def test_valid_and_deterministic_read_only(self):
        before = {p: p.read_bytes() for p in self.dir.iterdir()}
        self.assertEqual(self.report()['status'], 'valid')
        self.assertEqual(self.report(), self.report(dict(reversed(list(self.instances.items())))))
        self.assertEqual(before, {p: p.read_bytes() for p in self.dir.iterdir()})

    def test_registry_identity_and_perspective(self):
        self.bad(lambda x: x['doc']['artifact'].update(targetId=self.registry_data['ids']['other']),
                 'association-target-mismatch', 'target-denomination-mismatch')
        self.bad(lambda x: x['doc']['responsibility'].update(type='structure'),
                 'association-perspective-mismatch', 'definition-path-mismatch')
        self.bad(lambda x: x['doc']['artifact'].update(id='missing'), 'unregistered-artifact')
        self.bad(lambda x: x['path']['artifact'].update(targetIds=[]), 'association-targets-mismatch')
        self.registry_data['schemaVersion'] = 1
        self.assertIn('invalid-registry', self.codes(self.report()))

    def test_rekey_keeps_historical_denomination(self):
        target(self.registry, 'rekey', 'payment', new_key='payment-v2', reason='Nueva clave')
        self.registry_data = read_json(self.registry)
        self.assertEqual(self.report()['status'], 'valid')

    def test_every_typed_and_typeless_definition(self):
        instances = {}
        comp = composition_inventory()
        for kind, entries in [('document', inventory()['documents']), ('nexus', comp['nexus']),
                              ('path', comp['continuity-paths'])]:
            for definition in entries:
                typ = definition['type']
                ident = kind + '-' + typ
                if kind == 'document':
                    register(self.registry, 'register', ident, kind, 'payment', typ)
                    instance = start_document(self.registry, ident, self.continuity)
                elif kind == 'nexus':
                    register(self.registry, 'register', ident, kind, 'payment')
                    instance = start_nexus(self.registry, ident, self.continuity, typ)
                else:
                    register(self.registry, 'register', ident, kind, targets=['payment'])
                    instance = start_path(self.registry, ident, self.continuity, typ)
                instances[ident] = save(self.dir / (ident + '.json'), instance)
        for kind in ('document', 'nexus', 'path'):
            ident = 'custom-' + kind
            if kind == 'document':
                register(self.registry, 'register', ident, kind, 'payment', typeless=True)
                instance = start_document(self.registry, ident, self.continuity, question='¿Otra?', reason='Distinta')
            elif kind == 'nexus':
                register(self.registry, 'register', ident, kind, 'payment')
                instance = start_nexus(self.registry, ident, self.continuity, purpose='Componer', reason='Distinto')
            else:
                register(self.registry, 'register', ident, kind, targets=['payment'])
                instance = start_path(self.registry, ident, self.continuity, None, question='¿Ruta?', reason='Distinta')
            instances[ident] = save(self.dir / (ident + '.json'), instance)
        self.registry_data = read_json(self.registry)
        self.assertEqual(len(instances), 64)
        self.assertEqual(self.report(instances, complete=True)['status'], 'valid')

    def test_definition_revision_and_child(self):
        self.bad(lambda x: x['doc']['responsibility']['question'].update(text='Fake'), 'definition-root-mismatch')
        self.bad(lambda x: x['path']['questions'][0].update(definitionId='invented'), 'definition-child-mismatch')
        self.bad(lambda x: x['nexus']['responsibility'].update(type='invented'), 'unregistered-definition-type')
        instances = deepcopy(self.instances)
        instances['doc']['responsibility']['definition']['blob'] = '0' * 40
        report = self.report(instances)
        self.assertEqual(report['status'], 'unverified')
        self.assertIn('definition-revision-unavailable', self.codes(report))

    def test_question_cycles_and_parent(self):
        self.bad(lambda x: x['doc']['questions'][0].update(parent=x['doc']['questions'][1]['id']), 'question-cycle')
        self.bad(lambda x: x['doc']['questions'][0].update(parent=str(uuid4())), 'unknown-or-ambiguous-parent')
        self.bad(lambda x: x['doc']['questions'][0].update(text=x['doc']['responsibility']['question']['text']),
                 'duplicate-question')

    def test_ids_duplicate_and_invalid(self):
        self.bad(lambda x: x['doc']['questions'][0].update(id=x['doc']['rootAnswer']['id']), 'duplicate-node-id')
        self.bad(lambda x: x['doc'].update(rootId='not-a-uuid'), 'invalid-node-id')
        self.bad(lambda x: x.update(copy=deepcopy(x['doc'])), 'duplicate-artifact-id', 'ambiguous-reference-artifact')

    def test_limitations(self):
        self.bad(lambda x: x['doc'].update(rootLimitation={'status': 'unknown', 'reason': 'No', 'sources': self.source}),
                 'limitation-answer-inconsistent')
        self.bad(lambda x: x['doc']['questions'][0].update(limitation={'status': 'partial', 'reason': 'Parcial', 'sources': self.source}),
                 'limitation-answer-inconsistent')
        self.bad(lambda x: x['doc']['questions'][1]['limitation']['positions'][1].update(text=' UNA '),
                 'distinct-positions-required')
        self.bad(lambda x: x['path']['points'][1].update(questionId=x['path']['rootId']), 'partial-point-required')

    def test_graph(self):
        self.bad(lambda x: x['path']['points'][0].update(questionId=str(uuid4())), 'unknown-or-ambiguous-point-question')
        self.bad(lambda x: x['path']['points'][0].update(targetId=self.registry_data['ids']['other']),
                 'unknown-path-participant')
        self.bad(lambda x: x['path']['connections'][0].update(to=str(uuid4())), 'invalid-connection-endpoints')
        self.bad(lambda x: x['path']['connections'].append({**x['path']['connections'][0], 'id': str(uuid4())}),
                 'duplicate-connection')
        # Graph cycles are allowed (dependencies can be cyclical); question cycles are not.
        instances = deepcopy(self.instances)
        edge = instances['path']['connections'][0]
        instances['path']['connections'].append({**edge, 'id': str(uuid4()), 'from': edge['to'], 'to': edge['from']})
        self.assertEqual(self.report(instances)['status'], 'valid')

    def test_reference_integrity_and_partial_scope(self):
        self.bad(lambda x: x['nexus']['references'][0]['to'].update(kind='answer'), 'unknown-or-ambiguous-reference-node')
        self.bad(lambda x: x['nexus']['references'][0]['from'].update(artifactId='doc'), 'reference-owner-mismatch',
                 'cross-artifact-reference-required')
        self.bad(lambda x: x['nexus']['references'][0]['to'].update(artifactId='missing'), 'missing-reference-artifact')
        instances = {'nexus': self.instances['nexus']}
        partial = self.report(instances)
        self.assertEqual(partial['status'], 'unverified')
        self.assertIn('reference-artifact-outside-scope', self.codes(partial))
        self.assertIn('missing-reference-artifact', self.codes(self.report(instances, complete=True)))

    def test_provenance_shapes_and_tampering(self):
        def citation(x):
            return x['doc']['rootAnswer']['fragments'][0]['sources'][0]
        self.bad(lambda x: citation(x).update(pointer='/bad~2'), 'invalid-json-citation')
        self.bad(lambda x: citation(x).update(pointer='/rules/0/missing'), 'invalid-json-citation')
        self.bad(lambda x: citation(x)['anchors'][0].update(id='forged'), 'invalid-json-citation')
        self.bad(lambda x: citation(x).update(snapshotSha256='not-a-digest'), 'invalid-json-citation')
        for snapshots in ([], [('rules', {**self.snapshot, 'modified': True})]):
            result = self.report(snapshots=snapshots)
            self.assertEqual(result['status'], 'unverified')
            self.assertIn('source-revision-unavailable', self.codes(result))

    def test_multiple_revisions_same_locator_and_model_metadata(self):
        changed = {**self.snapshot, 'new': True}
        instances = deepcopy(self.instances)
        source = cite_json('json', 'rules', changed, '/rules/1/text')
        instances['doc']['rootAnswer']['fragments'][0]['sources'].append(source)
        self.assertEqual(self.report(instances, self.snapshots + [('rules', changed)])['status'], 'valid')
        model = {'schemaVersion': '1.0.0', 'contextId': 'context', 'revision': 2, 'topics': [{'id': 'topic'}]}
        source = cite_json('semantic-pressure', 'model', model, '/topics/0')
        instances['doc']['rootAnswer']['fragments'][0]['sources'] = [source]
        snapshots = self.snapshots + [('model', model)]
        self.assertEqual(self.report(instances, snapshots)['status'], 'valid')
        source['revision'] = 3
        self.assertIn('invalid-json-citation', self.codes(self.report(instances, snapshots)))

    def test_non_json_honest_and_malformed_shape(self):
        instances = deepcopy(self.instances)
        instances['doc']['rootAnswer']['fragments'][0]['sources'] = [{'kind': 'markdown', 'locator': 'notes.md'}]
        self.assertIn('non-json-source-unverified', self.codes(self.report(instances)))
        self.bad(lambda x: x['doc'].update(schemaVersion='2.0.0'), 'invalid-instance')

    def test_cli_status_and_duplicate_keys(self):
        source = self.dir / 'rules.json'
        source.write_text(json.dumps(self.snapshot), encoding='utf-8')
        paths = [str(self.dir / (k + '.json')) for k in self.instances]
        cmd = [sys.executable, str(Path(__file__).with_name('validation.py')), '--registry', str(self.registry)]
        result = subprocess.run(cmd + ['--source', 'rules', str(source)] + paths, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'valid')
        result = subprocess.run(cmd + paths, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        malformed = self.dir / 'bad.json'
        malformed.write_text('{"x": 1, "x": 2}', encoding='utf-8')
        result = subprocess.run(cmd + [str(malformed)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('duplicate-json-key', result.stdout)
