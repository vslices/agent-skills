"""Focused tests for deterministic Runtime operation availability."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from context import query_operations, run_mutation
from context_model import load

HERE = Path(__file__).resolve().parent
AGENT = {'actor':'Limen','reason':'test proposal'}
APPROVED = {'actor':'user','reason':'explicit test decision',
            'approval':{'by':'user','reference':'test:decision'}}

def fixture():
    return {'schemaVersion':'1.0.0','id':'ctx','contextId':'ctx','revision':0,
        'previousRevision':None,'activity':{'id':'act','phase':'awaitingOrientation'},
        'orientation':{'id':'ori','text':'Explore','confirmed':False,'history':[]},
        'topics':[],'pendingConsequences':[],'events':[],'sources':[]}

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
        to = next(p for p in row['parameters'] if p['name']=='to')
        self.assertEqual(to['allowedValues'],['Absorbed','Answered','Partial','Rejected'])

    def test_approval_is_not_an_argument_value(self):
        row = next(x for x in self.operations('A') if x['operation']=='transition:Answered')
        self.assertNotIn('metadata',row['arguments'])
        self.assertEqual(row['authorization'],'human_approval')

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
        self.assertTrue(any('accepted answer' in requirement for requirement in row['requirements']))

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
        self.assertIn('approval',row['requirements'][0])

    def test_stale_revision_is_still_rejected_after_query(self):
        before = load(self.path)['revision']
        query_operations(load(self.path))
        mutate(self.path, {'op':'edit','id':'Q','changes':{'text':'Updated?'},'metadata':AGENT})
        with self.assertRaisesRegex(ValueError,'stale revision'):
            run_mutation(self.path,[{'op':'edit','id':'Q','changes':{'text':'Stale?'},'metadata':AGENT}],before,False)

if __name__ == '__main__':
    unittest.main(verbosity=2)
