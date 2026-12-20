import copy
import unittest
from context_model import validate, ContextError
from test_context import fixture

class IntegrityTests(unittest.TestCase):
    def test_dependency_cycle(self):
        d=fixture()
        for ident, dep in [('a','b'),('b','a')]:
            d['pendingConsequences'].append(dict(id=ident,proposal='Test',state='Pending',originAnswerIds=[],affectedTopicIds=[],dependsOn=[dep]))
        with self.assertRaisesRegex(ContextError,'circular'):
            validate(d)

    def test_self_dependency(self):
        d=fixture()
        d['pendingConsequences'].append(dict(id='a',proposal='Test',state='Pending',originAnswerIds=[],affectedTopicIds=[],dependsOn=['a']))
        with self.assertRaisesRegex(ContextError,'circular'):
            validate(d)

    def test_absorption(self):
        d=fixture()
        def answer(ident,target):
            return dict(id=ident,state='Absorbed',text='Alternative',author='fixture',provenance='fixture',history=[],citations=[],absorbedInto=target)
        d['topics']=[dict(id='t',title='Topic',summary=dict(id='s',text='',history=[],citations=[]),subtopics=[],questions=[
            dict(id='q1',text='Question one',history=[],currentAnswerId=None,answers=[answer('a','a')]),
            dict(id='q2',text='Question two',history=[],currentAnswerId=None,answers=[dict(id='b',state='Pending',text='Other',author='fixture',provenance='fixture',history=[],citations=[])])])]
        for target in ['a','b']:
            d['topics'][0]['questions'][0]['answers'][0]['absorbedInto']=target
            with self.assertRaisesRegex(ContextError,'same question'):
                validate(d)

    def test_context_identity(self):
        old=fixture()
        d=copy.deepcopy(old)
        d.update(id='other',contextId='other',revision=1,previousRevision=0)
        with self.assertRaisesRegex(ContextError,'identity'):
            validate(d,old)
