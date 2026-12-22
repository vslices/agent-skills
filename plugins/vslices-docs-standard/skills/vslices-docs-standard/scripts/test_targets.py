import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('targets.py')


class TargetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'targets.json'

    def cmd(self, op, key):
        return [sys.executable, str(SCRIPT), '--registry', str(self.path), op, key]

    def run_op(self, op, key, *options):
        r = subprocess.run(self.cmd(op, key) + list(options), capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)

    def test_empty(self):
        self.assertEqual(self.run_op('find', 'payment'), (0, {'found': False, 'target': 'payment'}))
        self.assertFalse(self.path.exists())

    def test_persistence(self):
        self.assertEqual(self.run_op('create', 'payment')[0], 0)
        self.assertTrue(self.run_op('find', 'payment')[1]['found'])

    def test_duplicate(self):
        self.run_op('create', 'payment')
        before = self.path.read_bytes()
        self.assertEqual(self.run_op('create', 'payment'), (1, {'error': 'target-already-exists', 'target': 'payment'}))
        self.assertEqual(before, self.path.read_bytes())

    def test_order(self):
        for k in ['z', 'a', 'm']:
            self.assertEqual(self.run_op('create', k)[0], 0)
        self.assertEqual(json.loads(self.path.read_text())['targets'], ['a', 'm', 'z'])
        for k in ['a', 'm', 'z']:
            self.assertTrue(self.run_op('find', k)[1]['found'])
        self.assertFalse(self.run_op('find', 'b')[1]['found'])

    def test_concurrent(self):
        processes = [subprocess.Popen(self.cmd('create', 'payment'), stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(8)]
        for p in processes:
            p.communicate(timeout=10)
        self.assertEqual(sorted(p.returncode for p in processes), [0]+[1]*7)
        self.assertEqual(json.loads(self.path.read_text())['targets'], ['payment'])

    def test_corrupt(self):
        for raw in ['{', '{"schemaVersion":1,"targets":["z","a"]}', '{"schemaVersion":1,"targets":["a","a"]}']:
            self.path.write_text(raw)
            self.assertEqual(self.run_op('create', 'b')[0], 1)
            self.assertEqual(self.path.read_text(), raw)

    def test_scope(self):
        self.assertEqual(self.run_op('create', 'payment')[0], 0)
        self.path = self.path.with_name('other.json')
        self.assertFalse(self.run_op('find', 'payment')[1]['found'])
        self.assertEqual(self.run_op('create', 'payment')[0], 0)

    def test_search(self):
        self.run_op('create', 'payment.authorization')
        self.assertEqual(self.run_op('search', ' PAYMENT  Authorization ')[1]['matches'], ['payment.authorization'])
        self.run_op('create', 'payment-authorization')
        self.assertEqual(self.run_op('search', 'payment authorization')[1]['status'], 'ambiguous')
        self.assertEqual(self.run_op('search', 'missing')[1]['status'], 'not-found')
        self.assertEqual(self.run_op('search', '   ')[0], 1)

    def test_boolean_version(self):
        self.path.write_text('{"schemaVersion":true,"targets":[]}')
        self.assertEqual(self.run_op('create', 'payment')[0], 1)

    def test_names(self):
        self.assertEqual(self.run_op('create', 'payments.authorization', '--name', 'Autorización de pago', '--alias', 'Payment approval')[0], 0)
        for label in [' AUTORIZACIÓN  DE PAGO ', 'Payment approval', 'payments.authorization']:
            self.assertEqual(self.run_op('search', label)[1]['matches'], ['payments.authorization'])
        self.assertEqual(self.run_op('name', 'payments.authorization', '--name', 'Aprobación de pago', '--alias', 'Autorización de pago')[0], 0)
        self.assertTrue(self.run_op('find', 'payments.authorization')[1]['found'])
        self.assertEqual(self.run_op('search', 'Payment approval')[1]['status'], 'not-found')
        self.assertEqual(self.run_op('search', 'Autorización de pago')[1]['matches'], ['payments.authorization'])

    def test_name_collision(self):
        for k in ['a', 'b']:
            self.assertEqual(self.run_op('create', k, '--name', 'Pago')[0], 0)
        self.assertEqual(self.run_op('search', 'pago')[1]['matches'], ['a', 'b'])

    def test_name_rejection(self):
        self.run_op('create', 'a')
        before = self.path.read_bytes()
        for op, k, opts in [('name', 'missing', ['--name', 'Pago']), ('name', 'a', ['--name', 'Pago', '--alias', ' PAGO ']), ('create', 'a', ['--name', 'Otro'])]:
            self.assertEqual(self.run_op(op, k, *opts)[0], 1)
            self.assertEqual(self.path.read_bytes(), before)

    def test_legacy_names(self):
        self.path.write_text('{"schemaVersion":1,"targets":["a"]}')
        before = self.path.read_bytes()
        self.assertTrue(self.run_op('find', 'a')[1]['found'])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.run_op('name', 'a', '--name', 'Pago'), (1, {'error': 'migration-required', 'target': 'a'}))
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.run_op('migrate', 'registry')[0], 0)
        ident = json.loads(self.path.read_text())['ids']['a']
        self.assertEqual(self.run_op('name', 'a', '--name', 'Pago')[0], 0)
        self.assertEqual(self.run_op('search', 'Pago')[1]['matches'], ['a'])
        self.assertEqual(json.loads(self.path.read_text())['ids']['a'], ident)

    def test_invalid(self):
        self.assertEqual(self.run_op('create', 'Payment Authorization')[0], 1)
        self.assertFalse(self.path.exists())


if __name__ == '__main__':
    unittest.main()
