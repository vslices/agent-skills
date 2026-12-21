import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from context import mutate
from grids import grid
from external_provenance import resolve_json

HERE = Path(__file__).resolve().parent
META = {'actor':'test','reason':'fixture','approval':{'by':'test','reference':'fixture'}}

class GridTests(unittest.TestCase):
    def test_exact_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'context.json'
            subprocess.run([sys.executable, str(HERE/'context.py'), 'init', str(p),
                            '--orientation','Fixture'], check=True, capture_output=True)
            initial = json.loads(p.read_text())
            ops = []
            for ident, kind, value in [
                ('s','space',{'name':'Applicant','parts':[]}),
                ('p','point',{'name':'Internal applicant','characteristics':['eligible']}),
                ('f','feature',{'name':'Apply','inputs':['Applicant'],'outputs':[]}),
                ('c','capability',{'name':'Store','operations':['save'],'guarantees':['durability required']}),
                ('k','contract',{'name':'Save','conditions':['authorized']}),
                ('r1','relation',{'from':'s','to':'p','predicate':'admits','justification':'fixture'}),
                ('r2','relation',{'from':'f','to':'c','predicate':'requires','justification':'fixture'}),
                ('r3','relation',{'from':'c','to':'k','predicate':'has-contract','justification':'fixture'})]:
                ops += [{'op':'add','parent':initial['id'],'metadata':META,
                         'value':{'type':'element','id':ident,'kind':kind}},
                        {'op':'add','parent':ident,'metadata':META,
                         'value':{'type':'interpretation','id':ident+'i','author':'test','value':value}},
                        {'op':'transition','id':ident+'i','to':'Partial' if ident=='s' else 'Defined','metadata':META}]
            ops.append({'op':'add','parent':'s','metadata':META,'value':
                        {'type':'interpretation','id':'proposal','author':'test','value':{'name':'Other'}}})
            mutate(p,ops,0)
            snapshot=json.loads(p.read_text())
            before=p.read_bytes()
            expected={'s':{'s','p','r1'},'f':{'f','c','r2'},'c':{'c','f','k','r2','r3'}}
            for ident, ids in expected.items():
                result=grid(snapshot,ident,'context.json')
                entries=result['structured']['entries']
                self.assertEqual(entries[0]['value']['id'],ident)
                for entry in entries:
                    self.assertEqual(entry['value'],resolve_json(result['sources'][entry['sourceIndex']],snapshot))
                self.assertEqual({e['value']['id'] for e in entries if 'interpretations' in e['value']},ids)
                self.assertTrue(all(r['revision']==1 for r in result['sources']))
            space=grid(snapshot,'s','context.json')['structured']['entries'][0]['value']
            self.assertEqual(space['interpretations'][0]['value']['parts'],[])
            self.assertNotIn('limits',space['interpretations'][0]['value'])
            self.assertEqual(space['interpretations'][1]['state'],'Pending')
            self.assertEqual(p.read_bytes(),before)
            with self.assertRaises(ValueError): grid(snapshot,'p','context.json')
            with self.assertRaises(ValueError): grid(snapshot,'missing','context.json')

if __name__=='__main__':
    unittest.main()
