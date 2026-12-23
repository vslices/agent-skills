"""Structural regression; all scenario data is synthetic."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lifecycle as lc

SCOPE = {"id": "example", "description": "Synthetic continuity"}
SOURCE = {"locator": "fixture:conversation/1", "detail": "Synthetic input for structural test"}
def claim(text, kind="observed"):
    return {"kind": kind, "text": text, "attributedTo": "fixture actor",
            "sources": [] if kind == "unknown" else [SOURCE]}


def candidate():
    state = lc.empty(SCOPE, 0)
    state["orientations"]["actor-a"] = {
        "perspective": "actor", "subject": "Example participant", "iterationIds": [],
        "claims": [claim("Concepts and purpose defined"), claim("MVP not planned")] }
    return state


def notes(before, after):
    return {"actor": "fixture author", "summary": "Review synthetic evidence", "reason": "Exercise continuity",
            "sources": [SOURCE], "changes": [
                {"collection": x["collection"], "id": x["id"], "summary": "Record change",
                 "reason": "Fixture evidence", "sources": [SOURCE]}
                for x in lc.differences(before, after)]}


def iteration():
    return {"subject": "Synthetic iteration", "status": "open", "statusBasis": claim("Work observed"),
            "phases": {"Building": [claim("A prototype")], "Understanding": [claim("Problem evidence")]},
            "retrospectives": [], "feedback": {"receipt": "unknown", "basis": claim("Not established", "unknown"), "items": {}}}


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / ".vslices" / "lifecycle.json"

    def init(self):
        c = candidate()
        return lc.apply(self.path, "absent", c, notes(None, c))

    def test_init_read_update_noop_replay(self):
        self.assertEqual(lc.read(self.path)["expected"], "absent")
        first = self.init()
        state = lc.read(self.path)["state"]
        self.assertEqual(state["revision"], 1)
        self.assertEqual(first["from"], None)
        event1 = lc.load(first["evolutionPath"])
        self.assertEqual(lc.replay(None, event1), state)
        second = copy.deepcopy(state)
        second["nextParticipation"]["planning"] = claim("Consider an MVP scope", "proposal")
        result = lc.apply(self.path, lc.digest(state), second, notes(state, second))
        updated = lc.read(self.path)["state"]
        self.assertEqual(updated["revision"], 2)
        event2 = lc.load(result["evolutionPath"])
        self.assertEqual(lc.replay(state, event2), updated)
        self.assertEqual(lc.reconstruct_before(updated, event2), state)
        old_bytes = self.path.read_bytes()
        no_change = lc.apply(self.path, lc.digest(updated), updated, notes(updated, updated))
        self.assertEqual(no_change["from"], no_change["to"])
        self.assertEqual(no_change["outcome"], "unchanged")
        self.assertEqual(self.path.read_bytes(), old_bytes)
        event3 = lc.load(no_change["evolutionPath"])
        self.assertEqual(event3["changes"], [])
        self.assertEqual(lc.replay(lc.replay(lc.replay(None, event1), event2), event3), updated)
        self.assertEqual(len(list(lc.evolution_dir(self.path).glob("*.json"))), 3)

    def test_stale_and_scope_guard(self):
        self.init()
        state = lc.current(self.path)
        with self.assertRaisesRegex(ValueError, "stale"):
            lc.apply(self.path, "absent", state, notes(state, state))
        changed = copy.deepcopy(state)
        changed["scope"]["id"] = "other"
        with self.assertRaisesRegex(ValueError, "scope"):
            lc.apply(self.path, lc.digest(state), changed, notes(state, changed))
        self.assertEqual(lc.current(self.path), state)

    def test_missing_state_with_history(self):
        result = self.init()
        state = lc.current(self.path)
        self.path.unlink()
        with self.assertRaisesRegex(ValueError, "history"):
            lc.read(self.path)
        self.assertEqual(lc.replay(None, lc.load(result["evolutionPath"])), state)
        lc.restore(self.path, [result["evolutionPath"]])
        self.assertEqual(lc.read(self.path)["state"], state)
        with self.assertRaisesRegex(ValueError, "absent"):
            lc.restore(self.path, [result["evolutionPath"]])

    def test_restore_rejects_missing_history_or_duplicate_uses(self):
        first = self.init()
        c = lc.current(self.path)
        second = lc.apply(self.path, lc.digest(c), c, notes(c, c))
        self.path.unlink()
        with self.assertRaisesRegex(ValueError, "omits"):
            lc.restore(self.path, [first["evolutionPath"]])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            lc.restore(self.path, [first["evolutionPath"], second["evolutionPath"], second["evolutionPath"]])
        self.assertFalse(self.path.exists())
        lc.restore(self.path, [first["evolutionPath"], second["evolutionPath"]])
        self.assertEqual(lc.read(self.path)["state"], c)

    def test_inconsistent_state_and_tampered_history(self):
        result = self.init()
        state = lc.current(self.path)
        altered = copy.deepcopy(state)
        altered["orientations"]["actor-a"]["subject"] = "Different subject"
        lc.save_atomic(self.path, altered)
        with self.assertRaisesRegex(ValueError, "destination disagree"):
            lc.read(self.path)
        event = lc.load(result["evolutionPath"])
        event["changes"][0]["after"]["subject"] = "Different subject"
        with self.assertRaisesRegex(ValueError, "congruent"):
            lc.replay(None, event)

    def test_latest_evolution_shape_detected_on_read(self):
        result = self.init()
        path = Path(result["evolutionPath"])
        event = lc.load(path)
        event["summary"] = ""
        lc.save_atomic(path, event)
        with self.assertRaisesRegex(ValueError, "nonempty"):
            lc.read(self.path)

    def test_corrupt_json_and_lock(self):
        self.path.parent.mkdir()
        self.path.write_text('{"a":1,"a":2}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            lc.read(self.path)
        lc.lock_path(self.path).touch()
        with self.assertRaisesRegex(ValueError, "lock"):
            lc.read(self.path)

    def test_annotations_required_and_no_fabricated_changes(self):
        c = candidate()
        n = notes(None, c)
        n["changes"] = []
        with self.assertRaisesRegex(ValueError, "annotation"):
            lc.apply(self.path, "absent", c, n)
        self.assertFalse(self.path.exists())
        self.init()
        state = lc.current(self.path)
        n = notes(None, state)
        with self.assertRaisesRegex(ValueError, "annotation"):
            lc.apply(self.path, lc.digest(state), state, n)

    def test_middle_orientation_and_no_phase_linearization(self):
        state = candidate()
        state["iterations"]["work-a"] = iteration()
        state["orientations"]["actor-a"]["iterationIds"] = ["work-a"]
        state["orientations"]["team"] = {
            "perspective": "team", "subject": "Team", "iterationIds": ["work-a"],
            "claims": [claim("Shared interpretation", "interpretation")]}
        lc.validate(state, candidate=True)
        state["iterations"]["work-a"]["phases"]["Orientation"] = [claim("Not Design")]
        with self.assertRaisesRegex(ValueError, "Design phases"):
            lc.validate(state, candidate=True)

    def test_closure_and_feedback(self):
        state = candidate()
        i = iteration()
        state["iterations"]["work-a"] = i
        i["status"] = "closed"
        with self.assertRaisesRegex(ValueError, "retrospective"):
            lc.validate(state, candidate=True)
        i["retrospectives"] = [claim("Retrospective artifact input")]
        with self.assertRaisesRegex(ValueError, "unknown feedback"):
            lc.validate(state, candidate=True)
        i["feedback"] = {"receipt": "received", "basis": claim("Feedback arrived"),
                         "items": {"f1": {"observation": claim("Request"), "response": None}}}
        with self.assertRaisesRegex(ValueError, "response"):
            lc.validate(state, candidate=True)
        i["feedback"]["items"]["f1"]["response"] = claim("Proposed answer", "proposal")
        with self.assertRaisesRegex(ValueError, "response"):
            lc.validate(state, candidate=True)
        i["feedback"]["items"]["f1"]["response"] = claim("Rejected with explanation")
        lc.validate(state, candidate=True)
        i["feedback"] = {"receipt": "none-received", "basis": claim("Checked channel"), "items": {}}
        lc.validate(state, candidate=True)

    def test_recover_when_interrupted_before_state(self):
        c = candidate()
        real_save = lc.save_atomic
        def fail_state(path, obj):
            if path == self.path:
                raise OSError("simulated state write failure")
            real_save(path, obj)
        with patch.object(lc, "save_atomic", side_effect=fail_state):
            with self.assertRaises(OSError):
                lc.apply(self.path, "absent", c, notes(None, c))
        self.assertFalse(self.path.exists())
        with self.assertRaisesRegex(ValueError, "pending"):
            lc.read(self.path)
        recovered = lc.recover(self.path)
        self.assertEqual(lc.read(self.path)["state"], lc.replay(None, lc.load(recovered["evolutionPath"])))

    def test_recover_when_interrupted_after_state(self):
        self.init()
        state = lc.current(self.path)
        c = copy.deepcopy(state)
        c["openQuestions"]["q"] = claim("Unknown scope of feedback", "unknown")
        real_replace = lc.os.replace
        def fail_publish(src, dst):
            if Path(src) == lc.pending_path(self.path):
                raise OSError("simulated publish failure")
            return real_replace(src, dst)
        with patch.object(lc.os, "replace", side_effect=fail_publish):
            with self.assertRaises(OSError):
                lc.apply(self.path, lc.digest(state), c, notes(state, c))
        self.assertEqual(lc.current(self.path)["revision"], 2)
        with self.assertRaisesRegex(ValueError, "pending"):
            lc.read(self.path)
        out = lc.recover(self.path)
        self.assertEqual(lc.reconstruct_before(lc.current(self.path), lc.load(out["evolutionPath"])), state)

    def test_pending_unrelated_state_refuses_recovery(self):
        self.init()
        state = lc.current(self.path)
        lc.save_atomic(lc.pending_path(self.path), {"from": None, "to": {"revision": 3, "sha256": "wrong"}})
        with self.assertRaisesRegex(ValueError, "neither"):
            lc.recover(self.path)
        self.assertEqual(lc.current(self.path), state)
        self.assertTrue(lc.pending_path(self.path).is_file())


if __name__ == "__main__":
    unittest.main()
