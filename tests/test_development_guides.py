"""Structural regression only: does not prove semantic skill behavior."""
import json
import re
import unittest
from pathlib import Path
from skill_location import resolve_skill

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ("vslices-architecture-guide", "vslices-development-guide")


class DevelopmentGuideDistribution(unittest.TestCase):
    def test_discoverable_guides(self):
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        entries = marketplace["plugins"]
        names = [entry["name"] for entry in entries]
        self.assertEqual(len(names), len(set(names)))
        for name in GUIDES:
            with self.subTest(name=name):
                plugin = resolve_skill(name).parent.parent
                entry = next(e for e in entries if e["name"] == plugin.name)
                self.assertEqual(entry["source"], {"source": "local", "path": "./plugins/" + plugin.name})
                manifest = json.loads((plugin / "plugin.json").read_text())
                self.assertEqual(manifest["name"], plugin.name)
                skill = plugin / "skills" / name
                instruction = (skill / "SKILL.md").read_text()
                frontmatter = instruction.split("---", 2)[1]
                self.assertRegex(frontmatter, rf"(?m)^name: {name}$")
                self.assertRegex(frontmatter, r"(?m)^description: \S")
                metadata = (skill / "agents/openai.yaml").read_text()
                self.assertIn("display_name:", metadata)
                self.assertIn("short_description:", metadata)
                for source in skill.rglob("*.md"):
                    for target in re.findall(r"\]\(([^)]+)\)", source.read_text()):
                        if "://" in target or target.startswith("#"):
                            continue
                        path = target.split("#", 1)[0]
                        self.assertTrue((source.parent / path).is_file(), (source, target))

    def test_transition_and_case_inventory(self):
        self.assertFalse((ROOT / "vslices-solution-architecture/SKILL.md").exists())
        self.assertFalse((ROOT / "vslices-capability-architecture").exists())
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertTrue({"vslices-capability-architecture", "vslices-solution-architecture"}.isdisjoint(e["name"] for e in marketplace["plugins"]))
        for instruction in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            self.assertNotRegex(instruction.read_text(), r"vslices-(?:capability|solution)-architecture")
        self.assertTrue((ROOT / "docs/development-integration-di-12.md").is_file())
        doc = (ROOT / "docs/development-integration-di-01-03.md").read_text()
        for case_id in [f"CA{i}" for i in range(1, 8)] + [f"SA{i}" for i in range(1, 9)] + [f"NEW{i}" for i in range(1, 5)]:
            self.assertIn(f"| {case_id} |", doc)


if __name__ == "__main__":
    unittest.main()
