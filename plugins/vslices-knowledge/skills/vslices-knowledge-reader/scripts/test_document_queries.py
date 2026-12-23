import unittest
from document_queries import query_document

class DocumentTests(unittest.TestCase):
    def setUp(self):
        source={'kind':'text','locator':'evidence'}
        self.doc={'artifact':{'kind':'document'},'rootId':'r','responsibility':{'question':{'text':'Root'}},'rootLimitation':{'status':'partial','reason':'bounded','sources':[source]},'questions':[{'id':'q','parent':None,'text':'Rule?','reason':'detail','answer':{'id':'a','fragments':[{'id':'f','text':'Rule','sources':[source]},{'id':'e','text':'Exception','sources':[source]}]}},{'id':'child','parent':'q','text':'Child?','reason':'detail'}]}
    def test_fragment_context(self):
        result=query_document(self.doc,'get-fragment','f')[0]
        self.assertEqual(result['siblingFragmentIds'],['e'])
        self.assertEqual([q['id'] for q in result['questionPath']],['r','q'])
        self.assertEqual(result['questionPath'][0]['limitation']['status'],'partial')
        self.assertNotIn('answer',result['questionPath'][1])
    def test_answer_and_subtree(self):
        self.assertEqual(len(query_document(self.doc,'get-answer','a')[0]['answer']['fragments']),2)
        self.assertEqual([x['question']['id'] for x in query_document(self.doc,'get-subtree','q')],['q','child'])
        self.assertEqual(query_document(self.doc,'get-fragment','missing'),[])
    def test_cycle(self):
        self.doc['questions'][0]['parent']='child'
        with self.assertRaisesRegex(ValueError,'question-cycle'):
            query_document(self.doc,'get-answer','a')
    def test_questions_no_answers(self):
        self.assertEqual(query_document(self.doc,'get-questions')[1]['answerId'],'a')
        self.assertNotIn('answer',query_document(self.doc,'get-questions')[1])
