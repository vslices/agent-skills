import copy
import unittest
from pathlib import Path
from context_model import load
from validate_context import diagnose, RULES

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.d=load(Path(__file__).resolve().parent.parent/"assets/context.scenario.json")
    def test_valid_scenario(self):
        before=copy.deepcopy(self.d)
        report=diagnose(self.d)
        self.assertFalse(any(f["severity"]=="error" for f in report["findings"]))
        self.assertEqual(before,self.d)
    def relation(self):
        return next(e["interpretations"][0]["value"] for e in self.d["elements"] if e["kind"]=="relation" and e["interpretations"][0]["value"]["predicate"] in RULES)
    def test_wrong_endpoint(self):
        v=self.relation()
        v["from"],v["to"]=v["to"],v["from"]
        self.assertIn("incompatible-endpoints",[f["code"] for f in diagnose(self.d)["findings"]])
    def test_unknown_predicate(self):
        self.relation()["predicate"]="experimental"
        self.assertFalse(any(f["severity"]=="error" for f in diagnose(self.d)["findings"]))
    def test_partial_endpoint(self):
        v=self.relation()
        e=next(e for e in self.d["elements"] if e["id"]==v["from"])
        e["interpretations"][0]["state"]="Partial"
        self.assertIn("unsettled-endpoint",[f["code"] for f in diagnose(self.d)["findings"]])

    def test_review_preserves_evidence(self):
        report=diagnose(self.d)
        self.assertEqual(report["revision"],self.d["revision"])
        self.assertEqual(report["sources"],self.d["sources"])
        self.assertEqual(report["dimensions"]["coherence"],"not-assessed")
        self.assertEqual(report["dimensions"]["cohesion"],"not-assessed")
        self.assertTrue(report["semanticReviews"])
        for review in report["semanticReviews"]:
            self.assertEqual(review["status"],"pending")
            self.assertEqual(len(review["subjects"]),3)
            for subject in review["subjects"]:
                e=next(e for e in self.d["elements"] if e["id"]==subject["elementId"])
                self.assertEqual(subject["interpretation"]["id"],e["currentInterpretationId"])
                self.assertEqual(subject["interpretation"]["provenance"],e["interpretations"][0]["provenance"])
    def test_integrity_error_not_semantic_verdict(self):
        v=self.relation()
        v["from"],v["to"]=v["to"],v["from"]
        report=diagnose(self.d)
        self.assertEqual(report["dimensions"]["integrity"],"errors-detected")
        self.assertEqual(report["dimensions"]["coherence"],"not-assessed")

    def test_semantic_fixtures_are_structurally_valid(self):
        import json
        import jsonschema
        root=Path(__file__).resolve().parent.parent
        schema=json.loads((root/"assets/context.schema.json").read_text(encoding="utf-8"))
        cases=json.loads((root/"references/evaluation-cases.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["path"]):
                d=load(root/case["path"])
                jsonschema.validate(d,schema)
                report=diagnose(d)
                self.assertEqual(report["dimensions"]["integrity"],"no-detected-errors")
                self.assertEqual(report["dimensions"]["coherence"],"not-assessed")
                self.assertIn("relation:"+case["target"],[r["id"] for r in report["semanticReviews"]])
                self.assertNotIn("expected",json.dumps(report))
