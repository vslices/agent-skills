import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import participation as p
import participation_queries as q

ACTOR = {"id": "recorder", "name": "Fixture recorder"}
EVIDENCE = [{"locator": "fixture:synthetic-evidence"}]


def origin():
    return {"kind": "discovered", "description": "Synthetic recognition", "startedAt": None,
            "recognizedAt": "2026-12-20", "recordedAt": "2026-12-23", "attributedTo": ["person"], "references": EVIDENCE}


def effort(key="effort", name="Vitae", status="active"):
    return {"id": key, "name": name, "description": "Prototipo síntesis", "purpose": {"kind": "reference", "claimId": "claim"},
            "status": status, "origin": origin(), "references": EVIDENCE}


def actor(key="person"):
    return {"id": key, "name": "Fixture person", "kind": "human", "description": "Synthetic actor", "references": []}


def claim():
    return {"id": "claim", "kind": "proposal", "description": "Explorar recuperación", "attributedTo": ["person"], "references": EVIDENCE}


def part():
    return {"id": "part", "actorId": "person", "effortId": "effort", "description": "Synthetic participation",
            "status": "active", "roles": [{"kind": "inline", "value": {"description": "Diseño"}}],
            "responsibilities": [], "commitments": [{"kind": "reference", "claimId": "claim"}],
            "authority": [], "origin": origin(), "references": EVIDENCE}


def contribution():
    return {"id": "contrib", "effortId": "effort", "description": "Synthetic experiment", "kind": "experiment",
            "attributions": [{"actorId": "person", "description": "Diseño"}, {"actorId": "other", "description": "Review"}],
            "intention": None, "result": "Unsuccessful", "occurredAt": {"from": "2026-12-20", "to": "2026-12-22", "description": None},
            "references": EVIDENCE}


def relation():
    return {"id": "rel", "sourceEffortId": "effort", "targetEffortId": "other-effort", "kind": "dependsOn",
            "description": "Synthetic dependency", "attributedTo": ["person"], "validFrom": "2026-12-20",
            "validUntil": None, "references": []}


def op(collection, rec, action="add", **kwargs):
    obj = {"op": action, "collection": collection, "entityId": rec if isinstance(rec, str) else rec["id"],
           "reason": "Synthetic decision", "references": EVIDENCE}
    if action == "add":
        obj["value"] = copy.deepcopy(rec)
    return {**obj, **kwargs}


def plan(*ops, initialize=False, sid="fixture-state"):
    result = {"actor": ACTOR, "reason": "Fixture", "summary": "Synthetic change", "references": EVIDENCE, "operations": list(ops)}
    if initialize:
        result.update(id=sid, scope={"description": "Synthetic scope"})
    return result


def fixture(sid="fixture-state"):
    return plan(op("efforts", effort()), op("actors", actor()), op("actors", actor("other")),
                op("claims", claim()), op("efforts", effort("other-effort", "Benchmark")),
                op("participations", part()), op("contributions", contribution()), op("relations", relation()),
                initialize=True, sid=sid)


def commit(path, expected, planned):
    reviewed = p.preview(path, expected, planned)
    return p.apply(path, expected, planned, reviewed["planDigest"])


