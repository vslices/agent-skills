import copy
import json
import unittest
import tempfile
import subprocess
import sys
from pathlib import Path
from diagnose_context import diagnose
from context import run_mutation
from context_model import load
from test_context import fixture, op_add, op_transition, AGENT, ContextTests

class DiagnosisTests(unittest.TestCase):
    def test_full_review(self):
        d=json.loads((Path(__file__).resolve().parent.parent/'assets/context.example.json').read_text(encoding='utf-8'))
        before=copy.deepcopy(d)
        report=diagnose(d)
        self.assertEqual(d,before)
        self.assertEqual(report['revision'],d['revision'])
        self.assertEqual(report['dimensions']['coherence'],'not-assessed')
        self.assertEqual(report['dimensions']['continuity'],'not-assessed')
        self.assertIn('continuity:question-1',[r['id'] for r in report['semanticReviews']])
        for r in report['semanticReviews']:
            self.assertEqual(r['status'],'pending')
            self.assertTrue(set(r['subjectIds']) <= set(report['subjects']))

    def test_incremental_answer_change(self):
        from test_context import ContextTests, op_transition
        case=ContextTests()
        case.setUp()
        try:
            case.setup_question()
            old=copy.deepcopy(case.data)
            case.mutate(op_transition('A1','Answered'))
            report=diagnose(case.data,old)
            ids={r['id'] for r in report['semanticReviews']}
            self.assertIn('answer:Q1',ids)
            self.assertIn('summary:T1-summary',ids)
            self.assertNotIn('topic:T2',ids)
            self.assertEqual(report['scope'],'incremental-candidates')
        finally:
            case.tearDown()

    def test_incremental_is_read_only_with_changes_and_recovery_commands(self):
        case=ContextTests();case.setUp()
        try:
            case.setup_question();old=copy.deepcopy(case.data)
            case.mutate(op_transition('A1','Answered'))
            before=copy.deepcopy(case.data)
            report=diagnose(case.data,old,scope='incremental',context_file=case.path,result_projection='operational')
            self.assertEqual(case.data,before)
            self.assertEqual(report['scopeEffective'],'incremental')
            self.assertIn('A1',report['changedIds'])
            request=next(x for x in report['evidenceRequests'] if x['entityId']=='A1')
            self.assertEqual(request['command'],'get')
            self.assertEqual(request['arguments']['--projection'],'operational')
            self.assertIn('selectionReasons',report)
        finally: case.tearDown()

    def test_missing_previous_and_orientation_change_escalate_to_full(self):
        d=json.loads((Path(__file__).resolve().parent.parent/'assets/context.example.json').read_text())
        self.assertEqual(diagnose(d,scope='incremental')['scopeEffective'],'full')
        previous=copy.deepcopy(d)
        current=copy.deepcopy(d);current['revision']+=1;current['previousRevision']=previous['revision']
        current['orientation']['text']+=' changed'
        current['orientation']['confirmed']=False
        current['activity']['phase']='awaitingOrientation'
        current['events'].append({'id':'test-event','revision':current['revision'],'type':'edit-orientation',
            'targetIds':[current['orientation']['id']],'metadata':AGENT,'before':{'text':previous['orientation']['text']}})
        current['orientation']['history'].append({'field':'text','before':previous['orientation']['text'],
            'actor':AGENT['actor'],'reason':AGENT['reason']})
        report=diagnose(current,previous,scope='incremental')
        self.assertEqual(report['scopeEffective'],'full')

    def test_full_before_closure_and_absence_is_not_consistency(self):
        d=json.loads((Path(__file__).resolve().parent.parent/'assets/context.example.json').read_text())
        previous=copy.deepcopy(d); current=copy.deepcopy(d)
        previous['orientation']['confirmed']=True;previous['activity']['phase']='exploring'
        current['orientation']['confirmed']=True;current['activity']['phase']='closureProposed'
        current['revision']+=1;current['previousRevision']=previous['revision']
        current['events'].append({'id':'test-close','revision':current['revision'],'type':'transition-activity',
            'targetIds':[current['activity']['id']],'metadata':AGENT,'before':{'phase':previous['activity']['phase']}})
        report=diagnose(current,previous,scope='incremental')
        self.assertEqual(report['scopeEffective'],'full')
        self.assertEqual(report['semanticVerdict'],'not-assessed')
        self.assertEqual(report['dimensionsPending'],['coherence','cohesion','continuity'])

    def test_projection_and_legacy_mutation_contract(self):
        d=json.loads((Path(__file__).resolve().parent.parent/'assets/context.example.json').read_text())
        compact=diagnose(d,result_projection='compact')
        full=diagnose(d,result_projection='full')
        self.assertEqual(compact['candidateIds'],full['candidateIds'])
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'ctx.json';path.write_text(json.dumps(fixture()))
            result=run_mutation(path,[op_add('ctx','topic','T',title='T')],0,False)
            self.assertTrue({'ok','dryRun','revision','previousRevision','affectedIds'} <= set(result))
            self.assertTrue(result['persisted'])
