"""Regression tests for the incremental modeling context."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from context_model import MODEL_KIND, ELEMENT_KINDS, validate, derive
from context import mutate

HERE = Path(__file__).resolve().parent
META = {"actor":"tester","reason":"regression test","approval":{"by":"tester","reference":"test decision"}}

class ContextTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"context.json"
        self.data = json.loads((HERE.parent/"assets/context.example.json").read_text(encoding="utf-8"))
        self.path.write_text(json.dumps(self.data),encoding="utf-8")
        self.element = self.data["elements"][0]
        self.interpretation = self.element["interpretations"][0]["id"]

    def read(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def transition(self, target, ident=None):
        return dict(op="transition",id=ident or self.interpretation,to=target,metadata=META)

    def test_example(self):
        validate(self.data)
        self.assertEqual(self.data["kind"],MODEL_KIND)
        self.assertEqual(derive(self.element),"Pending")

    def test_accept_and_revise(self):
        mutate(self.path,[self.transition("Partial")],0)
        first=self.read()
        self.assertEqual(derive(first["elements"][0]),"Partial")
        mutate(self.path,[self.transition("Defined")],1)
        second=self.read()
        validate(second,first)
        self.assertEqual(derive(second["elements"][0]),"Defined")
        self.assertEqual(second["previousRevision"],1)
        self.assertEqual(second["events"][:len(first["events"])],first["events"])

    def test_dry_run(self):
        before=self.path.read_bytes()
        mutate(self.path,[self.transition("Defined")],0,True)
        self.assertEqual(self.path.read_bytes(),before)

    def test_stale_revision(self):
        before=self.path.read_bytes()
        with self.assertRaises(Exception):
            mutate(self.path,[self.transition("Defined")],1)
        self.assertEqual(self.path.read_bytes(),before)

    def test_atomic_batch_failure(self):
        before=self.path.read_bytes()
        with self.assertRaises(Exception):
            mutate(self.path,[self.transition("Defined"),self.transition("Rejected")],0)
        self.assertEqual(self.path.read_bytes(),before)

    def test_duplicate_acceptance(self):
        add=dict(op="add",parent=self.element["id"],value=dict(type="interpretation",id="alternative",author="tester",value={"name":"Alternative"}),metadata=META)
        mutate(self.path,[self.transition("Defined"),add],0)
        before=self.path.read_bytes()
        with self.assertRaises(Exception):
            mutate(self.path,[self.transition("Defined","alternative")],1)
        self.assertEqual(self.path.read_bytes(),before)

    def test_missing_approval(self):
        op=self.transition("Defined")
        op["metadata"]={"actor":"tester","reason":"unapproved"}
        before=self.path.read_bytes()
        with self.assertRaises(Exception):
            mutate(self.path,[op],0)
        self.assertEqual(self.path.read_bytes(),before)

    def test_invalid_reference(self):
        bad=copy.deepcopy(self.data)
        bad["elements"][0]["interpretations"][0]["citations"]=["missing"]
        with self.assertRaises(Exception):
            validate(bad)

    def test_cli_init_and_no_overwrite(self):
        path=Path(self.tmp.name)/"new.json"
        cmd=[sys.executable,str(HERE/"context.py"),"init",str(path),"--orientation","Test"]
        first=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(first.returncode,0,first.stdout+first.stderr)
        before=path.read_bytes()
        second=subprocess.run(cmd,capture_output=True,text=True)
        self.assertNotEqual(second.returncode,0)
        self.assertEqual(path.read_bytes(),before)

    def test_absorption_preserves_alternative(self):
        add=dict(op="add",parent=self.element["id"],value=dict(type="interpretation",id="alternative",author="tester",value={"name":"Alternative"}),metadata=META)
        mutate(self.path,[self.transition("Defined"),add],0)
        op=self.transition("Absorbed","alternative")
        op.update(into=self.interpretation,value={"name":"Integrated"})
        mutate(self.path,[op],1)
        current,alternative=self.read()["elements"][0]["interpretations"]
        self.assertEqual(current["value"],{"name":"Integrated"})
        self.assertEqual(alternative["state"],"Absorbed")
        self.assertEqual(alternative["absorbedInto"],self.interpretation)
        self.assertEqual(alternative["value"],{"name":"Alternative"})
        self.assertTrue(any(h["field"]=="value" for h in current["history"]))

    def test_invalidation_preserves_identity(self):
        edit=dict(op="edit",id=self.interpretation,changes={"effect":"invalidatesElement"},metadata=META)
        mutate(self.path,[edit,self.transition("Defined")],0)
        element=self.read()["elements"][0]
        self.assertEqual(element["id"],self.element["id"])
        self.assertEqual(derive(element),"InvalidElement")

    def test_partial_invalidation_rejected(self):
        edit=dict(op="edit",id=self.interpretation,changes={"effect":"invalidatesElement"},metadata=META)
        before=self.path.read_bytes()
        with self.assertRaises(Exception):
            mutate(self.path,[edit,self.transition("Partial")],0)
        self.assertEqual(self.path.read_bytes(),before)

    def test_consequence_requires_explicit_decision(self):
        add=dict(op="add",parent=self.data["id"],value=dict(type="consequence",id="impact",proposal="Review affected element",originInterpretationIds=[self.interpretation],affectedElementIds=[self.element["id"]],dependsOn=[]),metadata=META)
        mutate(self.path,[add],0)
        before=self.read()
        self.assertEqual(before["pendingConsequences"][0]["state"],"Pending")
        mutate(self.path,[self.transition("Approved","impact")],1)
        after=self.read()
        self.assertEqual(after["pendingConsequences"][0]["state"],"Approved")
        self.assertEqual(after["elements"],before["elements"])

if __name__=="__main__":
    unittest.main()
