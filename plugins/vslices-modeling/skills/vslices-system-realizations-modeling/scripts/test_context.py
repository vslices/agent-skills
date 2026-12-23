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


    def test_semantic_fields_all_kinds(self):
        from context_model import VALUE_FIELDS, ContextError
        for kind, fields in VALUE_FIELDS.items():
            with self.subTest(kind=kind):
                d=copy.deepcopy(self.data)
                e=d["elements"][0]
                e["kind"]=kind
                a=e["interpretations"][0]
                a["value"]={k: ([] if t=="array" else "Example") for k,t in fields.items() if k not in ("from","to")}
                validate(d)
                a["value"]["unknownField"]="invalid"
                with self.assertRaises(ContextError):
                    validate(d)

    def test_invalid_field_type(self):
        from context_model import ContextError
        d=copy.deepcopy(self.data)
        d["elements"][0]["interpretations"][0]["value"]={"name":[]}
        with self.assertRaises(ContextError):
            validate(d)

    def test_absorption_preserves_history(self):
        add=dict(op="add",parent=self.element["id"],value=dict(type="interpretation",id="alternative",author="tester",value={"name":"Alternative"}),metadata=META)
        mutate(self.path,[self.transition("Defined"),add],0)
        op=self.transition("Absorbed","alternative")
        op.update(into=self.interpretation,value={"name":"Integrated"})
        mutate(self.path,[op],1)
        a,b=self.read()["elements"][0]["interpretations"]
        self.assertEqual(a["value"]["name"],"Integrated")
        self.assertEqual(b["state"],"Absorbed")
        self.assertEqual(b["absorbedInto"],a["id"])
        self.assertTrue(any(h["field"]=="value" for h in a["history"]))

    def test_invalidation(self):
        edit=dict(op="edit",id=self.interpretation,changes={"effect":"invalidatesElement"},metadata=META)
        mutate(self.path,[edit],0)
        before=self.path.read_bytes()
        from context_model import ContextError
        with self.assertRaises(ContextError):
            mutate(self.path,[self.transition("Partial")],1)
        self.assertEqual(self.path.read_bytes(),before)
        mutate(self.path,[self.transition("Defined")],1)
        self.assertEqual(derive(self.read()["elements"][0]),"InvalidElement")

    def test_incorrect_and_recovery(self):
        mutate(self.path,[self.transition("Defined")],0)
        mutate(self.path,[self.transition("Incorrect")],1)
        self.assertEqual(derive(self.read()["elements"][0]),"IncorrectInterpretation")
        mutate(self.path,[self.transition("Partial")],2)
        self.assertEqual(derive(self.read()["elements"][0]),"Partial")

    def test_consequence_dependencies_no_propagation(self):
        def add(ident,deps):
            return dict(op="add",parent=self.data["id"],value=dict(type="consequence",id=ident,proposal="Review knowledge",originInterpretationIds=[self.interpretation],affectedElementIds=[self.element["id"]],dependsOn=deps),metadata=META)
        mutate(self.path,[add("c1",[]),add("c2",["c1"])],0)
        before=self.path.read_bytes()
        from context_model import ContextError
        with self.assertRaises(ContextError):
            mutate(self.path,[self.transition("Approved","c2")],1)
        self.assertEqual(self.path.read_bytes(),before)
        mutate(self.path,[self.transition("Approved","c1"),self.transition("Approved","c2")],1)
        self.assertEqual(self.read()["elements"],self.data["elements"])

    def test_relation_requires_justification(self):
        from context_model import ContextError
        d=copy.deepcopy(self.data)
        e=d["elements"][0]
        a=e["interpretations"][0]
        e["kind"]="relation"
        e["currentInterpretationId"]=a["id"]
        a["state"]="Defined"
        a["value"]={"from":e["id"],"to":e["id"],"predicate":"relates"}
        with self.assertRaises(ContextError):
            validate(d)
        a["value"]["justification"]="Example relationship"
        validate(d)



    def test_realistic_scenario(self):
        d=json.loads((HERE.parent/"assets/context.scenario.json").read_text(encoding="utf-8"))
        validate(d)
        self.assertEqual(set(e["kind"] for e in d["elements"]),set(ELEMENT_KINDS))
        self.assertTrue(all(derive(e)=="Defined" for e in d["elements"]))
        self.path.write_text(json.dumps(d),encoding="utf-8")
        relation=next(e for e in d["elements"] if e["kind"]=="relation")
        endpoint=relation["interpretations"][0]["value"]["to"]
        cmd=[sys.executable,str(HERE/"context.py"),"backlinks",str(self.path),endpoint]
        result=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(relation["currentInterpretationId"],json.loads(result.stdout))
        subject=next(e for e in d["elements"] if e["id"]==endpoint)
        mutate(self.path,[self.transition("Incorrect",subject["currentInterpretationId"])],0)
        revised=self.read()
        validate(revised,d)
        self.assertEqual(next(e for e in revised["elements"] if e["id"]==relation["id"]),relation)
        self.assertEqual(derive(next(e for e in revised["elements"] if e["id"]==endpoint)),"IncorrectInterpretation")

    def test_scenario_schema(self):
        import jsonschema
        schema=json.loads((HERE.parent/"assets/context.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        for name in ("context.example.json","context.scenario.json"):
            data=json.loads((HERE.parent/"assets"/name).read_text(encoding="utf-8"))
            jsonschema.validate(data,schema)
            validate(data)


if __name__=="__main__":
    unittest.main()
