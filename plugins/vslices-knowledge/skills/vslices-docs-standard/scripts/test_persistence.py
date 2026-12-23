"""DS-06: round-trip the existing authoring models and continue authoring."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from artifacts import operate as register
from targets import operate as target, load as load_registry
from interrogation import start_document, add_question, answer, answer_fragments, limit
from composition import (start_nexus, start_path, add_defined_path_question, add_point,
                         connect_points, node_reference, resolve_node, add_reference,
                         validate_reference, composition_inventory)
from provenance import cite_json, resolve_json
from vocabulary import inventory
from persistence import save, load, decode, encode, SCHEMA_VERSION


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.registry = self.dir / 'registry.json'
        target(self.registry, 'create', 'payment')
        register(self.registry, 'register', 'doc', 'document', 'payment', 'behavior')
        register(self.registry, 'register', 'nexus', 'nexus', 'payment')
        register(self.registry, 'register', 'path', 'path', targets=['payment'])
        self.continuity = 'Organizar conocimiento de pagos.'
        self.snapshot = {'rules': [{'id': 'r1', 'text': 'Requiere autorización.'},
                                   {'id': 'r2', 'text': 'Excepción explícita.'}]}
        self.snapshots = {'source.json': self.snapshot}
        self.sources = [cite_json('json', 'source.json', self.snapshot, '/rules/0/text')]
        self.other = [cite_json('json', 'source.json', self.snapshot, '/rules/1/text')]

    def document(self):
        return start_document(self.registry, 'doc', self.continuity)

    def nexus(self):
        return start_nexus(self.registry, 'nexus', self.continuity, 'capability')

    def path(self):
        return start_path(self.registry, 'path', self.continuity, 'domain-context')

    def roundtrip(self, instance, name=None):
        dest = self.dir / ((name or instance['artifact']['id']) + '.json')
        before = deepcopy(instance)
        saved = save(dest, instance)
        self.assertEqual(instance, before)
        self.assertEqual(saved, {**before, 'schemaVersion': SCHEMA_VERSION, 'revision': 1})
        self.assertEqual(load(dest), saved)
        self.assertEqual(dest.read_text(encoding='utf-8'), encode(saved))
        return saved, dest

    def test_all_typed_families(self):
        for item in inventory()['documents']:
            typ = item['type']
            ident = 'typed-' + typ
            register(self.registry, 'register', ident, 'document', 'payment', typ)
            self.roundtrip(start_document(self.registry, ident, self.continuity), 'doc-' + typ)
        for item in composition_inventory()['nexus']:
            ident = 'nexus-' + item['type']
            register(self.registry, 'register', ident, 'nexus', 'payment')
            self.roundtrip(start_nexus(self.registry, ident, self.continuity, item['type']))
        for item in composition_inventory()['continuity-paths']:
            ident = 'path-' + item['type']
            register(self.registry, 'register', ident, 'path', targets=['payment'])
            self.roundtrip(start_path(self.registry, ident, self.continuity, item['type']))

    def test_typeless_roundtrip(self):
        register(self.registry, 'register', 'custom', 'document', 'payment', typeless=True)
        for instance in (
            start_document(self.registry, 'custom', self.continuity, question='¿Qué caso?', reason='Perspectiva propia'),
            start_nexus(self.registry, 'nexus', self.continuity, purpose='Agrupar casos', reason='Composición propia'),
            start_path(self.registry, 'path', self.continuity, None, question='¿Qué recorrido?', reason='Recorrido propio'),
        ):
            with self.subTest(kind=instance['artifact']['kind']):
                saved, _ = self.roundtrip(instance)
                self.assertNotIn('definition', saved['responsibility'])
                self.assertNotIn('type', saved['responsibility'])

    def test_document_nested_questions_fragments_and_limitations(self):
        doc = answer_fragments(self.document(), None, [
            {'text': 'Autorización.', 'sources': self.sources},
            {'text': 'Excepción.', 'sources': self.other}], snapshots=self.snapshots)
        doc = add_question(doc, '¿Qué condición?', 'Organizar regla')
        parent = doc['questions'][-1]['id']
        doc = add_question(doc, '¿Qué excepción?', 'Organizar excepción', parent)
        child = doc['questions'][-1]['id']
        doc = limit(doc, child, 'conflicting', 'Dos posiciones explícitas', positions=[
            {'text': 'Regla', 'sources': self.sources},
            {'text': 'Excepción', 'sources': self.other}], snapshots=self.snapshots)
        saved, dest = self.roundtrip(doc)
        self.assertEqual(saved['questions'][1]['parent'], parent)
        fragments = saved['rootAnswer']['fragments']
        self.assertEqual(resolve_json(fragments[1]['sources'][0], self.snapshot),
                         self.snapshot['rules'][1]['text'])
        self.assertIn('Autorización.', dest.read_text(encoding='utf-8'))
        changed = answer_fragments(load(dest), None, [
            {**fragments[0], 'text': 'Autorización requerida.'}, fragments[1]],
            snapshots=self.snapshots)
        updated = save(dest, changed, previous=saved)
        self.assertEqual(updated['revision'], 2)
        self.assertEqual(updated['rootAnswer']['id'], saved['rootAnswer']['id'])
        self.assertEqual(updated['rootAnswer']['fragments'][1], fragments[1])
        self.assertEqual(updated['questions'], saved['questions'])
        self.assertEqual(load(dest), updated)

    def test_graph_and_cross_artifact_references(self):
        doc = answer(self.document(), None, 'Regla.', self.sources, snapshots=self.snapshots)
        fragment = doc['rootAnswer']['fragments'][0]['id']
        nexus = self.nexus()
        nexus = add_reference(nexus, node_reference(nexus), doc,
                              node_reference(doc, 'fragment', fragment),
                              'composes', 'Regla de pago', self.sources, snapshots=self.snapshots)
        path = add_defined_path_question(self.path(), 'domain-capabilities', 'Organizar capacidad')
        path = add_point(path, None, 'Pago', self.sources, snapshots=self.snapshots)
        qid = path['questions'][0]['id']
        target_id = load_registry(self.registry)[4]['payment']
        path = add_point(path, qid, 'Autorización', self.other, target_id=target_id,
                         snapshots=self.snapshots)
        a, b = [p['id'] for p in path['points']]
        path = connect_points(path, a, b, 'requiere', self.sources, snapshots=self.snapshots)
        path = limit(path, qid, 'partial', 'Excepción', self.other, snapshots=self.snapshots)
        path = add_reference(path, node_reference(path, 'point', b), nexus, node_reference(nexus),
                             'orients', 'Composición', self.sources, snapshots=self.snapshots)
        before_registry = self.registry.read_bytes()
        files = [self.roundtrip(i)[1] for i in (doc, nexus, path)]
        instances = [load(f) for f in files]
        for i in instances:
            for ref in i['references']:
                validate_reference(ref, instances)
        self.assertEqual(resolve_node(instances[0], instances[1]['references'][0]['to'])['id'], fragment)
        self.assertEqual(self.registry.read_bytes(), before_registry)

    def test_source_snapshot_not_needed_to_reopen(self):
        doc = answer(self.document(), None, 'Regla.', self.sources, snapshots=self.snapshots)
        saved, dest = self.roundtrip(doc)
        self.assertEqual(load(dest), saved)
        with self.assertRaisesRegex(ValueError, 'source-reference-mismatch'):
            resolve_json(saved['rootAnswer']['fragments'][0]['sources'][0],
                         {**self.snapshot, 'changed': True})

    def test_revision_conflict_and_noop(self):
        saved, dest = self.roundtrip(self.document())
        before = dest.read_bytes()
        self.assertEqual(save(dest, saved, previous=saved), saved)
        self.assertEqual(dest.read_bytes(), before)
        with self.assertRaisesRegex(ValueError, 'instance-already-exists'):
            save(dest, self.document())
        updated = save(dest, add_question(saved, '¿Qué regla?', 'Organizar'), previous=saved)
        with self.assertRaisesRegex(ValueError, 'stale-instance'):
            save(dest, add_question(saved, '¿Qué excepción?', 'Organizar'), previous=saved)
        same_revision = {**updated, 'continuity': 'Otra rama'}
        with self.assertRaisesRegex(ValueError, 'stale-instance'):
            save(dest, same_revision, previous=same_revision)
        self.assertEqual(load(dest), updated)

    def test_identity_and_version_rejected(self):
        saved, dest = self.roundtrip(self.document())
        for changed in ({**saved, 'rootId': 'different'},
                        {**saved, 'artifact': {**saved['artifact'], 'id': 'different'}}):
            with self.assertRaisesRegex(ValueError, 'instance-identity-mismatch'):
                save(dest, changed, previous=saved)
        for changed in ({**saved, 'schemaVersion': '2.0.0'}, {**saved, 'revision': True},
                        {**saved, 'revision': 0}):
            with self.assertRaises(ValueError):
                encode(changed)
        self.assertEqual(load(dest), saved)

    def test_invalid_storage_shapes_and_json(self):
        saved, _ = self.roundtrip(self.document())
        for changed in ({**saved, 'unexpected': 'field'}, {**saved, 'questions': ()},
                        {**saved, 'references': [{'id': 'r'}]},
                        {**saved, 'rootAnswer': {'id': 'a', 'fragments': []}},
                        {**saved, 'continuity': float('nan')}):
            with self.assertRaises(ValueError):
                encode(changed)
        with self.assertRaisesRegex(ValueError, 'duplicate-json-key'):
            decode('{"schemaVersion":"1.0.0","schemaVersion":"1.0.0"}')
        with self.assertRaises(ValueError):
            decode('{"broken":')

    def test_atomic_failure_keeps_previous_bytes(self):
        saved, dest = self.roundtrip(self.document())
        before = dest.read_bytes()
        changed = add_question(saved, '¿Qué regla?', 'Organizar')
        with patch('persistence.os.replace', side_effect=OSError('simulated')):
            with self.assertRaises(OSError):
                save(dest, changed, previous=saved)
        self.assertEqual(dest.read_bytes(), before)
        self.assertEqual(set(self.dir.iterdir()), {self.registry, Path(str(self.registry) + '.lock'),
                                                  dest, Path(str(dest) + '.lock')})
