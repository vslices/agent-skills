import copy
import unittest
from continuity import diagnose

def element(id,kind,value,state="Defined",effect="definesElement"):
    return dict(id=id,kind=kind,currentInterpretationId=id+"-v1",interpretations=[dict(id=id+"-v1",state=state,effect=effect,value=value)])

class ContinuityTests(unittest.TestCase):
    def setUp(self):
        self.w=dict(id="w",kind="work-semantics",revision=0,elements=[element("p","profile",{}),element("f","workFlow",{}),element("r","relation",dict(from_="p",predicate="executes",to="f"))])
        self.w["elements"][2]["interpretations"][0]["value"]["from"]="p"
        self.s=dict(id="s",kind="system-realizations",revision=0,elements=[element("a","feature",{})])
        self.l=dict(workContextId="w",systemContextId="s",links=[dict(id="l",featureId="a",workFlowId="f",profileIds=["p"],justification="Records work result")])
    def codes(self):
        before=copy.deepcopy((self.w,self.s,self.l))
        result=diagnose(self.w,self.s,self.l)
        self.assertEqual(before,(self.w,self.s,self.l))
        return [f["code"] for f in result["findings"]]
    def test_valid(self):
        self.assertEqual(self.codes(),["semantic-review"])
    def test_missing_profile(self):
        self.l["links"][0]["profileIds"]=["absent"]
        self.assertIn("invalid-reference",self.codes())
    def test_partial(self):
        self.w["elements"][0]["interpretations"][0]["state"]="Partial"
        self.assertIn("unsettled-reference",self.codes())
    def test_invalidated(self):
        self.w["elements"][0]["interpretations"][0]["effect"]="invalidatesElement"
        self.assertIn("unsettled-reference",self.codes())
    def test_missing_execution(self):
        self.w["elements"].pop()
        self.assertIn("execution-not-established",self.codes())
    def test_no_mandatory_link(self):
        self.l["links"]=[]
        self.assertEqual(self.codes(),[])
    def test_wrong_context(self):
        self.l["workContextId"]="other"
        with self.assertRaises(ValueError):
            self.codes()
    def test_missing_justification(self):
        self.l["links"][0]["justification"]=""
        self.assertIn("missing-justification",self.codes())
