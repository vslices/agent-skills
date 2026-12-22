import unittest
from provenance import cite_json
from source_queries import passage, inverse, revisions
from reader import Snapshot

class SourceTests(unittest.TestCase):
    def test_exact_and_logical(self):
        a={'schemaVersion':'1.0.0','contextId':'c','revision':1,'topics':[{'id':'t','text':'old'}]}
        b={**a,'revision':2,'topics':[{'id':'other'},{'id':'t','text':'new'}]}
        x=cite_json('semantic-pressure','context',a,'/topics/0/text')
        y=cite_json('semantic-pressure','context',b,'/topics/1/text')
        s=Snapshot.__new__(Snapshot)
        s.instances={'d':[{'path':'d.json','instance':{'revision':1,'fragments':[{'sources':[x]},{'sources':[y]}]}}]}
        self.assertEqual(len(inverse(s,x,'exact')['matches']),1)
        self.assertEqual(len(inverse(s,x,'logical')['matches']),2)
        self.assertEqual(len(revisions(s,'context')),2)
        self.assertEqual(passage(x,[('context',b)])['status'],'unverified')
        self.assertEqual(passage(x,[('context',b),('context',a)])['value'],'old')
        self.assertEqual(passage({**x,'anchors':[]},[('context',a)])['status'],'invalid')
    def test_generic_has_no_logical_identity(self):
        s=Snapshot.__new__(Snapshot)
        s.instances={}
        ref=cite_json('json','file',{'x':1},'/x')
        self.assertEqual(inverse(s,ref,'logical')['status'],'logical-identity-unavailable')
