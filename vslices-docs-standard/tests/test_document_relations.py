import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'scripts' / 'document_relations.py'


def run(root, *args):
    return subprocess.run([sys.executable, '-S', str(SCRIPT), *args, '--workspace', str(root), '--left', 'nested/a.md', '--right', 'b.md'], capture_output=True, text=True)


class LinkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        (self.root / 'nested').mkdir()
        (self.root / 'nested/a.md').write_text('---\nartifact:\n  kind: document\n  type: context\nmetadata:\n  tags: [a, b]  # keep\n---\n# A\n\nContent\n', encoding='utf-8')
        (self.root / 'b.md').write_text('---\nartifact:\n  kind: document\n  type: consistency\n---\n# B\n', encoding='utf-8')

    def tearDown(self):
        self.temp.cleanup()

    def args(self, *extra):
        return ('link', '--forward-relation', 'depends-on', '--forward-reason', 'A depends on B knowledge', *extra)

    def test_dry_run_and_bidirectional(self):
        a = self.root / 'nested/a.md'
        original = a.read_bytes()
        result = run(self.root, *self.args('--reverse-relation', 'informs', '--reverse-reason', 'B informs A'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(a.read_bytes(), original)
        result = run(self.root, *self.args('--reverse-relation', 'informs', '--reverse-reason', 'B informs A', '--apply'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('target: ../b.md', a.read_text())
        self.assertIn('target: nested/a.md', (self.root / 'b.md').read_text())
        self.assertIn('tags: [a, b]  # keep', a.read_text())
        self.assertIn('# A\n\nContent\n', a.read_text())
        once = a.read_bytes()
        result = run(self.root, *self.args('--reverse-relation', 'informs', '--reverse-reason', 'B informs A', '--apply'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(a.read_bytes(), once)

    def test_forward_only_and_unlink(self):
        self.assertEqual(run(self.root, *self.args('--apply')).returncode, 0)
        self.assertNotIn('relates', (self.root / 'b.md').read_text())
        result = run(self.root, 'unlink', '--forward-relation', 'depends-on', '--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('relates', (self.root / 'nested/a.md').read_text())

    def test_invalid_reverse_atomic(self):
        before = (self.root / 'nested/a.md').read_bytes()
        result = run(self.root, *self.args('--reverse-relation', 'contains', '--apply'))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / 'nested/a.md').read_bytes(), before)

    def test_unverified_reverse_rejected(self):
        self.assertNotEqual(run(self.root, *self.args('--reverse-relation', 'contains')).returncode, 0)

    def test_replacement_requires_flag(self):
        self.assertEqual(run(self.root, *self.args('--apply')).returncode, 0)
        self.assertNotEqual(run(self.root, 'link', '--forward-relation', 'depends-on', '--forward-reason', 'changed', '--apply').returncode, 0)
        self.assertEqual(run(self.root, 'link', '--forward-relation', 'depends-on', '--forward-reason', 'changed', '--replace', '--apply').returncode, 0)

    def test_escape_rejected(self):
        result = subprocess.run([sys.executable, '-S', str(SCRIPT), 'discovery', '--workspace', str(self.root), '--left', '../outside.md', '--right', 'b.md'], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)

    def test_discovery(self):
        self.assertEqual(run(self.root, *self.args('--apply')).returncode, 0)
        result = run(self.root, 'discovery')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('depends-on', result.stdout)

    def test_preserves_yaml_multiline_comments_and_quotes(self):
        a = self.root / 'nested/a.md'
        a.write_text('---\nartifact:\n  kind: document\n  type: context\nmetadata:\n  tags: ["a", "b"] # inline\n  notes: |\n    Line one\n    line two\n  relates:\n    - target: ../b.md # existing\n      relation: "informs"\n      reason: "Before"\n---\n# A\n', encoding='utf-8')
        result = run(self.root, 'link', '--forward-relation', 'informs', '--forward-reason', 'After', '--replace', '--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        updated = a.read_text()
        self.assertIn('notes: |\n    Line one\n    line two', updated)
        self.assertIn('tags: ["a", "b"] # inline', updated)
        self.assertIn('target: ../b.md # existing', updated)
        self.assertIn('reason: "After"', updated)

    def test_invalid_yaml_does_not_write_either_document(self):
        a = self.root / 'nested/a.md'
        b = self.root / 'b.md'
        b.write_text('---\nartifact:\n  kind: [document\n---\n# B\n', encoding='utf-8')
        before = a.read_bytes()
        self.assertNotEqual(run(self.root, *self.args('--apply')).returncode, 0)
        self.assertEqual(before, a.read_bytes())

if __name__ == '__main__':
    unittest.main()
