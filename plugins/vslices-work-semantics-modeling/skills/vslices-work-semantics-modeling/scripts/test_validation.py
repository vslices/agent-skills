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
