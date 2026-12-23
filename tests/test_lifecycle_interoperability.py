"""Structural marketplace and Docs Standard source interoperability, not agent evaluation."""
import copy
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from skill_location import resolve_skill

ROOT = Path(__file__).resolve().parents[1]
NAME = "vslices-lifecycle-navigator"
PLUGIN = resolve_skill(NAME).parent.parent
SKILL = PLUGIN / "skills" / NAME
sys.path.insert(0, str(SKILL / "scripts"))
import lifecycle as lc
import lifecycle_tools as nav
from test_lifecycle import candidate, claim, notes

PROV = resolve_skill("vslices-docs-standard") / "scripts/provenance.py"
spec = importlib.util.spec_from_file_location("docs_provenance", PROV)
provenance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(provenance)


class LifecycleIntegration(unittest.TestCase):
    def test_distribution(self):
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        names = [entry["name"] for entry in marketplace["plugins"]]
        self.assertEqual(len(names), len(set(names)))
        entry = next(e for e in marketplace["plugins"] if e["name"] == PLUGIN.name)
        self.assertEqual(entry["source"], {"source": "local", "path": "./plugins/" + PLUGIN.name})
        manifest = json.loads((PLUGIN / "plugin.json").read_text())
        self.assertEqual(manifest["name"], PLUGIN.name)
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+")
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

    def test_vitae_incremental_transition_is_exact_and_smaller(self):
        directory = ROOT / "evaluations/lifecycle-navigator/vitae-2026-12-23"
        paths = list((directory / "lifecycle-evolution").glob("*.json"))
        history = lc.ordered_events(paths)
        initialized, changed, unchanged = [event for _, event in history]
        before = lc.replay(None, initialized)
        target = lc.replay(before, changed)
        plan = {k: changed[k] for k in nav.META}
        plan["operations"] = []
        for c in changed["changes"]:
            op = {k: c[k] for k in ("collection", "id", "summary", "reason", "sources")}
            old, new = c["before"], c["after"]
            self.assertIsNotNone(old)
            self.assertIsNotNone(new)
            # Preserve the historical values exactly. Use append for a retained claim prefix.
            edits = []
            for k in sorted(new):
                if old[k] == new[k]:
                    continue
                if isinstance(old[k], list) and new[k][:len(old[k])] == old[k]:
                    edits.extend({"op": "append", "pointer": nav.pointer(k), "value": value}
                                 for value in new[k][len(old[k]):])
                else:
                    edits.append({"op": "replace", "pointer": nav.pointer(k), "value": new[k]})
            plan["operations"].append({**op, "op": "update", "edits": edits})
        c, n, after, delta, _, _ = nav.prepare_operations(before, plan)
        self.assertEqual(after, target)
        self.assertEqual(lc.evolution(before, after, delta, n, changed["useId"], changed["recordedAt"]), changed)
        legacy_bytes = len(lc.canonical(c)) + len(lc.canonical(n))
        operation_bytes = len(lc.canonical(plan))
        self.assertLess(operation_bytes, legacy_bytes)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lifecycle.json"
            lc.save_atomic(path, before)
            preview = nav.preview_operations(path, lc.digest(before), plan)
            full_preview = {"state": after, "evolution": lc.evolution(before, after, delta, n, "preview", changed["recordedAt"])}
            self.assertLess(len(lc.canonical(preview)), len(lc.canonical(full_preview)))
            saved = nav.apply_operations(path, lc.digest(before), plan, preview["planSha256"])
            self.assertEqual(saved["to"], lc.endpoint(target))
            self.assertEqual(lc.load(saved["evolutionPath"])["changes"], changed["changes"])
            self.assertEqual(lc.current(path), target)
        report = nav.audit(directory / "lifecycle.json")
        self.assertEqual(report["current"], report["reconstructed"])
        self.assertEqual(report["status"], "structurally-consistent")
        # No source mutations or network resolution; unbound real locators are unverified.
        self.assertEqual(nav.sources_report(directory / "lifecycle.json", include_history=True)["status"], "unverified")
        print("Vitae canonical UTF-8 bytes: "
              f"legacy input={legacy_bytes}; operation input={operation_bytes}; "
              f"legacy preview={len(lc.canonical(full_preview))}; compact preview={len(lc.canonical(preview))}")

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