class Participation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path = self.root / ".vslices/participation.json"

    def init(self):
        return commit(self.path, "absent", fixture())

    def update(self, **fields):
        return commit(self.path, p.digest(p.current(self.path)), plan(op("efforts", "effort", "update", fields=fields)))

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, p.__file__, *map(str, args)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_preview_is_read_only(self):
        a = p.preview(self.path, "absent", fixture())
        b = p.preview(self.path, "absent", fixture(), True)
        self.assertEqual(a["to"], b["to"])
        self.assertEqual(a["changeCount"], 8)
        self.assertFalse(self.path.parent.exists())

    def test_initialization_change_noop_and_reconstruction(self):
        init = self.init()
        before = p.current(self.path)
        self.assertEqual(init["outcome"], "initialized")
        changed = self.update(status="paused")
        self.assertEqual(changed["outcome"], "changed")
        state = p.current(self.path)
        self.assertEqual(state["participations"]["part"]["status"], "active")
        stamp = self.path.stat().st_mtime_ns
        unchanged = self.update(status="paused")
        self.assertEqual(unchanged["outcome"], "unchanged")
        self.assertEqual(self.path.stat().st_mtime_ns, stamp)
        self.assertEqual(unchanged["from"], unchanged["to"])
        self.assertEqual(p.reconstruct(self.path, 1), before)
        self.assertEqual(p.reconstruct(self.path), state)
        self.assertEqual(p.audit(self.path)["events"], 3)
        self.assertEqual(self.cli("history", self.path)["total"], 3)
        self.assertEqual(self.cli("changes", self.path, "--entity", "effort")["total"], 2)

    def test_reopen_no_state_machine(self):
        self.init()
        self.update(status="completed")
        self.update(status="active")
        self.assertEqual(p.current(self.path)["revision"], 3)

    def test_stale_and_plan_digest(self):
        first = self.init()
        self.update(status="paused")
        with self.assertRaisesRegex(ValueError, "stale"):
            p.apply(self.path, first["to"]["digest"], plan(), p.digest(plan()))
        with self.assertRaisesRegex(ValueError, "plan digest"):
            p.apply(self.path, p.digest(p.current(self.path)), plan(), "bad")

    def test_duplicate_key_and_unknown_fields(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text('{"id":1,"id":2}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            p.load(self.path)
        state, _, _ = p.prepare(None, fixture())
        state["efforts"]["effort"]["extra"] = 1
        with self.assertRaises(ValueError):
            p.validate(state)

    def test_invalid_refs_and_no_cascade(self):
        self.init()
        state = p.current(self.path)
        with self.assertRaisesRegex(ValueError, "unresolved"):
            p.prepare(state, plan(op("actors", "person", "remove")))
        self.assertEqual(p.current(self.path), state)
        broken = copy.deepcopy(state)
        broken["efforts"]["effort"]["purpose"]["claimId"] = "other"
        with self.assertRaisesRegex(ValueError, "wrong target"):
            p.validate(broken)

    def test_external_and_local_reference_rules(self):
        state, _, _ = p.prepare(None, fixture())
        item = state["relations"]["rel"]
        item["targetEffortId"] = "external"
        item["references"] = [{"locator": "state:another", "selector": "/efforts/external"}]
        p.validate(state)
        item["references"][0]["locator"] = "#"
        with self.assertRaisesRegex(ValueError, "unresolved local"):
            p.validate(state)

    def test_collective_attribution_and_temporal(self):
        state, _, _ = p.prepare(None, fixture())
        r = state["contributions"]["contrib"]
        r["attributions"][1]["actorId"] = "person"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            p.validate(state)
        r["attributions"][1]["actorId"] = "other"
        r["occurredAt"] = {"from": "2026-12-23", "to": "2026-12-21", "description": None}
        with self.assertRaisesRegex(ValueError, "reversed"):
            p.validate(state)
        r["occurredAt"] = None
        p.validate(state)
        r["status"] = "active"
        with self.assertRaises(ValueError):
            p.validate(state)

    def test_lock_and_missing_history(self):
        self.init()
        with p.locked(self.path):
            with self.assertRaisesRegex(ValueError, "lock"):
                p.head(self.path)
            with self.assertRaisesRegex(ValueError, "lock"):
                p.apply(self.path, p.digest(p.current(self.path)), plan(), p.digest(plan()))
        for path in p.history_paths(self.path):
            path.unlink()
        self.assertEqual(p.audit(self.path)["status"], "unverified")
        with self.assertRaisesRegex(ValueError, "history absent"):
            commit(self.path, p.digest(p.current(self.path)), plan())

    def test_recovery_before_state_replacement(self):
        self.init()
        before = p.current(self.path)
        original = p.save_atomic
        def crash(path, obj):
            if path == self.path:
                raise OSError("simulated interruption")
            return original(path, obj)
        with patch.object(p, "save_atomic", side_effect=crash):
            with self.assertRaises(OSError):
                self.update(status="paused")
        self.assertTrue(p.pending(self.path).exists())
        self.assertEqual(p.current(self.path), before)
        p.recover(self.path)
        self.assertEqual(p.current(self.path)["efforts"]["effort"]["status"], "paused")
        self.assertEqual(p.audit(self.path)["events"], 2)

    def test_recovery_after_state_replacement(self):
        self.init()
        original = p.os.replace
        def crash(a, b):
            if Path(a) == p.pending(self.path):
                raise OSError("simulated finalization failure")
            return original(a, b)
        with patch.object(p.os, "replace", side_effect=crash):
            with self.assertRaises(OSError):
                self.update(status="paused")
        self.assertEqual(p.current(self.path)["revision"], 2)
        p.recover(self.path)
        self.assertEqual(p.audit(self.path)["events"], 2)

    def test_restore_no_overwrite(self):
        self.init()
        before = p.current(self.path)
        self.path.unlink()
        p.restore(self.path)
        self.assertEqual(p.current(self.path), before)
        with self.assertRaisesRegex(ValueError, "absent"):
            p.restore(self.path)

    def test_history_tamper(self):
        init = self.init()
        self.update(status="paused")
        file = Path(init["evolutionPath"])
        event = p.load(file)
        event["changes"][0]["after"]["description"] = "tampered"
        p.save_atomic(file, event)
        with self.assertRaisesRegex(ValueError, "digest"):
            p.audit(self.path)
        with self.assertRaisesRegex(ValueError, "digest"):
            p.reconstruct(self.path, 1)

    def test_distributed_discovery_and_divergence(self):
        self.init()
        other = self.root / "other/.vslices/participation.json"
        commit(other, "absent", fixture())
        commit(other, p.digest(p.current(other)), plan(op("efforts", "effort", "update", fields={"name": "Different"})))
        d = self.cli("discover", "--root", self.root)
        self.assertEqual(len(d["sources"]), 2)
        self.assertTrue(d["divergences"]["states"][0]["divergent"])
        self.assertTrue(next(x for x in d["divergences"]["entities"] if x["entityId"] == "effort")["divergent"])
        out = self.cli("get", "efforts", "effort", self.path, other)
        self.assertEqual(len(out["records"]), 2)
        self.assertNotEqual(out["records"][0]["source"]["path"], out["records"][1]["source"]["path"])

    def test_query_projection_and_time(self):
        self.init()
        out = self.cli("query", self.path, "--collection", "efforts", "--q", "síntesis recuperación", "--status", "active")
        self.assertEqual(out["total"], 2)
        paginated = self.cli("query", self.path, "--collection", "efforts", "--limit", 1, "--offset", 1, "--fields", "id")
        self.assertEqual(len(paginated["matches"]), 1)
        self.assertEqual(len(paginated["matches"][0]["record"]), 1)
        self.assertEqual(self.cli("query", self.path, "--actor", "other")["total"], 2)
        self.assertEqual(self.cli("query", self.path, "--collection", "contributions", "--from", "2026-12-21")["total"], 1)
        self.assertEqual(self.cli("query", self.path, "--collection", "contributions", "--from", "2026-12-23")["total"], 0)
        self.assertEqual(self.cli("query", self.path, "--collection", "efforts", "--from", "2026-12-21", "--include-unknown")["total"], 2)

    def test_navigation_cycle(self):
        self.init()
        out = self.cli("navigate", "effort", self.path, "--depth", 10)
        self.assertEqual(len(out["relations"]), 1)
        self.assertEqual(len(out["efforts"]), 2)

    def test_reference_resolution_and_limits(self):
        self.init()
        self.update(references=[{"locator": "#", "selector": "/claims/claim"}])
        refs = self.cli("references", "efforts", "effort", self.path)["records"][0]["references"]
        self.assertIn("resolved", [r["status"] for r in refs])
        self.assertEqual(self.cli("discover", "--path", self.root/"missing.json")["status"], "not-found")
        self.assertEqual(self.cli("query", self.path, self.root/"missing.json", "--q", "missing")["status"], "indeterminate")


if __name__ == "__main__":
    unittest.main()
