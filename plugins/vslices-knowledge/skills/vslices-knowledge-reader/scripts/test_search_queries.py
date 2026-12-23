import unittest
from reader import Snapshot
from search_queries import search

class SearchTests(unittest.TestCase):
    def setUp(self):
        self.s=Snapshot.__new__(Snapshot)
        self.s.targets={'t':{'name':'Pago','aliases':['Subsidio']}}
        self.s.instances={'d':[{'path':'d.json','digest':'x','instance':{'artifact':{'id':'d','kind':'document','targetId':'t'},'revision':1,'responsibility':{'type':'behavior','question':{'text':'¿Quién inicia?'}},'rootId':'r','questions':[{'id':'q','text':'Autorización','parent':None,'answer':{'id':'a','fragments':[{'id':'f','text':'El supervisor autoriza el pago.'},{'id':'g','text':'Excepción: autorización especial.'}]}}]}}]}
    def test_normalization_and_filter(self):
        r=search(self.s,'AUTORIZACION',kind='fragment')
        self.assertEqual([m['nodeId'] for m in r['matches']],['g'])
        self.assertEqual(search(self.s,'pago',target='missing')['total'],0)
        self.assertEqual(search(self.s,'pago',perspective='behavior',kind='fragment')['total'],2)
    def test_pagination(self):
        r=search(self.s,'pago',limit=1)
        self.assertEqual(r['nextOffset'],1)
        self.assertNotEqual(r['matches'],search(self.s,'pago',limit=1,offset=1)['matches'])
    def test_no_semantic_claim(self):
        self.assertEqual(search(self.s,'xyz')['status'],'not-found')
        with self.assertRaises(ValueError):
            search(self.s,'!!!')
