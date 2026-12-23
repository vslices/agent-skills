import unittest
from graph_queries import path_query, resolve, references
from reader import Snapshot

class GraphTests(unittest.TestCase):
    def test_cycle_and_frontier(self):
        p={'artifact':{'kind':'path'},'points':[{'id':x} for x in 'abc'],'connections':[{'id':'1','from':'a','to':'b'},{'id':'2','from':'b','to':'a'},{'id':'3','from':'b','to':'c'}]}
        r=path_query(p,'traverse','a',2)
        self.assertEqual(r['frontier'],['c'])
        self.assertEqual(len(r['connections']),2)
        self.assertFalse(path_query(p,'traverse','a',3)['truncated'])
        self.assertEqual(path_query(p,'get-entry-points'),[])
    def test_reference_resolution(self):
        s=Snapshot.__new__(Snapshot)
        s.complete=False
        endpoint={'artifactId':'d','kind':'artifact','nodeId':'d'}
        ref={'from':{'artifactId':'n','kind':'artifact','nodeId':'n'},'to':endpoint}
        s.instances={'n':[{'path':'n.json','digest':'x','instance':{'artifact':{'id':'n'},'revision':1,'references':[ref]}}]}
        self.assertEqual(resolve(s,endpoint)['status'],'outside-or-missing-in-scope')
        self.assertEqual(references(s,endpoint,'incoming')[0]['reference'],ref)
        s.instances['d']=[{'path':'d.json','digest':'y','instance':{'artifact':{'id':'d'},'revision':1,'references':[]}}]
        self.assertEqual(resolve(s,endpoint)['status'],'found')
        s.instances['d']*=2
        self.assertEqual(resolve(s,endpoint)['status'],'ambiguous')
    def test_missing_edge(self):
        with self.assertRaisesRegex(ValueError,'missing-graph-endpoint'):
            path_query({'artifact':{'kind':'path'},'points':[],'connections':[{'id':'x','from':'a','to':'b'}]},'get-points')
