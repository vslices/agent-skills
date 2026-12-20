import tempfile
import unittest
from pathlib import Path
from targets import operate as target
from artifacts import operate as artifact


class AssociationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'registry.json'
        target(self.path, 'create', 'payment')

    def test_recovery(self):
        for ident, perspective in [('context', 'context'), ('behavior', 'behavior'), ('other-context', 'context')]:
            artifact(self.path, 'register', ident, 'document', 'payment', perspective)
        artifact(self.path, 'register', 'group', 'nexus', 'payment')
        artifact(self.path, 'register', 'route', 'path', targets=['payment'])
        result = artifact(self.path, 'for-target', 'payment')
        self.assertEqual([x['id'] for x in result['direct']], ['behavior', 'context', 'group', 'other-context'])
        self.assertEqual([x['id'] for x in result['contextual']], ['route'])

    def test_unknown(self):
        before = self.path.read_bytes()
        for kind, t, perspective, ts in [('document', 'missing', 'context', None), ('nexus', 'missing', None, None), ('path', None, None, ['missing'])]:
            with self.assertRaises(ValueError):
                artifact(self.path, 'register', 'a', kind, t, perspective, ts)
            self.assertEqual(self.path.read_bytes(), before)

    def test_duplicate(self):
        artifact(self.path, 'register', 'a', 'nexus', 'payment')
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'artifact-already-exists'):
            artifact(self.path, 'register', 'a', 'document', 'payment', 'context')
        self.assertEqual(self.path.read_bytes(), before)

    def test_preservation(self):
        artifact(self.path, 'register', 'a', 'nexus', 'payment')
        target(self.path, 'name', 'payment', 'Pago')
        target(self.path, 'create', 'other')
        self.assertEqual(artifact(self.path, 'for-target', 'payment')['direct'][0]['id'], 'a')
        self.assertEqual(artifact(self.path, 'for-target', 'other')['direct'], [])

    def test_unknown_query(self):
        with self.assertRaisesRegex(ValueError, 'target-not-found'):
            artifact(self.path, 'for-target', 'missing')

    def test_multiple_targets(self):
        target(self.path, 'create', 'other')
        artifact(self.path, 'register', 'route', 'path', targets=['payment', 'other'])
        for k in ['payment', 'other']:
            self.assertEqual(artifact(self.path, 'for-target', k)['contextual'][0]['id'], 'route')


if __name__ == '__main__':
    unittest.main()
