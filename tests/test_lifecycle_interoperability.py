"""Structural marketplace and Docs Standard source interoperability, not agent evaluation."""
import copy
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "vslices-lifecycle-navigator"
PLUGIN = ROOT / "plugins" / NAME
SKILL = PLUGIN / "skills" / NAME
sys.path.insert(0, str(SKILL / "scripts"))
import lifecycle as lc
from test_lifecycle import candidate, claim, notes

PROV = ROOT / "plugins/vslices-docs-standard/skills/vslices-docs-standard/scripts/provenance.py"
spec = importlib.util.spec_from_file_location("docs_provenance", PROV)
provenance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(provenance)


class LifecycleIntegration(unittest.TestCase):
    def test_distribution(self):
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        names = [entry["name"] for entry in marketplace["plugins"]]
        self.assertEqual(len(names), len(set(names)))
        entry = next(e for e in marketplace["plugins"] if e["name"] == NAME)
        self.assertEqual(entry["source"], {"source": "local", "path": "./plugins/" + NAME})
        manifest = json.loads((PLUGIN / "plugin.json").read_text())
        self.assertEqual(manifest["name"], NAME)
        self.assertEqual(manifest["version"], "0.1.0-preview.1")
        frontmatter = (SKILL / "SKILL.md").read_text().split("---", 2)[1]
        self.assertRegex(frontmatter, rf"(?m)^name: {NAME}$")
        self.assertRegex(frontmatter, r"(?m)^description: \S")
        agent = (SKILL / "agents/openai.yaml").read_text()
        self.assertIn("display_name:", agent)
        self.assertIn("short_description:", agent)
        self.assertIn("$" + NAME, agent)
        for source in SKILL.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", source.read_text()):
                if "://" in target or target.startswith("#"):
                    continue
                self.assertTrue((source.parent / target.split("#", 1)[0]).is_file(), (source, target))

    def test_published_vitae_walkthrough_outputs(self):
        directory = ROOT / "evaluations/lifecycle-navigator/vitae-2026-12-23"
        state_path = directory / "lifecycle.json"
        history = [(p, lc.load(p)) for p in (directory / "lifecycle-evolution").glob("*.json")]
        history.sort(key=lambda pair: (pair[1]["to"]["revision"],
                     pair[1]["outcome"] == "unchanged", pair[1]["recordedAt"], pair[1]["useId"]))
        self.assertEqual([event["outcome"] for _, event in history], ["initialized", "changed", "unchanged"])
        self.assertEqual(lc.from_history([p for p, _ in history]), lc.read(state_path)["state"])
        self.assertEqual(lc.read(state_path)["state"]["scope"]["id"], "vitae-evaluation")
        self.assertEqual(history[-1][1]["from"], history[-1][1]["to"])
        self.assertEqual(history[-1][1]["changes"], [])
        p, event = history[1]
        change_idx = next(i for i, c in enumerate(event["changes"])
                          if c["collection"] == "nextParticipation")
        ref = provenance.cite_json("json", p.name, event, f"/changes/{change_idx}/after")
        self.assertEqual(provenance.resolve_json(ref, event)["kind"], "proposal")
        provenance.validate_sources([ref], [(p.name, event)])

    def test_real_evolution_as_generic_documentary_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lifecycle.json"
            base = candidate()
            lc.apply(path, "absent", base, notes(None, base))
            before = lc.read(path)["state"]
            after = copy.deepcopy(before)
            after["nextParticipation"]["planning"] = claim("Candidate planning action", "proposal")
            result = lc.apply(path, lc.digest(before), after, notes(before, after))
            eventpath = Path(result["evolutionPath"])
            event = lc.load(eventpath)
            original = eventpath.read_bytes()
            ref = provenance.cite_json("json", eventpath.name, event, "/changes/0/after")
            decision = provenance.resolve_json(ref, event)
            self.assertEqual(decision["kind"], "proposal")
            self.assertEqual(decision["text"], "Candidate planning action")
            self.assertEqual(decision["attributedTo"], "fixture actor")
            self.assertEqual(decision["sources"], [event["changes"][0]["sources"][0]])
            provenance.validate_sources([ref], [(eventpath.name, event)])
            reason = provenance.cite_json("json", eventpath.name, event, "/changes/0/reason")
            self.assertEqual(provenance.resolve_json(reason, event), "Fixture evidence")
            tampered = copy.deepcopy(event)
            tampered["changes"][0]["after"]["kind"] = "decision"
            with self.assertRaisesRegex(ValueError, "mismatch"):
                provenance.resolve_json(ref, tampered)
            self.assertEqual(eventpath.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
