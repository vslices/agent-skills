import json
import tempfile
import unittest
from pathlib import Path
from targets import operate as target
from artifacts import operate as artifact


class RekeyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'registry.json'
        target(self.path, 'create', 'payment', 'Pago')
        artifact(self.path, 'register', 'doc', 'document', 'payment', 'context')
        artifact(self.path, 'register', 'nexus', 'nexus', 'payment')
        artifact(self.path, 'register', 'route', 'path', targets=['payment'])

    def rekey(self, old, new):
        return target(self.path, 'rekey', old, new_key=new, reason='clarify meaning')

    def test_continuity(self):
        self.rekey('payment', 'approval')
        self.rekey('approval', 'authorization')
        for old in ['payment', 'approval']:
            self.assertEqual(target(self.path, 'find', old)['target'], 'authorization')
            self.assertEqual(target(self.path, 'search', old)['matches'], ['authorization'])
        self.assertEqual(target(self.path, 'search', 'Pago')['matches'], ['authorization'])
        result = artifact(self.path, 'for-target', 'authorization')
        self.assertEqual([x['id'] for x in result['direct']], ['doc', 'nexus'])
        self.assertEqual(result['contextual'][0]['targets'], ['authorization'])
        artifact(self.path, 'register', 'new-doc', 'document', 'authorization', 'behavior')
        self.assertEqual(target(self.path, 'find', 'payment')['target'], 'authorization')
        self.assertEqual(len(json.loads(self.path.read_text())['history']), 2)

    def test_rejection(self):
        target(self.path, 'create', 'occupied')
        self.rekey('payment', 'approval')
        before = self.path.read_bytes()
        for old, new in [('approval', 'occupied'), ('approval', 'payment'), ('missing', 'new')]:
            with self.assertRaises(ValueError):
                self.rekey(old, new)
            self.assertEqual(self.path.read_bytes(), before)
        with self.assertRaises(ValueError):
            target(self.path, 'create', 'payment')
        self.assertEqual(self.path.read_bytes(), before)

    def test_reason(self):
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            target(self.path, 'rekey', 'payment', new_key='new', reason=' ')
        self.assertEqual(self.path.read_bytes(), before)
        self.rekey('payment', 'new')
        self.assertEqual(json.loads(self.path.read_text())['history'][0]['reason'], 'clarify meaning')

    def test_corrupt_history(self):
        data = json.loads(self.path.read_text())
        data['history'] = [{'from': 'old', 'to': 'missing', 'reason': 'test'}]
        self.path.write_text(json.dumps(data))
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            target(self.path, 'create', 'new')
        self.assertEqual(self.path.read_bytes(), before)

    def test_stable_references(self):
        before = json.loads(self.path.read_text())
        ident = before['ids']['payment']
        self.rekey('payment', 'approval')
        after = json.loads(self.path.read_text())
        self.assertEqual(after['ids']['approval'], ident)
        self.assertEqual(before['artifacts'], after['artifacts'])
        self.assertEqual(after['artifacts']['doc']['target'], ident)
        self.assertEqual(after['artifacts']['nexus']['target'], ident)
        self.assertEqual(after['artifacts']['route']['targets'], [ident])
        self.assertEqual(artifact(self.path, 'for-target', 'payment'),
                         artifact(self.path, 'for-target', 'approval'))

    def test_explicit_migration(self):
        legacy = {'schemaVersion': 1, 'targets': ['payment'],
                  'names': {'payment': {'name': 'Pago', 'aliases': []}},
                  'artifacts': {'doc': {'kind': 'document', 'target': 'payment',
                                        'perspective': 'context'}}}
        self.path.write_text(json.dumps(legacy))
        before = self.path.read_bytes()
        self.assertTrue(target(self.path, 'find', 'payment')['found'])
        self.assertEqual(self.path.read_bytes(), before)
        with self.assertRaises(ValueError):
            target(self.path, 'create', 'other')
        self.assertEqual(self.path.read_bytes(), before)
        target(self.path, 'migrate', 'registry')
        migrated = json.loads(self.path.read_text())
        self.assertEqual(migrated['schemaVersion'], 2)
        self.assertEqual(migrated['names'], legacy['names'])
        self.assertEqual(migrated['artifacts']['doc']['target'], migrated['ids']['payment'])
        before = self.path.read_bytes()
        target(self.path, 'migrate', 'registry')
        self.assertEqual(self.path.read_bytes(), before)

    def test_unique_identities(self):
        target(self.path, 'create', 'other')
        data = json.loads(self.path.read_text())
        self.assertNotEqual(data['ids']['payment'], data['ids']['other'])

    def test_dangling_identity_rejected(self):
        import uuid
        data = json.loads(self.path.read_text())
        data['artifacts']['doc']['target'] = str(uuid.uuid4())
        self.path.write_text(json.dumps(data))
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            target(self.path, 'create', 'other')
        self.assertEqual(self.path.read_bytes(), before)
