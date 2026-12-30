"""Deterministic composition test across diagnosis, evidence, query and mutation."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from context import query_operations, run_mutation
from diagnose_context import diagnose
from context_model import load, ContextError
from runtime_test_support import fixture, op_add, op_transition, AGENT, APPROVED

HERE=Path(__file__).resolve().parent

class RuntimeIntegrationTests(unittest.TestCase):
    def test_diagnose_recover_query_authorize_mutate(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'context.json';path.write_text(json.dumps(fixture()))
            for op in (op_transition('ori','Confirmed'),op_add('ctx','topic','T',title='Topic'),
                       op_add('T','question','Q',text='Question?'),
                       op_add('Q','answer','A',text='Proposal',author='Limen',provenance='fixture')):
                run_mutation(path,[op],load(path)['revision'],False)
            run_mutation(path,[op_transition('A','Answered')],load(path)['revision'],False)
            previous=load(path)
            run_mutation(path,[{'op':'edit','id':'A','changes':{'text':'Revised proposal'},'metadata':APPROVED}],previous['revision'],False)
            current=load(path);snapshot=copy.deepcopy(current)
            report=diagnose(current,previous,scope='incremental',context_file=path,result_projection='operational')
            self.assertEqual(current,snapshot)
            evidence=next(e for e in report['evidenceRequests'] if e['entityId']=='A')
            cli=[sys.executable,str(HERE/'context.py'),'get',
                evidence['arguments']['file'],evidence['arguments']['id'],'--projection',
                evidence['arguments']['--projection']]
            read=json.loads(subprocess.check_output(cli,text=True))
            self.assertEqual(read['value']['id'],'A')
            self.assertNotIn('operations',read)
            row=next(o for o in query_operations(current,'A',operation='transition:Answered')['operations'])
            args={**row['arguments'],'metadata':APPROVED}
            before=current['revision']
            dry=run_mutation(path,[args],before,True,'compact')
            self.assertFalse(dry['persisted']);self.assertEqual(load(path)['revision'],before)
            with self.assertRaisesRegex(ContextError,'approval'):
                run_mutation(path,[{**row['arguments'],'metadata':AGENT}],before,False)
            result=run_mutation(path,[args],before,False,'compact')
            self.assertTrue(result['persisted']);self.assertEqual(result['revision'],before+1)
            self.assertEqual(load(path)['topics'][0]['questions'][0]['answers'][0]['state'],'Answered')
            with self.assertRaisesRegex(ContextError,'stale revision'):
                run_mutation(path,[args],before,False)

if __name__=='__main__': unittest.main(verbosity=2)
