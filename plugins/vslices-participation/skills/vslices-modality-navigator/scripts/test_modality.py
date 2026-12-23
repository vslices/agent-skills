"""Contract, continuity and epistemic boundary tests. Synthetic fixtures only."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import modality as mc
import modality_tools as nav

SCOPE = {"id":"fixture","description":"Synthetic work scope"}
SOURCE = {"locator":"fixture:input","detail":"Synthetic evidence"}
META = {"actor":"fixture actor","summary":"Review","reason":"Exercise contract","sources":[SOURCE]}


def claim(text, kind="observed"):
    return {"kind":kind,"text":text,"attributedTo":"fixture actor","sources":[] if kind=="unknown" else [SOURCE]}


def selection(status="unknown", modality=None, kind="unknown", text="Not established", refs=None):
    return {"status":status,"modality":modality,"basis":claim(text,kind),"assessmentIds":refs or []}


def assessment(modality="problem-first", feasibility="uncertain", refs=None, kind="interpretation"):
    return {"modality":modality,"feasibility":feasibility,"basis":claim("Assess evidence",kind),"considerationIds":refs or []}


def recommendation(action="select", modality="problem-first", refs=None):
    return {"action":action,"modality":modality,"basis":claim("Recommend a bounded focus","proposal"),"assessmentIds":refs or []}


def op(action, collection, key=None, **data):
    return {"op":action,"collection":collection,"id":key,"summary":"Change record","reason":"Fixture reason",
            "sources":[SOURCE],**data}


def plan(*operations, initial=False):
    return {**META,"operations":list(operations),**({"scope":SCOPE} if initial else {})}


def candidate():
    s = mc.empty(SCOPE,0)
    s["selection"]["current"] = selection()
    s["considerations"]["fact"] = claim("A visible problem has been reported")
    s["assessments"]["p"] = assessment(refs=["fact"])
    s["recommendations"]["p"] = recommendation(refs=["p"])
    return s


def notes(before, after):
    return {**META,"changes":[{"collection":c["collection"],"id":c["id"],"summary":"Change record",
                             "reason":"Fixture reason","sources":[SOURCE]} for c in mc.differences(before,after)]}


class ContractTests(unittest.TestCase):
    def test_empty_does_not_invent_selection(self):
        s = mc.empty(SCOPE, 0)
        mc.validate(s,candidate=True)
        self.assertFalse(s["selection"])
        self.assertEqual(mc.prepare(None,s)[0]["revision"],1)

    def test_unknown_vs_explicit_unselected_vs_selected(self):
        s = candidate()
        for value in (selection(), selection("unselected",None,"observed","Explicitly not selected"),
                      selection("selected","context-first","decision","Authorized selection")):
            s["selection"]["current"] = value
            mc.validate(s,candidate=True)

    def test_recommendation_never_promotes_current(self):
        s = candidate()
        mc.validate(s,candidate=True)
        self.assertEqual(mc.prepare(None,s)[0]["selection"]["current"]["status"],"unknown")
        s["selection"]["current"] = selection("selected","problem-first","proposal","Proposed")
        with self.assertRaisesRegex(ValueError,"requires decision or observed"):
            mc.validate(s,candidate=True)

    def test_invalid_current_and_target(self):
        cases = [
            selection("unknown","context-first"),
            selection("unselected",None,"unknown"),
            selection("selected",None,"decision"),
            selection("selected","orientation","decision"),
            selection("unknown",None,"observed"),
        ]
        for value in cases:
            s = candidate()
            s["selection"]["current"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                mc.validate(s,candidate=True)
        s = candidate()
        s["selection"]["other"] = selection()
        with self.assertRaisesRegex(ValueError,"fixed current"):
            mc.validate(s,candidate=True)

    def test_every_modal_switch_allowed_with_new_basis(self):
        for first in sorted(mc.MODALITIES):
            for second in sorted(mc.MODALITIES - {first}):
                before = mc.prepare(None,candidate())[0]
                before["selection"]["current"] = selection("selected",first,"decision",f"Choose {first}")
                c = copy.deepcopy(before)
                c["selection"]["current"] = selection("selected",second,"decision",f"New evidence supports {second}")
                self.assertEqual(mc.prepare(before,c)[0]["selection"]["current"]["modality"],second)
                c["selection"]["current"]["basis"] = before["selection"]["current"]["basis"]
                with self.assertRaisesRegex(ValueError,"updated explicit basis"):
                    mc.prepare(before,c)

    def test_recommendation_guard_and_defer(self):
        s = candidate()
        s["recommendations"]["p"] = recommendation("defer",None)
        mc.validate(s,candidate=True)
        for a,m in (("switch",None),("maintain","Orientation"),("defer","slice-first")):
            s["recommendations"]["p"] = recommendation(a,m)
            with self.assertRaises(ValueError):
                mc.validate(s,candidate=True)
        s["recommendations"]["p"] = recommendation()
        s["recommendations"]["p"]["basis"]["kind"] = "decision"
        with self.assertRaisesRegex(ValueError,"not an authorized decision"):
            mc.validate(s,candidate=True)

    def test_feasibility_not_scoring_or_authority(self):
        s = candidate()
        s["assessments"]["p"] = assessment(feasibility="feasible",kind="unknown")
        with self.assertRaisesRegex(ValueError,"grounded basis"):
            mc.validate(s,candidate=True)
        s["assessments"]["p"] = assessment(feasibility="feasible")
        s["assessments"]["p"]["score"] = 99
        with self.assertRaises(ValueError):
            mc.validate(s,candidate=True)

    def test_reference_and_evidence_guards(self):
        s = candidate()
        s["recommendations"]["p"]["assessmentIds"] = ["missing"]
        with self.assertRaisesRegex(ValueError,"unknown assessments"):
            mc.validate(s,candidate=True)
        s["recommendations"]["p"]["assessmentIds"] = ["p","p"]
        with self.assertRaisesRegex(ValueError,"duplicate"):
            mc.validate(s,candidate=True)
        s["recommendations"]["p"]["assessmentIds"] = ["p"]
        s["recommendations"]["p"]["basis"]["sources"] = []
        with self.assertRaisesRegex(ValueError,"evidence"):
            mc.validate(s,candidate=True)


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"modality.json"

    def init(self):
        c = candidate()
        return mc.apply(self.path,"absent",c,notes(None,c))

    def test_init_update_noop_replay(self):
        self.assertEqual(mc.read(self.path)["expected"],"absent")
        first = self.init()
        before = mc.current(self.path)
        c = copy.deepcopy(before)
        c["selection"]["current"] = selection("selected","problem-first","decision","Authorized choice",["p"])
        second = mc.apply(self.path,mc.digest(before),c,notes(before,c))
        after = mc.current(self.path)
        self.assertEqual(after["revision"],2)
        self.assertEqual(mc.reconstruct_before(after,mc.load(second["evolutionPath"])),before)
        old = self.path.read_bytes()
        third = mc.apply(self.path,mc.digest(after),after,notes(after,after))
        self.assertEqual(third["outcome"],"unchanged")
        self.assertEqual(third["from"],third["to"])
        self.assertEqual(self.path.read_bytes(),old)
        self.assertEqual(mc.from_history([third["evolutionPath"],first["evolutionPath"],second["evolutionPath"]]),after)
        self.assertEqual(len(list(mc.evolution_dir(self.path).glob("*.json"))),3)

    def test_stale_scope_wrong_kind(self):
        self.init()
        state = mc.current(self.path)
        with self.assertRaisesRegex(ValueError,"stale"):
            mc.apply(self.path,"absent",state,notes(state,state))
        c = copy.deepcopy(state)
        c["scope"]["id"] = "other"
        with self.assertRaisesRegex(ValueError,"scope"):
            mc.apply(self.path,mc.digest(state),c,notes(state,c))
        c = copy.deepcopy(state)
        c["kind"] = "vslices-lifecycle"
        with self.assertRaisesRegex(ValueError,"unknown state contract"):
            mc.apply(self.path,mc.digest(state),c,notes(state,c))
        self.assertEqual(mc.current(self.path),state)

    def test_missing_state_restore_retained_history(self):
        first = self.init()
        s = mc.current(self.path)
        noop = mc.apply(self.path,mc.digest(s),s,notes(s,s))
        self.path.unlink()
        with self.assertRaisesRegex(ValueError,"history"):
            mc.read(self.path)
        with self.assertRaisesRegex(ValueError,"omits"):
            mc.restore(self.path,[first["evolutionPath"]])
        mc.restore(self.path,[noop["evolutionPath"],first["evolutionPath"]])
        self.assertEqual(mc.current(self.path),s)
        with self.assertRaisesRegex(ValueError,"absent"):
            mc.restore(self.path,[first["evolutionPath"],noop["evolutionPath"]])

    def test_pending_before_state(self):
        c = candidate()
        real = mc.save_atomic
        def fail_state(path,obj):
            if path == self.path:
                raise OSError("simulated failure")
            real(path,obj)
        with patch.object(mc,"save_atomic",side_effect=fail_state), self.assertRaises(OSError):
            mc.apply(self.path,"absent",c,notes(None,c))
        self.assertFalse(self.path.exists())
        with self.assertRaisesRegex(ValueError,"pending"):
            mc.read(self.path)
        out = mc.recover(self.path)
        self.assertEqual(mc.replay(None,mc.load(out["evolutionPath"])),mc.current(self.path))

    def test_pending_after_state(self):
        self.init()
        s = mc.current(self.path)
        c = copy.deepcopy(s)
        c["openQuestions"]["q"] = claim("Unknown","unknown")
        real = mc.os.replace
        def fail_publish(src,dst):
            if Path(src)==mc.pending_path(self.path):
                raise OSError("simulated publish failure")
            return real(src,dst)
        with patch.object(mc.os,"replace",side_effect=fail_publish), self.assertRaises(OSError):
            mc.apply(self.path,mc.digest(s),c,notes(s,c))
        self.assertEqual(mc.current(self.path)["revision"],2)
        with self.assertRaisesRegex(ValueError,"pending"):
            mc.read(self.path)
        out = mc.recover(self.path)
        self.assertEqual(mc.reconstruct_before(mc.current(self.path),mc.load(out["evolutionPath"])),s)

    def test_pending_unrelated_state(self):
        self.init()
        s = mc.current(self.path)
        mc.save_atomic(mc.pending_path(self.path),{"from":None,"to":{"revision":3,"sha256":"wrong"}})
        with self.assertRaisesRegex(ValueError,"neither"):
            mc.recover(self.path)
        self.assertEqual(mc.current(self.path),s)

    def test_tamper_and_strict_json(self):
        first = self.init()
        e = mc.load(first["evolutionPath"])
        e["to"]["revision"] = True
        with self.assertRaisesRegex(ValueError,"invalid revision"):
            mc.replay(None,e)
        e = mc.load(first["evolutionPath"])
        e["changes"][0]["after"]["basis"]["text"] = "Tampered"
        with self.assertRaisesRegex(ValueError,"congruent"):
            mc.replay(None,e)
        self.path.write_text('{"a":1,"a":2}')
        with self.assertRaisesRegex(ValueError,"duplicate"):
            mc.read(self.path)

    def test_lock_and_annotation(self):
        c = candidate()
        mc.lock_path(self.path).touch()
        with self.assertRaisesRegex(ValueError,"lock"):
            mc.read(self.path)
        mc.lock_path(self.path).unlink()
        n = notes(None,c)
        n["changes"]=[]
        with self.assertRaisesRegex(ValueError,"annotation"):
            mc.apply(self.path,"absent",c,n)
        self.assertFalse(self.path.exists())


if __name__=="__main__":
    unittest.main()
