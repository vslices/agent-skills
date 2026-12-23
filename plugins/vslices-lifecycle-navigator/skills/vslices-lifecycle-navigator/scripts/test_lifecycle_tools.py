"""Deterministic mechanisms: test behavior, never semantic sufficiency."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import lifecycle as lc
import lifecycle_tools as nav
from test_lifecycle import SCOPE, SOURCE, candidate, claim, iteration, notes


def plan(*operations, initial=False):
    result = {"actor": "fixture author", "summary": "Review input", "reason": "Exercise mechanism",
              "sources": [SOURCE], "operations": list(operations)}
    if initial:
        result["scope"] = SCOPE
    return result


def op(action, collection, key=None, **data):
    return {"op": action, "collection": collection, "id": key, "summary": "Record change",
            "reason": "Fixture evidence", "sources": [SOURCE], **data}


class NavigatorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "lifecycle.json"
        self.root = Path(tmp.name)

    def init(self):
        c = candidate()
        return lc.apply(self.path, "absent", c, notes(None, c))

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, str(Path(lc.__file__)), *map(str, args)],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, code, (p.stdout, p.stderr))
        return json.loads(p.stdout)

    def apply(self, *operations):
        return nav.apply_operations(self.path, lc.read(self.path)["expected"], plan(*operations))

    def test_init_templates_and_preview_no_write(self):
        template = self.cli("template", "--scope-id", "example", "--description", "Synthetic continuity")
        self.assertEqual(template["scope"], SCOPE)
        self.assertIsNone(template["actor"])
        record = self.cli("template", "--collection", "iterations")
        self.assertEqual(record["value"]["status"], "unconfirmed")
        self.assertEqual(record["value"]["feedback"]["receipt"], "unknown")
        p = plan(op("add", "openQuestions", value=claim("Unknown", "unknown")), initial=True)
        planfile = self.root / "plan.json"
        lc.save_atomic(planfile, p)
        preview = self.cli("preview-ops", self.path, "--expected", "absent", "--plan", planfile)
        self.assertFalse(self.path.exists())
        self.assertFalse(lc.evolution_dir(self.path).exists())
        saved = self.cli("init", self.path, "--plan", planfile, "--plan-sha256", preview["planSha256"])
        self.assertEqual(preview["operations"], saved["operations"])
        self.assertEqual(preview["to"], saved["to"])
        state = lc.current(self.path)
        self.assertEqual(state["revision"], 1)
        self.assertEqual(state["scope"], SCOPE)
        self.assertFalse(state["iterations"])
        self.assertEqual(lc.replay(None, lc.load(saved["evolutionPath"])), state)
        self.assertEqual(len(list(lc.evolution_dir(self.path).glob("*.json"))), 1)

    def test_equivalence_to_full_candidate_and_preservation(self):
        self.init()
        before = lc.current(self.path)
        proposed = claim("New work", "proposal")
        p = plan(op("add", "nextParticipation", "p", value=proposed),
                 op("update", "orientations", "actor-a", fields={"subject": "Same participant (rename)"}))
        original = copy.deepcopy(before)
        c, n, after, delta, _, _ = nav.prepare_operations(before, p)
        legacy = copy.deepcopy(before)
        legacy["nextParticipation"]["p"] = proposed
        legacy["orientations"]["actor-a"]["subject"] = "Same participant (rename)"
        self.assertEqual(c, legacy)
        self.assertEqual(before, original)
        self.assertEqual((after, delta), lc.prepare(before, legacy))
        preview = nav.preview_operations(self.path, lc.digest(before), p, include_details=True)
        result = nav.apply_operations(self.path, lc.digest(before), p, preview["planSha256"])
        event = lc.load(result["evolutionPath"])
        self.assertEqual(event["changes"], preview["changes"])
        self.assertEqual(event["to"], preview["to"])
        self.assertEqual(lc.reconstruct_before(lc.current(self.path), event), before)
        self.assertEqual(n["changes"], [{k: c[k] for k in ("collection", "id", "summary", "reason", "sources")} for c in event["changes"]])

    def test_nested_append_add_replace_remove(self):
        self.init()
        before = lc.current(self.path)
        i = iteration()
        new_claim = claim("More evidence")
        result = self.apply(op("add", "iterations", "i", value=i),
                            op("update", "orientations", "actor-a", edits=[
                                {"op": "append", "pointer": "/claims", "value": new_claim},
                                {"op": "append", "pointer": "/iterationIds", "value": "i"},
                                {"op": "replace", "pointer": "/subject", "value": "Revised subject"},
                                {"op": "remove", "pointer": "/claims/0"}]))
        after = lc.current(self.path)
        self.assertEqual(after["orientations"]["actor-a"]["claims"], before["orientations"]["actor-a"]["claims"][1:] + [new_claim])
        self.assertEqual(after["orientations"]["actor-a"]["iterationIds"], ["i"])
        self.apply(op("update", "iterations", "i", edits=[{"op":"add","pointer":"/phases/Planning","value":[new_claim]}]))
        self.assertIn("Planning", lc.current(self.path)["iterations"]["i"]["phases"])
        self.assertEqual(lc.reconstruct_before(after, lc.load(result["evolutionPath"])), before)

    def test_remove_requires_explicit_reference_change_and_impacts(self):
        self.init()
        self.apply(op("add", "iterations", "i", value=iteration()),
                   op("update", "orientations", "actor-a", fields={"iterationIds":["i"]}))
        before = lc.current(self.path)
        stale = lc.digest(before)
        with self.assertRaisesRegex(ValueError, "unknown iteration"):
            self.apply(op("remove", "iterations", "i"))
        p = plan(op("remove", "iterations", "i"),
                 op("update", "orientations", "actor-a", fields={"iterationIds":[]}))
        preview = nav.preview_operations(self.path, stale, p)
        self.assertEqual(preview["impacts"]["removedReferences"], [{"orientation":"actor-a","iteration":"i"}])
        self.assertEqual(lc.current(self.path), before)
        nav.apply_operations(self.path, stale, p)
        self.assertFalse(lc.current(self.path)["iterations"])

    def test_noop_and_stale_plan_guards(self):
        self.init()
        before = lc.current(self.path)
        old = self.path.read_bytes()
        p = plan(op("update", "orientations", "actor-a", fields={"subject":before["orientations"]["actor-a"]["subject"]}))
        preview = nav.preview_operations(self.path, lc.digest(before), p)
        self.assertEqual(preview["outcome"], "unchanged")
        self.assertFalse(preview["operations"][0]["changed"])
        self.assertEqual(preview["changes"], [])
        result = nav.apply_operations(self.path, lc.digest(before), p, preview["planSha256"])
        self.assertEqual(self.path.read_bytes(), old)
        self.assertEqual(lc.load(result["evolutionPath"])["changes"], [])
        p["summary"] = "Different plan"
        with self.assertRaisesRegex(ValueError, "plan changed"):
            nav.apply_operations(self.path, lc.digest(before), p, preview["planSha256"])
        self.apply(op("add", "openQuestions", "q", value=claim("Unknown", "unknown")))
        with self.assertRaisesRegex(ValueError, "stale"):
            nav.apply_operations(self.path, lc.digest(before), p)

    def test_reject_invalid_operations_without_writes(self):
        self.init()
        original = self.path.read_bytes()
        cases = [
            [op("remove", "openQuestions", "missing")],
            [op("add", "orientations", "actor-a", value=candidate()["orientations"]["actor-a"])],
            [op("update", "orientations", "actor-a", fields={"new":1})],
            [op("update", "orientations", "actor-a", edits=[{"op":"replace","pointer":"/claims/99","value":None}])],
            [op("update", "orientations", "actor-a", edits=[{"op":"add","pointer":"/subject","value":"blind overwrite"}])],
            [op("update", "orientations", "actor-a", edits=[{"op":"append","pointer":"/subject","value":"bad"}])],
            [op("update", "orientations", "actor-a", edits=[{"op":"remove","pointer":"/claims"}])],
            [op("update", "orientations", "actor-a", fields={}), op("remove", "orientations", "actor-a")],
            [op("add", "openQuestions", "q", value=claim("Unknown","unknown"), extra="bad")],
        ]
        for operations in cases:
            with self.subTest(operations=operations), self.assertRaises(ValueError):
                self.apply(*operations)
            self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(len(list(lc.evolution_dir(self.path).glob("*.json"))), 1)

    def test_summary_queries_references_pagination(self):
        self.assertEqual(nav.summary(self.path)["status"], "absent")
        self.init()
        self.apply(op("add", "iterations", "i", value=iteration()),
                   op("update", "orientations", "actor-a", fields={"iterationIds":["i"]}),
                   op("add", "openQuestions", "q", value=claim("Unknown", "unknown")))
        summary = self.cli("summary", self.path)
        self.assertEqual(summary["iterationStatus"], {"open":1,"unconfirmed":0,"closed":0})
        self.assertEqual(summary["iterationsWithUnknownFeedback"], 1)
        self.assertEqual(summary["counts"]["openQuestions"], 1)
        result = self.cli("query", self.path, "--iteration-id", "i", "--ids-only", "--limit", 1)
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["items"], [{"collection":"iterations","id":"i"}])
        self.assertEqual(result["nextOffset"], 1)
        second = self.cli("query", self.path, "--iteration-id", "i", "--ids-only", "--offset", 1,
                          "--expected", result["expected"])
        self.assertEqual(second["items"], [{"collection":"orientations","id":"actor-a"}])
        self.assertEqual(nav.query(self.path, phase="Building")["total"], 1)
        self.assertEqual(nav.query(self.path, kind="unknown")["total"], 2)
        self.assertEqual(nav.query(self.path, status="closed")["total"], 0)
        self.assertEqual(nav.query(self.path, perspective="actor")["total"], 1)
        self.assertEqual(nav.get(self.path, "iterations", "i")["value"], iteration())
        self.assertEqual(nav.references(self.path, "iterations", "i")["items"][0]["id"], "actor-a")
        self.assertEqual(nav.references(self.path, "orientations", "actor-a")["items"][0]["id"], "i")

    def test_diagnostics_aggregate_independent_records_and_duplicates(self):
        c = candidate()
        c["revision"] = 1
        c["openQuestions"] = {"one":claim("Unknown","unknown"), "two":claim("Unknown","unknown"),
                              "bad":{"kind":"invalid"}}
        c["orientations"]["actor-a"]["iterationIds"] = ["missing"]
        c["nextParticipation"]["bad"] = {}
        c["extra"] = True
        lc.save_atomic(self.path, c)
        result = self.cli("diagnose", self.path, code=1)
        self.assertEqual(result["status"], "invalid")
        pointers = {d["pointer"] for d in result["diagnostics"]}
        self.assertTrue({"/openQuestions/bad","/nextParticipation/bad","/orientations/actor-a/iterationIds/0",
                         "/extra","/openQuestions"} <= pointers)
        self.assertIn("record.exact-duplicate", {d["code"] for d in result["diagnostics"]})
        self.path.write_text('{"a":1,"a":2}')
        self.assertEqual(self.cli("diagnose", self.path, code=1)["diagnostics"][0]["code"], "json.read")

    def test_invalid_cli_plan_reports_aggregate_without_mutation(self):
        self.init()
        before = self.path.read_bytes()
        p = plan(op("add", "openQuestions", "q", value={}),
                 op("add", "nextParticipation", "p", value={"kind":"proposal"}))
        planfile = self.root / "plan.json"
        lc.save_atomic(planfile, p)
        out = self.cli("preview-ops", self.path, "--expected", lc.read(self.path)["expected"], "--plan", planfile, code=1)
        self.assertEqual(out["status"], "invalid")
        self.assertTrue({"/openQuestions/q", "/nextParticipation/p"} <= {d["pointer"] for d in out["diagnostics"]})
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(len(list(lc.evolution_dir(self.path).glob("*.json"))), 1)

    def test_audit_unordered_replay_noop_and_restore(self):
        self.init()
        self.apply(op("add", "iterations", "i", value=iteration()))
        self.apply()
        self.apply()
        s = lc.current(self.path)
        hs = list(lc.evolution_dir(self.path).glob("*.json"))
        self.assertEqual(lc.from_history(list(reversed(hs))), s)
        checked = self.cli("audit", self.path)
        self.assertEqual(checked["status"], "structurally-consistent")
        self.assertEqual(checked["outcomes"], {"initialized":1, "changed":1, "unchanged":2})
        with self.assertRaisesRegex(ValueError, "duplicate"):
            lc.from_history(hs + hs[:1])
        self.path.unlink()
        self.assertEqual(nav.audit(self.path)["status"], "review-required")
        self.cli("restore-local", self.path)
        self.assertEqual(lc.current(self.path), s)
        self.assertEqual(len(list(lc.evolution_dir(self.path).glob("*.json"))), 4)

    def test_history_and_changes_with_snapshot_tokens(self):
        self.init()
        self.apply(op("add", "openQuestions", "q", value=claim("Unknown", "unknown")))
        self.apply()
        first = self.cli("history", self.path, "--limit", 2)
        self.assertEqual(first["total"], 3)
        self.assertEqual([i["outcome"] for i in first["items"]], ["initialized","changed"])
        second = self.cli("history", self.path, "--offset", 2, "--expected", first["expected"],
                          "--expected-history", first["historySha256"])
        self.assertEqual(second["items"][0]["outcome"], "unchanged")
        c = self.cli("changes", self.path, "--from-revision", 1, "--to-revision", 2, "--id", "q")
        self.assertEqual(c["total"], 1)
        row = c["items"][0]
        self.assertEqual(nav.resolve_pointer(lc.load(row["file"]), row["pointer"])["after"], row["after"])
        self.apply()
        with self.assertRaisesRegex(ValueError, "history changed"):
            nav.history(self.path, expected=first["expected"], expected_history=first["historySha256"])

    def test_audit_gap_malformed_and_fork(self):
        first = self.init()
        second = self.apply(op("add", "openQuestions", "q", value=claim("Unknown", "unknown")))
        self.apply(op("add", "openQuestions", "q2", value=claim("Unknown2","unknown")))
        event2 = lc.load(second["evolutionPath"])
        fork = copy.deepcopy(event2)
        fork["useId"] = "f"*32
        lc.save_atomic(lc.final_path(self.path, fork), fork)
        self.assertIn("history.fork", {d["code"] for d in nav.audit(self.path)["diagnostics"]})
        lc.final_path(self.path, fork).unlink()
        Path(second["evolutionPath"]).unlink()
        Path(lc.evolution_dir(self.path) / "bad.json").write_text("bad")
        issues = nav.audit(self.path)
        self.assertEqual(issues["status"], "invalid")
        self.assertTrue({"history.gap","history.file","history.edge"} <= {d["code"] for d in issues["diagnostics"]})
        # Ordinary reads intentionally don't audit every historical event.
        Path(lc.evolution_dir(self.path) / "bad.json").unlink()
        self.assertEqual(lc.read(self.path)["history"], "head-matched")

    def test_audit_missing_history_and_pending(self):
        self.init()
        for p in lc.evolution_dir(self.path).glob("*.json"):
            p.unlink()
        self.assertEqual(nav.audit(self.path)["status"], "unverified")
        lc.pending_path(self.path).touch()
        self.assertEqual(nav.audit(self.path)["status"], "invalid")
        self.assertFalse(nav.audit(self.path).get("reconstructed"))

    def test_sources_explicit_binding_exact_pointer_and_digest(self):
        self.init()
        evidence = self.root / "evidence.json"
        evidence.write_text('{"a/b":{"~x":[true,"input"]}}')
        locator = SOURCE["locator"]
        bindings = {locator:{"path":"evidence.json", "sha256":hashlib.sha256(evidence.read_bytes()).hexdigest(),
                             "pointer":"/a~1b/~0x/1", "expectedValue":"input"}}
        self.assertEqual(nav.sources_report(self.path)["status"], "unverified")
        result = nav.sources_report(self.path, self.root, bindings, include_history=True)
        self.assertEqual(result["status"], "structurally-consistent")
        row = result["items"][0]
        self.assertEqual(row["pointerStatus"], "matched-exact-value")
        self.assertGreater(row["occurrenceCount"], 2)
        self.assertEqual(result["semanticVerification"], "not-performed")
        bindings[locator]["expectedValue"] = "different"
        self.assertEqual(nav.sources_report(self.path, self.root, bindings)["status"], "invalid")
        bindings[locator] = {"path":"evidence.json", "pointer":"/a~1b/~0x/0","expectedValue":1}
        self.assertEqual(nav.sources_report(self.path, self.root, bindings)["status"], "invalid")
        bindings[locator] = {"path":"missing"}
        self.assertEqual(nav.sources_report(self.path, self.root, bindings)["status"], "unverified")

    def test_sources_escape_invalid_pointer_and_mismatch(self):
        self.init()
        child = self.root / "sub"
        child.mkdir()
        file = self.root / "evidence.json"
        file.write_text('{"items":[0]}')
        (child / "link").symlink_to(file)
        for source in ("../evidence.json", str(file), "link"):
            with self.subTest(source=source):
                self.assertEqual(nav.sources_report(self.path, child, {SOURCE["locator"]:{"path":source}})["status"], "invalid")
        for ref in ("/items/00","/items/1","/items/~2","items/0"):
            with self.subTest(ref=ref):
                self.assertEqual(nav.sources_report(self.path, self.root, {SOURCE["locator"]:{"path":"evidence.json","pointer":ref}})["status"], "invalid")
        self.assertEqual(nav.sources_report(self.path, self.root, {SOURCE["locator"]:{"path":"evidence.json","sha256":"0"*64}})["status"], "invalid")

    def test_boolean_evolution_revision_rejected(self):
        first = self.init()
        event = lc.load(first["evolutionPath"])
        event["to"]["revision"] = True
        with self.assertRaisesRegex(ValueError, "invalid revision"):
            lc.replay(None, event)


if __name__ == "__main__":
    unittest.main()
