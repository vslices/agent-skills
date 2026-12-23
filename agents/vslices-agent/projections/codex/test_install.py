import tempfile
import unittest
from pathlib import Path
from install import install

class InstallationTests(unittest.TestCase):
    def test_create_and_repeat(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(install(root, True), "would create")
            self.assertFalse((root / "AGENTS.md").exists())
            self.assertEqual(install(root), "created")
            self.assertEqual(install(root), "unchanged")

    def test_preserve_existing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "AGENTS.md"
            target.write_text("existing")
            with self.assertRaises(ValueError):
                install(root)
            self.assertEqual(target.read_text(), "existing")

    def test_projection_matches_common(self):
        here = Path(__file__).parent
        self.assertEqual((here / "AGENTS.md").read_bytes(),
                         (here.parent.parent / "AGENT.md").read_bytes())

    def test_missing_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                install(Path(directory) / "missing")

if __name__ == "__main__":
    unittest.main()
