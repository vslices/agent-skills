"""Independent distribution, multi-context continuity and exact documentary provenance."""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from skill_location import resolve_skill

ROOT = Path(__file__).resolve().parents[1]
NAME = "vslices-participation-navigator"
SKILL = resolve_skill(NAME)
sys.path.insert(0, str(SKILL / "scripts"))
import participation as p
DIR = ROOT / "evaluations/participation-navigator"
PATHS = [DIR / label / ".vslices/participation.json" for label in ("vitae", "serviu")]
spec = importlib.util.spec_from_file_location("docs_provenance", resolve_skill("vslices-docs-standard") / "scripts/provenance.py")
provenance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(provenance)


def cli(*args):
    result = subprocess.run([sys.executable, str(SKILL / "scripts/participation.py"), *map(str, args)], capture_output=True, text=True)
    if result.returncode:
        raise AssertionError(result.stdout + result.stderr)
    return json.loads(result.stdout)


class Integration(unittest.TestCase):
    def test_distribution_and_independence(self):
        plugin = SKILL.parent.parent
        manifest = json.loads((plugin / "plugin.json").read_text())
        self.assertEqual(manifest["name"], "vslices-participation")
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertEqual(next(x for x in marketplace["plugins"] if x["name"] == plugin.name)["source"]["path"], "./plugins/"+plugin.name)
        self.assertIn("name: " + NAME, (SKILL / "SKILL.md").read_text())
        self.assertIn("$" + NAME, (SKILL / "agents/openai.yaml").read_text())
        for f in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", f.read_text()):
                if "://" not in link and not link.startswith("#"):
                    self.assertTrue((f.parent / link.split("#")[0]).is_file(), (f, link))
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / NAME
            shutil.copytree(SKILL, dst)
            run = subprocess.run([sys.executable, str(dst / "scripts/participation.py"), "read", str(Path(tmp)/"absent.json")], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(run.stdout)["status"], "absent")

    def test_fixture_continuity_and_docs_provenance(self):
        for path in PATHS:
            state = p.current(path)
            self.assertEqual(p.audit(path)["events"], 3)
            self.assertEqual(p.reconstruct(path), state)
            events = p.ordered_events(p.history_paths(path))
            self.assertEqual([e["outcome"] for _, e in events], ["initialized","changed","unchanged"])
            self.assertEqual(p.reverse(state, events[1][1]), p.reconstruct(path, 1))
            self.assertEqual(events[2][1]["from"], events[2][1]["to"])
            file, event = events[1]
            citation = provenance.cite_json("json", file.relative_to(ROOT).as_posix(), event, "/changes/0/after/status")
            self.assertEqual(provenance.resolve_json(citation,event), "paused")
            self.assertEqual(citation["snapshotSha256"], p.digest(event))

    def test_distributed_retrieval_and_projection(self):
        found = cli("discover", "--root", DIR)
        self.assertEqual(len(found["sources"]), 2)
        states = [p.current(path) for path in PATHS]
        manual = sorted((s["id"], k) for s in states for k, v in s["efforts"].items() if v["status"] == "active")
        result = cli("query", *PATHS, "--collection", "efforts", "--status", "active", "--fields", "id,name")
        actual = sorted((r["source"]["stateId"],r["entityId"]) for r in result["matches"])
        self.assertEqual(actual, manual)
        self.assertEqual(result["total"], 2)
        self.assertLess(sum(len(p.canonical(r["record"])) for r in result["matches"]), sum(len(p.canonical(s)) for s in states))
        participants = cli("query", *PATHS, "--collection", "participations", "--full")
        self.assertEqual(participants["total"], 2)
        self.assertTrue(all(x["record"]["commitments"] and not x["record"]["authority"] for x in participants["matches"]))
        contributions = cli("query", *PATHS, "--collection", "contributions", "--from", "2026-12-21", "--full")
        self.assertEqual(contributions["total"], 2)
        self.assertTrue(all(len(x["record"]["attributions"]) == 2 for x in contributions["matches"]))
        self.assertEqual(contributions["indeterminateTemporalCount"], 1)
        observed = cli("get", "contributions", "vitae-benchmark-report", *PATHS)["records"][0]["record"]
        self.assertIsNone(observed["occurredAt"])
        self.assertEqual(observed["attributions"][0]["actorId"], "vitae-evaluation-author")


if __name__ == "__main__":
    unittest.main()
