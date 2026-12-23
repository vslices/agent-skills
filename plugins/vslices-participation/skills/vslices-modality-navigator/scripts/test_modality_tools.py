"""Deterministic CLI and graph, audit and source regression."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import modality as mc
import modality_tools as nav
from test_modality import SCOPE,SOURCE,claim,selection,assessment,recommendation,op,plan,candidate,notes


class NavigatorTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.path=self.root/"modality.json"

    def cli(self,*args,code=0):
        p=subprocess.run([sys.executable,str(Path(mc.__file__)),*map(str,args)],capture_output=True,text=True)
        self.assertEqual(p.returncode,code,(p.stdout,p.stderr))
        return json.loads(p.stdout)

    def init(self):
        c=candidate()
        return mc.apply(self.path,"absent",c,notes(None,c))

    def apply(self,*operations):
        return nav.apply_operations(self.path,mc.read(self.path)["expected"],plan(*operations))

    def test_templates_and_init_reproducible_ids(self):
        self.assertEqual(self.cli("template","--scope-id","fixture","--description","Synthetic work scope")["scope"],SCOPE)
        self.assertEqual(self.cli("template","--collection","selection")["id"],"current")
        self.assertEqual(self.cli("template","--collection","assessments")["value"]["feasibility"],"unassessed")
        p=plan(op("add","selection",value=selection()),op("add","considerations",value=claim("Evidence")),initial=True)
        f=self.root/"plan.json"
        mc.save_atomic(f,p)
        preview=self.cli("preview-ops",self.path,"--expected","absent","--plan",f)
        self.assertFalse(self.path.exists())
        self.assertFalse(mc.evolution_dir(self.path).exists())
        result=self.cli("init",self.path,"--plan",f,"--plan-sha256",preview["planSha256"])
        self.assertEqual(preview["to"],result["to"])
        self.assertEqual(preview["operations"],result["operations"])
        self.assertEqual(mc.current(self.path)["selection"]["current"]["status"],"unknown")
        self.assertEqual(mc.replay(None,mc.load(result["evolutionPath"])),mc.current(self.path))

    def test_incremental_equivalence_and_no_auto_selection(self):
        self.init()
        before=mc.current(self.path)
        p=plan(op("update","recommendations","p",fields={"modality":"slice-first"}),
               op("add","openQuestions","q",value=claim("Unknown","unknown")))
        c,n,after,delta,_,_=nav.prepare_operations(before,p)
        legacy=copy.deepcopy(before)
        legacy["recommendations"]["p"]["modality"]="slice-first"
        legacy["openQuestions"]["q"]=claim("Unknown","unknown")
        self.assertEqual(c,legacy)
        self.assertEqual((after,delta),mc.prepare(before,legacy))
        preview=nav.preview_operations(self.path,mc.digest(before),p,include_details=True)
        out=nav.apply_operations(self.path,mc.digest(before),p,preview["planSha256"])
        event=mc.load(out["evolutionPath"])
        self.assertEqual(event["changes"],preview["changes"])
        self.assertEqual(mc.current(self.path)["selection"],before["selection"])
        self.assertEqual(mc.reconstruct_before(mc.current(self.path),event),before)

    def test_actual_selection_requires_explicit_new_basis(self):
        self.init()
        before=mc.current(self.path)
        with self.assertRaisesRegex(ValueError,"requires decision or observed"):
            self.apply(op("update","selection","current",fields={"status":"selected","modality":"slice-first","basis":claim("Just proposed","proposal")}))
        self.assertEqual(mc.current(self.path),before)
        self.apply(op("update","selection","current",fields=selection("selected","slice-first","decision","Choose after explicit review")))
        with self.assertRaisesRegex(ValueError,"updated explicit basis"):
            self.apply(op("update","selection","current",fields={"modality":"context-first"}))
        self.apply(op("update","selection","current",fields=selection("selected","context-first","decision","New sources and priority")))
        self.assertEqual(mc.current(self.path)["revision"],3)

    def test_nested_edits_and_reference_impact(self):
        self.init()
        before=mc.current(self.path)
        p=plan(op("add","considerations","extra",value=claim("Another constraint")),
               op("update","assessments","p",edits=[{"op":"append","pointer":"/considerationIds","value":"extra"},
                                                   {"op":"replace","pointer":"/basis/text","value":"Revised assessment"}]))
        preview=nav.preview_operations(self.path,mc.digest(before),p)
        self.assertEqual(preview["impacts"]["addedReferences"],[{"from":{"collection":"assessments","id":"p"},
                                                             "to":{"collection":"considerations","id":"extra"}}])
        nav.apply_operations(self.path,mc.digest(before),p)
        self.assertEqual(mc.current(self.path)["assessments"]["p"]["considerationIds"],["fact","extra"])
        with self.assertRaisesRegex(ValueError,"unknown considerations"):
            self.apply(op("remove","considerations","extra"))
        self.apply(op("remove","considerations","extra"),op("update","assessments","p",
                   edits=[{"op":"remove","pointer":"/considerationIds/1"}]))
        self.assertNotIn("extra",mc.current(self.path)["considerations"])

    def test_invalid_operations_do_not_write(self):
        self.init()
        original=self.path.read_bytes()
        cases=[
            [op("remove","openQuestions","absent")],
            [op("add","considerations","fact",value=claim("Duplicate ID"))],
            [op("update","selection","current",fields={"unrecognized":True})],
            [op("update","assessments","p",edits=[{"op":"replace","pointer":"/considerationIds/99","value":"x"}])],
            [op("update","assessments","p",edits=[{"op":"add","pointer":"/modality","value":"slice-first"}])],
            [op("update","assessments","p",edits=[{"op":"append","pointer":"/modality","value":"x"}])],
            [op("update","assessments","p",edits=[{"op":"remove","pointer":"/basis"}])],
            [op("update","assessments","p",fields={}),op("remove","assessments","p")],
            [op("add","selection","other",value=selection())],
        ]
        for ops in cases:
            with self.subTest(ops=ops),self.assertRaises(ValueError):
                self.apply(*ops)
            self.assertEqual(self.path.read_bytes(),original)

    def test_noop_and_stale_guards(self):
        self.init()
        s=mc.current(self.path)
        old=self.path.read_bytes()
        p=plan(op("update","selection","current",fields={"status":"unknown"}))
        preview=nav.preview_operations(self.path,mc.digest(s),p)
        self.assertEqual(preview["outcome"],"unchanged")
        self.assertFalse(preview["operations"][0]["changed"])
        out=nav.apply_operations(self.path,mc.digest(s),p,preview["planSha256"])
        self.assertEqual(self.path.read_bytes(),old)
        self.assertEqual(mc.load(out["evolutionPath"])["changes"],[])
        p["summary"]="Different plan"
        with self.assertRaisesRegex(ValueError,"plan changed"):
            nav.apply_operations(self.path,mc.digest(s),p,preview["planSha256"])
        self.apply(op("add","openQuestions","q",value=claim("Unknown","unknown")))
        with self.assertRaisesRegex(ValueError,"stale"):
            nav.apply_operations(self.path,mc.digest(s),p)

    def test_summary_filters_pagination_and_references(self):
        self.assertEqual(nav.summary(self.path)["status"],"absent")
        self.init()
        s=self.cli("summary",self.path)
        self.assertEqual(s["selection"],{"status":"unknown","modality":None,"basisKind":"unknown"})
        self.assertEqual(s["assessments"]["problem-first"]["uncertain"],1)
        self.assertEqual(s["recommendationsByAction"]["select"],1)
        r=self.cli("query",self.path,"--modality","problem-first","--ids-only","--limit",1)
        self.assertEqual(r["items"],[{"collection":"assessments","id":"p"}])
        self.assertEqual(r["total"],2)
        second=self.cli("query",self.path,"--modality","problem-first","--ids-only","--offset",1,"--expected",r["expected"])
        self.assertEqual(second["items"],[{"collection":"recommendations","id":"p"}])
        self.assertEqual(nav.query(self.path,status="unknown")["total"],1)
        self.assertEqual(nav.query(self.path,kind="proposal")["total"],1)
        self.assertEqual(nav.query(self.path,feasibility="uncertain")["total"],1)
        self.assertEqual(nav.query(self.path,action="select")["total"],1)
        self.assertEqual(nav.get(self.path,"assessments","p")["value"],assessment(refs=["fact"]))
        edges=nav.references(self.path,"assessments","p")["items"]
        self.assertEqual({i["direction"] for i in edges},{"incoming","outgoing"})

    def test_aggregate_diagnostics_and_cli_invalid(self):
        c=candidate()
        c["revision"]=1
        c["openQuestions"]={"one":claim("Unknown","unknown"),"two":claim("Unknown","unknown"),"bad":{}}
        c["recommendations"]["p"]["assessmentIds"]=["missing"]
        c["extra"]=True
        mc.save_atomic(self.path,c)
        out=self.cli("diagnose",self.path,code=1)
        pointers={d["pointer"] for d in out["diagnostics"]}
        self.assertTrue({"/openQuestions/bad","/recommendations/p/assessmentIds/0","/extra","/openQuestions"}<=pointers)
        self.assertIn("record.exact-duplicate",{d["code"] for d in out["diagnostics"]})
        self.path.write_text('{"x":1,"x":2}')
        self.assertEqual(self.cli("diagnose",self.path,code=1)["diagnostics"][0]["code"],"json.read")

    def test_cli_invalid_candidate_no_mutation(self):
        self.init()
        old=self.path.read_bytes()
        f=self.root/"p.json"
        mc.save_atomic(f,plan(op("add","openQuestions","q",value={}),op("add","assessments","bad",value={})))
        r=self.cli("preview-ops",self.path,"--expected",mc.read(self.path)["expected"],"--plan",f,code=1)
        self.assertTrue({"/openQuestions/q","/assessments/bad"}<={d["pointer"] for d in r["diagnostics"]})
        self.assertEqual(self.path.read_bytes(),old)

    def test_audit_restore_and_noop(self):
        self.init()
        self.apply(op("add","openQuestions","q",value=claim("Unknown","unknown")))
        self.apply()
        self.apply()
        state=mc.current(self.path)
        events=list(mc.evolution_dir(self.path).glob("*.json"))
        self.assertEqual(mc.from_history(list(reversed(events))),state)
        self.assertEqual(self.cli("audit",self.path)["outcomes"],{"initialized":1,"changed":1,"unchanged":2})
        with self.assertRaisesRegex(ValueError,"duplicate"):
            mc.from_history(events+events[:1])
        self.path.unlink()
        self.assertEqual(nav.audit(self.path)["status"],"review-required")
        self.cli("restore-local",self.path)
        self.assertEqual(mc.current(self.path),state)

    def test_history_snapshot_changes_and_new_noop(self):
        self.init()
        self.apply(op("add","openQuestions","q",value=claim("Unknown","unknown")))
        self.apply()
        r=self.cli("history",self.path,"--limit",2)
        self.assertEqual([i["outcome"] for i in r["items"]],["initialized","changed"])
        second=self.cli("history",self.path,"--offset",2,"--expected",r["expected"],"--expected-history",r["historySha256"])
        self.assertEqual(second["items"][0]["outcome"],"unchanged")
        row=self.cli("changes",self.path,"--from-revision",1,"--to-revision",2,"--id","q")["items"][0]
        self.assertEqual(nav.resolve_pointer(mc.load(row["file"]),row["pointer"])["after"],row["after"])
        self.apply()
        with self.assertRaisesRegex(ValueError,"history changed"):
            nav.history(self.path,expected=r["expected"],expected_history=r["historySha256"])

    def test_audit_gap_fork_malformed(self):
        self.init()
        second=self.apply(op("add","openQuestions","q",value=claim("Unknown","unknown")))
        self.apply(op("add","openQuestions","q2",value=claim("Another unknown","unknown")))
        fork=mc.load(second["evolutionPath"])
        fork["useId"]="f"*32
        mc.save_atomic(mc.final_path(self.path,fork),fork)
        self.assertIn("history.fork",{d["code"] for d in nav.audit(self.path)["diagnostics"]})
        mc.final_path(self.path,fork).unlink()
        Path(second["evolutionPath"]).unlink()
        (mc.evolution_dir(self.path)/"bad.json").write_text("invalid")
        self.assertTrue({"history.gap","history.file","history.edge"}<={d["code"] for d in nav.audit(self.path)["diagnostics"]})

    def test_audit_absence_and_pending(self):
        self.init()
        for p in mc.evolution_dir(self.path).glob("*.json"):
            p.unlink()
        self.assertEqual(nav.audit(self.path)["status"],"unverified")
        mc.pending_path(self.path).touch()
        self.assertEqual(nav.audit(self.path)["status"],"invalid")

    def test_sources_bindings_exact_hash_and_pointer(self):
        self.init()
        f=self.root/"evidence.json"
        f.write_text('{"a/b":{"~x":[true,"input"]}}')
        target=SOURCE["locator"]
        bindings={target:{"path":"evidence.json","sha256":hashlib.sha256(f.read_bytes()).hexdigest(),
                          "pointer":"/a~1b/~0x/1","expectedValue":"input"}}
        self.assertEqual(nav.sources_report(self.path)["status"],"unverified")
        r=nav.sources_report(self.path,self.root,bindings,include_history=True)
        self.assertEqual(r["status"],"structurally-consistent")
        self.assertEqual(r["items"][0]["pointerStatus"],"matched-exact-value")
        self.assertGreater(r["items"][0]["occurrenceCount"],3)
        bindings[target]["expectedValue"]="wrong"
        self.assertEqual(nav.sources_report(self.path,self.root,bindings)["status"],"invalid")
        bindings[target]={"path":"evidence.json","pointer":"/a~1b/~0x/0","expectedValue":1}
        self.assertEqual(nav.sources_report(self.path,self.root,bindings)["status"],"invalid")

    def test_sources_no_escape_and_unavailable(self):
        self.init()
        sub=self.root/"sub"
        sub.mkdir()
        f=self.root/"evidence.json"
        f.write_text('{"items":[0]}')
        (sub/"link").symlink_to(f)
        for path in ("../evidence.json",str(f),"link"):
            with self.subTest(path=path):
                self.assertEqual(nav.sources_report(self.path,sub,{SOURCE["locator"]:{"path":path}})["status"],"invalid")
        for ptr in ("/items/00","/items/2","/items/~2","items/0"):
            self.assertEqual(nav.sources_report(self.path,self.root,{SOURCE["locator"]:{"path":"evidence.json","pointer":ptr}})["status"],"invalid")
        self.assertEqual(nav.sources_report(self.path,self.root,{SOURCE["locator"]:{"path":"missing"}})["status"],"unverified")
        self.assertEqual(nav.sources_report(self.path,self.root,{SOURCE["locator"]:{"path":"evidence.json","sha256":"0"*64}})["status"],"invalid")


if __name__=="__main__":
    unittest.main()
