#!/usr/bin/env python3
"""Deterministic acceptance and boundary regression tests (no external libraries)."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from context_model import validate, derive, ContextError, load
from context import run_mutation, apply_one

HERE = Path(__file__).resolve().parent
APPROVED = {'actor':'user', 'reason':'explicit decision', 'approval':{'by':'user','reference':'test:explicit'}}
AGENT = {'actor':'Limen', 'reason':'material question discovered'}

def fixture():
    return {'schemaVersion':'1.0.0','id':'ctx','contextId':'ctx','revision':0,
            'previousRevision':None,'activity':{'id':'act','phase':'awaitingOrientation'},
            'orientation':{'id':'ori','text':'Explore a domain','confirmed':False,'history':[]},
            'topics':[],'pendingConsequences':[],'events':[],'sources':[]}

def op_add(parent, kind, ident, **kw):
    return {'op':'add','parent':parent, 'value':{'type':kind,'id':ident,**kw},'metadata':AGENT}

def op_transition(ident,to,meta=APPROVED,**kw):
    return {'op':'transition','id':ident,'to':to,'metadata':meta,**kw}

class ContextTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'context.json'
        self.save()
    def tearDown(self):
        self.temp.cleanup()
    def save(self):
        self.path.write_text(json.dumps(self.data),encoding='utf-8')
    def mutate(self,*ops,expected=None,dry=False):
        result=run_mutation(self.path,ops,expected if expected is not None else load(self.path)['revision'],dry)
        if not dry:self.data=load(self.path)
        return result
    def setup_question(self):
        self.mutate(op_transition('ori','Confirmed'))
        self.mutate(op_add('ctx','topic','T1',title='Main topic'))
        self.mutate(op_add('ctx','topic','T2',title='Other topic'))
        self.mutate(op_add('T1','question','Q1',text='What is true?'))
        self.mutate(op_add('Q1','answer','A1',text='Initial proposal',author='Limen',provenance='test'))
    def q(self):return self.data['topics'][0]['questions'][0]
    def answer(self):return self.q()['answers'][0]
    def test_init_requires_orientation_confirmation(self):
        with self.assertRaises(ContextError):
            self.mutate({'op':'transition','id':'act','to':'closed','metadata':APPROVED})
        self.assertFalse(load(self.path)['orientation']['confirmed'])
    def test_acceptance_and_reopening(self):
        self.setup_question()
        self.assertEqual(derive(self.q()),'Pending')
        self.mutate(op_transition('A1','Partial'))
        self.assertEqual(derive(self.q()),'Partial')
        self.mutate(op_transition('A1','Answered'))
        self.assertEqual(derive(self.q()),'Answered')
        self.assertEqual(self.q()['currentAnswerId'],'A1')
        # Reopening is conversational; no command/state transition.
        self.assertEqual(derive(self.q()),'Answered')
    def test_rejected_retained_and_unanswered(self):
        self.setup_question();self.mutate(op_transition('A1','Rejected'))
        self.assertEqual(derive(self.q()),'Unanswered')
        self.assertEqual(self.answer()['text'],'Initial proposal')
    def test_second_accepted_forbidden_atomic(self):
        self.setup_question();self.mutate(op_transition('A1','Answered'))
        self.mutate(op_add('Q1','answer','A2',text='Alternative',author='Limen',provenance='test'))
        before=self.path.read_bytes()
        with self.assertRaises(ContextError):self.mutate(op_transition('A2','Answered'))
        self.assertEqual(before,self.path.read_bytes())
    def test_absorption_preserves_candidate(self):
        self.setup_question();self.mutate(op_transition('A1','Answered'))
        self.mutate(op_add('Q1','answer','A2',text='More detail',author='Limen',provenance='test'))
        self.mutate(op_transition('A2','Absorbed',into='A1',text='Initial proposal with more detail'))
        self.assertEqual(derive(self.q()),'Answered')
        self.assertEqual(self.q()['answers'][1]['state'],'Absorbed')
        self.assertEqual(self.q()['answers'][1]['absorbedInto'],'A1')
        self.assertEqual(self.answer()['history'][-1]['before'],'Initial proposal')
    def test_invalid_question_requires_sufficiency(self):
        self.setup_question()
        self.answer()['effect']='invalidatesQuestion'
        self.save()
        with self.assertRaises(ContextError):self.mutate(op_transition('A1','Partial'))
        self.mutate(op_transition('A1','Answered'))
        self.assertEqual(derive(self.q()),'InvalidQuestion')
    def test_incongruence_preserves_prior_answer(self):
        self.setup_question();self.mutate(op_transition('A1','Answered'))
        self.mutate(op_transition('A1','Incongruent',text='No hay respuesta aún. Antes: Initial proposal.'))
        self.assertEqual(derive(self.q()),'Incongruent')
        self.assertIn('Initial proposal', [h['before'] for h in self.answer()['history'] if h['field']=='text'])
        self.mutate(op_transition('A1','Incorrect',text='No hay respuesta aún. Se confirmó un error.'))
        self.assertEqual(derive(self.q()),'IncorrectAnswer')
        self.mutate(op_transition('A1','Answered',text='Corrected current response. Before: prior failed.'))
        self.assertEqual(derive(self.q()),'Answered')
    def test_suspicion_does_not_transition(self):
        self.setup_question();self.mutate(op_transition('A1','Answered'))
        baseline=self.path.read_bytes()
        self.assertEqual(self.path.read_bytes(),baseline)
        self.assertEqual(derive(self.q()),'Answered')
    def test_history_comparison_rejects_rewrites(self):
        self.setup_question();self.mutate(op_transition('A1','Answered'))
        old=copy.deepcopy(self.data)
        changed=copy.deepcopy(old); changed['revision']+=1;changed['previousRevision']=old['revision']
        changed['topics'][0]['questions'][0]['answers'][0]['text']='changed without history'
        changed['events'].append({'id':'X','revision':changed['revision'],'type':'fake','targetIds':['A1'],'metadata':AGENT})
        with self.assertRaises(ContextError):validate(changed,old)
    def test_cross_topic_references_and_backlinks(self):
        self.setup_question()
        self.mutate(op_add('T2','question','Q2',text='Related question'))
        self.mutate(op_add('Q2','answer','A2',text='See other question',author='Limen',provenance='test',citations=['Q1','A1']))
        output=subprocess.check_output([sys.executable,str(HERE/'context.py'),'backlinks',str(self.path),'Q1'],text=True)
        self.assertEqual(json.loads(output)[0]['id'],'A2')
        self.assertEqual(len(self.data['topics'][1]['questions'][0]['answers'][0]['citations']),2)
    def test_dangling_citation_and_duplicate_id(self):
        self.setup_question()
        copy_data=copy.deepcopy(self.data);copy_data['topics'][0]['questions'][0]['answers'][0]['citations']=['missing']
        with self.assertRaises(ContextError):validate(copy_data)
        copy_data=copy.deepcopy(self.data);copy_data['topics'][1]['id']='T1'
        with self.assertRaises(ContextError):validate(copy_data)
    def test_move_preserves_id_references(self):
        self.setup_question()
        self.mutate({'op':'move','id':'Q1','to':'T2','metadata':APPROVED})
        self.assertEqual(self.data['topics'][1]['questions'][0]['id'],'Q1')
        self.assertEqual(self.data['topics'][1]['questions'][0]['answers'][0]['id'],'A1')
    def test_move_requires_approval(self):
        self.setup_question();before=self.path.read_bytes()
        with self.assertRaises(ContextError):self.mutate({'op':'move','id':'Q1','to':'T2','metadata':AGENT})
        self.assertEqual(before,self.path.read_bytes())
    def test_revision_staleness_and_dry_run(self):
        self.setup_question();before=self.path.read_bytes()
        op={'op':'edit','id':'Q1','changes':{'text':'Clarified?'},'metadata':AGENT}
        self.mutate(op,dry=True)
        self.assertEqual(before,self.path.read_bytes())
        with self.assertRaises(ContextError):self.mutate(op,expected=0)
        self.assertEqual(before,self.path.read_bytes())
    def test_atomic_batch_failure(self):
        self.setup_question();before=self.path.read_bytes()
        ops=[op_add('T1','question','Q3',text='Okay'),
             op_add('NOPE','question','Q4',text='Wrong parent')]
        with self.assertRaises(ContextError):self.mutate(*ops)
        self.assertEqual(before,self.path.read_bytes())
    def test_partial_consequence_approval_with_dependencies(self):
        self.setup_question()
        self.mutate(op_add('ctx','consequence','C1',proposal='Update summary',originAnswerIds=['A1'],affectedTopicIds=['T2']))
        self.mutate(op_add('ctx','consequence','C2',proposal='Dependent update',originAnswerIds=['A1'],affectedTopicIds=['T1'],dependsOn=['C1']))
        with self.assertRaises(ContextError):self.mutate(op_transition('C2','Approved'))
        self.mutate(op_transition('C1','Approved'))
        self.assertEqual(self.data['pendingConsequences'][1]['state'],'Pending')
        self.mutate(op_transition('C2','Approved'))
        self.assertEqual(self.data['pendingConsequences'][1]['state'],'Approved')
    def test_summary_requires_approval_and_citation(self):
        self.setup_question()
        s=self.data['topics'][0]['summary']['id']
        edit={'op':'edit','id':s,'changes':{'text':'A current understanding','citations':['A1']},'metadata':AGENT}
        with self.assertRaises(ContextError):self.mutate(edit)
        edit['metadata']=APPROVED
        self.mutate(edit)
        self.assertEqual(self.data['topics'][0]['summary']['citations'],['A1'])
    def test_query_outputs_are_compact(self):
        self.setup_question()
        output=subprocess.check_output([sys.executable,str(HERE/'context.py'),'get',str(self.path),'T1'],text=True)
        data=json.loads(output)['value'];self.assertNotIn('questions',data)
        out=subprocess.check_output([sys.executable,str(HERE/'context.py'),'tree',str(self.path)],text=True)
        self.assertEqual(json.loads(out)[0]['questions'][0]['id'],'Q1')
    def test_previous_revision_rejects_disallowed_state_jump(self):
        self.setup_question()
        self.mutate(op_transition('A1','Rejected'))
        old=copy.deepcopy(self.data)
        changed=copy.deepcopy(old)
        changed['revision']+=1
        changed['previousRevision']=old['revision']
        a=changed['topics'][0]['questions'][0]['answers'][0]
        a['history'].append({'field':'state','before':'Rejected','actor':'user',
                             'reason':'forged transition','approval':APPROVED['approval']})
        a['state']='Answered'
        changed['topics'][0]['questions'][0]['currentAnswerId']='A1'
        changed['events'].append({'id':'forged','revision':changed['revision'],
            'type':'transition-answer','targetIds':['A1'],'metadata':APPROVED,'before':{}})
        with self.assertRaisesRegex(ContextError,'prohibited answer transition'):
            validate(changed,old)
    def test_unchanged_orientation_edit_does_not_revoke_confirmation(self):
        self.mutate(op_transition('ori','Confirmed'))
        unchanged=self.data['orientation']['text']
        self.mutate({'op':'edit','id':'ori','changes':{'text':unchanged},'metadata':AGENT})
        self.assertTrue(self.data['orientation']['confirmed'])
        self.assertEqual(self.data['activity']['phase'],'exploring')
    def test_summary_citation_rewrite_requires_preserved_history(self):
        self.setup_question()
        old=copy.deepcopy(self.data)
        changed=copy.deepcopy(old)
        changed['revision']+=1
        changed['previousRevision']=old['revision']
        changed['topics'][0]['summary']['citations']=['A1']
        changed['events'].append({'id':'fake-summary','revision':changed['revision'],
            'type':'edit-summary','targetIds':['T1-summary'],'metadata':APPROVED,'before':{}})
        with self.assertRaisesRegex(ContextError,'prior citations'):
            validate(changed,old)
    def test_disallowed_terminal_transition(self):
        self.setup_question();self.mutate(op_transition('A1','Rejected'))
        with self.assertRaises(ContextError):self.mutate(op_transition('A1','Answered'))

if __name__=='__main__': unittest.main(verbosity=2)
