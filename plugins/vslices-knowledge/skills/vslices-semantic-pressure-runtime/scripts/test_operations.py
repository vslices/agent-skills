"""Focused tests for deterministic Runtime operation availability."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from context import query_operations, run_mutation, classify_operation_error
from context_model import load, ContextError
from runtime_test_support import fixture, AGENT, APPROVED

HERE = Path(__file__).resolve().parent

def mutate(path, *ops):
    run_mutation(path, ops, load(path)['revision'], False)

def transition(ident, target, meta=APPROVED, **extra):
    return {'op':'transition','id':ident,'to':target,'metadata':meta,**extra}

class OperationsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)/'context.json'
        self.path.write_text(json.dumps(fixture()),encoding='utf-8')
        mutate(self.path, transition('ori','Confirmed'))
        mutate(self.path, {'op':'add','parent':'ctx','value':{'type':'topic','id':'T','title':'Topic'},'metadata':AGENT})
        mutate(self.path, {'op':'add','parent':'T','value':{'type':'question','id':'Q','text':'Question?'},'metadata':AGENT})
        mutate(self.path, {'op':'add','parent':'Q','value':{'type':'answer','id':'A','text':'Proposal',
            'author':'Limen','provenance':'test'},'metadata':AGENT})

    def tearDown(self):
        self.temp.cleanup()

    def operations(self, entity=None):
        return query_operations(load(self.path), entity)['operations']

    def test_query_does_not_change_bytes_or_revision(self):
        before = self.path.read_bytes()
        result = query_operations(load(self.path), 'A')
        self.assertEqual(result['revision'], load(self.path)['revision'])
        self.assertEqual(before, self.path.read_bytes())

    def test_cli_query_is_compact_and_scoped(self):
        result = subprocess.check_output([sys.executable,str(HERE/'context.py'),
            'operations',str(self.path),'A','--operation','transition:Answered'],text=True)
        parsed = json.loads(result)
        self.assertEqual(parsed['entityId'],'A')
        self.assertEqual(parsed['operations'][0]['status'],'conditional')
        self.assertEqual(parsed['operations'][0]['authorization'],'human_approval')

    def test_arguments_reuse_against_real_mutation_contract(self):
        row = next(x for x in self.operations('A') if x['operation']=='transition:Answered')
        args = dict(row['arguments'])
        self.assertEqual(args, {'op':'transition','id':'A','to':'Answered'})
        args['metadata'] = APPROVED
        run_mutation(self.path,[args],load(self.path)['revision'],False)
        self.assertEqual(load(self.path)['topics'][0]['questions'][0]['answers'][0]['state'],'Answered')

    def test_pending_and_allowed_values_are_explicit(self):
        row = next(x for x in self.operations('A') if x['operation']=='transition:Answered')
        self.assertEqual(row['missing'],['metadata.actor','metadata.reason','metadata.approval'])
        to = next(p for p in row['parameters'] if p['path']=='to')
        self.assertEqual(to['allowedValues'],['Absorbed','Answered','Partial','Rejected'])

    def test_approval_is_not_an_argument_value(self):
        row = next(x for x in self.operations('A') if x['operation']=='transition:Answered')
        self.assertNotIn('metadata',row['arguments'])
        self.assertEqual(row['authorization'],'human_approval')

    def test_parameter_contract_is_explicit_and_not_inferred_from_probe(self):
        row=next(x for x in self.operations('A') if x['operation']=='transition:Answered')
        by_path={p['path']:p for p in row['parameters']}
        self.assertEqual(by_path['to']['type'],'string')
        self.assertIn('Answered',by_path['to']['allowedValues'])
        self.assertEqual(by_path['metadata.approval']['when'],'human approval')
        self.assertIn('metadata.approval.by',by_path)

    def test_transition_probe_text_is_not_reusable(self):
        # Move the answer into an accepted state, then inspect an Incongruent transition.
        mutate(self.path,transition('A','Answered'))
        row=next(x for x in self.operations('A') if x['operation']=='transition:Incongruent')
        self.assertNotIn('text',row['arguments'])
        self.assertIn('text',row['missing'])

    def test_query_filter_limits_candidate_generation(self):
        result=query_operations(load(self.path),'T',operation='add:question')
        self.assertEqual([x['operation'] for x in result['operations']],['add:question'])
        moves=query_operations(load(self.path),'T',operation='move',destination='T')
        self.assertEqual(moves['operations'],[])

    def test_move_candidates_match_individual_queries_across_entities(self):
        mutate(self.path,{'op':'add','parent':'ctx','value':{'type':'topic','id':'T2','title':'Second'},'metadata':AGENT})
        mutate(self.path,{'op':'add','parent':'T2','value':{'type':'question','id':'Q2','text':'Another?'},'metadata':AGENT})
        data=load(self.path)
        global_rows=query_operations(data,operation='move')['operations']
        global_pairs={(row['entityId'],row['arguments']['to']) for row in global_rows}
        individual_pairs=set()
        for ident in ('T','T2','Q','Q2'):
            individual_pairs.update((row['entityId'],row['arguments']['to']) for row in
                query_operations(data,ident,operation='move')['operations'])
        self.assertEqual(global_pairs,individual_pairs)
        filtered=query_operations(data,operation='move',destination='T2')['operations']
        self.assertTrue(all(row['arguments']['to']=='T2' for row in filtered))

    def test_absorption_contract_exposes_receiver_ids_or_empty_set(self):
        row=next(x for x in self.operations('A') if x['operation']=='transition:Absorbed')
        into=next(p for p in row['parameters'] if p['path']=='into')
        self.assertEqual(into['allowedValues'],[])
        mutate(self.path,transition('A','Answered'))
        mutate(self.path,{'op':'add','parent':'Q','value':{'type':'answer','id':'B','text':'Alternative',
            'author':'Limen','provenance':'test'},'metadata':AGENT})
        row=next(x for x in self.operations('B') if x['operation']=='transition:Absorbed')
        into=next(p for p in row['parameters'] if p['path']=='into')
        self.assertEqual(into['allowedValues'],['A'])
        self.assertEqual(row['arguments']['into'],'A')
        self.assertNotIn('text',row['arguments'])
        args={**row['arguments'],'text':'Proposal integrated into accepted answer.',
              'metadata':APPROVED}
        result=run_mutation(self.path,[args],load(self.path)['revision'],False)
        self.assertTrue(result['persisted'])

    def test_error_classification_ignores_communicative_text(self):
        first=classify_operation_error(ContextError('requires approval',code='authorization_required',
            requirements=['metadata.approval'],authorization='human_approval'))
        second=classify_operation_error(ContextError('different wording',code='authorization_required',
            requirements=['metadata.approval'],authorization='human_approval'))
        self.assertEqual(first,second)

    def test_cli_mutation_error_exposes_structured_authorization(self):
        input_path=self.path.parent/'input.json'
        input_path.write_text(json.dumps({'metadata':AGENT}))
        completed=subprocess.run([sys.executable,str(HERE/'context.py'),'transition',str(self.path),'A',
            '--to','Answered','--input',str(input_path),'--expected-revision',str(load(self.path)['revision'])],
            capture_output=True,text=True)
        result=json.loads(completed.stdout)
        self.assertNotEqual(completed.returncode,0)
        self.assertEqual(result['code'],'authorization_required')
        self.assertEqual(result['authorization'],'human_approval')
        self.assertEqual(result['requirements'],['metadata.approval'])

    def test_get_projections_preserve_full_recovery_and_revision(self):
        before = self.path.read_bytes()
        outputs = {}
        for level in ('compact','operational','full'):
            outputs[level] = json.loads(subprocess.check_output([sys.executable,str(HERE/'context.py'),
                'get',str(self.path),'Q','--projection',level],text=True))
        self.assertEqual(before,self.path.read_bytes())
        self.assertNotIn('answers',outputs['compact']['value'])
        self.assertIn('operations',outputs['operational'])
        self.assertIn('answers',outputs['full']['value'])
        self.assertEqual(outputs['full']['value']['id'],'Q')

    def test_operations_compact_keeps_state_status_and_revision(self):
        compact = json.loads(subprocess.check_output([sys.executable,str(HERE/'context.py'),
            'operations',str(self.path),'A','--projection','compact'],text=True))
        operational = json.loads(subprocess.check_output([sys.executable,str(HERE/'context.py'),
            'operations',str(self.path),'A','--projection','operational'],text=True))
        self.assertEqual(compact['revision'],operational['revision'])
        self.assertIn('status',compact['operations'][0])
        self.assertNotIn('arguments',compact['operations'][0])
        self.assertIn('authorization',compact['operations'][0])
        self.assertIn('arguments',operational['operations'][0])

    def test_mutation_compact_full_and_dry_run_are_distinct(self):
        op = {'op':'edit','id':'Q','changes':{'text':'Changed?'},'metadata':AGENT}
        before = self.path.read_bytes()
        dry = run_mutation(self.path,[op],load(self.path)['revision'],True,'compact')
        self.assertFalse(dry['persisted'])
        self.assertEqual(before,self.path.read_bytes())
        full = run_mutation(self.path,[op],load(self.path)['revision'],False,'full')
        self.assertTrue(full['persisted'])
        self.assertIn('context',full)
        self.assertEqual(full['context']['topics'][0]['questions'][0]['text'],'Changed?')

    def test_query_and_execution_share_transition_rules(self):
        row = next(x for x in self.operations('A') if x['operation']=='transition:Answered')
        self.assertEqual(row['status'],'conditional')
        with self.assertRaisesRegex(ValueError,'requires approval'):
            mutate(self.path, transition('A','Answered',AGENT))
        mutate(self.path, transition('A','Answered',APPROVED))
        self.assertNotIn('transition:Rejected', [x['operation'] for x in self.operations('A')])

    def test_absorption_reports_prerequisite_and_accepted_answer(self):
        row = next(x for x in self.operations('A') if x['operation']=='transition:Absorbed')
        self.assertEqual(row['status'],'conditional')
        self.assertTrue(any(isinstance(requirement,dict) and requirement.get('code')=='accepted_answer_required' for requirement in row['requirements']))
        self.assertNotIn('Probe',json.dumps(row['arguments']))
        self.assertNotIn('(probe)',json.dumps(row['arguments']))

    def test_illegal_transition_stays_illegal(self):
        mutate(self.path, transition('A','Rejected'))
        self.assertNotIn('transition:Answered',[x['operation'] for x in self.operations('A')])
        with self.assertRaisesRegex(ValueError,'illegal answer transition'):
            mutate(self.path, transition('A','Answered'))

    def test_consequence_dependencies_and_approval_are_reported(self):
        mutate(self.path, {'op':'add','parent':'ctx','value':{'type':'consequence','id':'C1',
            'proposal':'first','originAnswerIds':['A']},'metadata':AGENT})
        mutate(self.path, {'op':'add','parent':'ctx','value':{'type':'consequence','id':'C2',
            'proposal':'second','originAnswerIds':['A'],'dependsOn':['C1']},'metadata':AGENT})
        row = next(x for x in self.operations('C2') if x['operation']=='transition:Approved')
        self.assertEqual(row['status'],'conditional')
        self.assertEqual(row['authorization'],'human_approval')
        self.assertIn('metadata.approval',row['missing'])
        self.assertTrue(any(isinstance(r,dict) and r.get('code')=='dependencies_pending' for r in row['requirements']))

    def test_stale_revision_is_still_rejected_after_query(self):
        before = load(self.path)['revision']
        query_operations(load(self.path))
        mutate(self.path, {'op':'edit','id':'Q','changes':{'text':'Updated?'},'metadata':AGENT})
        with self.assertRaisesRegex(ValueError,'stale revision'):
            run_mutation(self.path,[{'op':'edit','id':'Q','changes':{'text':'Stale?'},'metadata':AGENT}],before,False)

if __name__ == '__main__':
    unittest.main(verbosity=2)
