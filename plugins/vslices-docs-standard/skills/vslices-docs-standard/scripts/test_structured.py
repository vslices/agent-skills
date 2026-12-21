"""Regression: exact structured evidence, stable IDs and independent tags."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, answer_fragments, set_tags
from persistence import save, load, validate
from provenance import cite_json
from validation import validate_scope
from editing import apply_operations, EditError
from projection import project_files


class StructuredTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.registry = self.root/'targets.json'
        target(self.registry,'create','sample')
        register(self.registry,'register','doc','document','sample','behavior')
        self.value = {'id':'source-id','empty':[],'unknown':None,
                      'exact':[True,1,1.0,{'sources':['not documentary citations']}],
                      'text':'backticks ``` and Unicode: información'}
        self.source = {'record':self.value}
        self.ref = cite_json('json','source',self.source,'/record')
        self.snapshots = [('source',self.source)]
        self.plan = start_document(self.registry,'doc','Documentar ejemplo')
        self.fragment = {'text':'Exact record','sources':[self.ref],
                         'structured':{'format':'json-excerpts-v1','entries':[
                             {'sourceIndex':0,'value':deepcopy(self.value)}]}}
        self.path = self.root/'doc.json'

    def authored(self):
        return answer_fragments(self.plan,None,[self.fragment],snapshots=self.snapshots)

    def test_roundtrip_and_tags(self):
        first = save(self.path,set_tags(self.authored(),['space','custom topic']))
        self.assertEqual(load(self.path),first)
        self.assertEqual(first['rootAnswer']['fragments'][0]['structured'],self.fragment['structured'])
        candidate = apply_operations(first,[{'op':'set-tags','tags':['feature','capability'],'reason':'classification'}])
        updated = save(self.path,candidate,previous=first)
        self.assertEqual(updated['revision'],2)
        for key in ('artifact','rootId','rootAnswer','questions','references'):
            self.assertEqual(updated[key],first[key])
        cleared = save(self.path,apply_operations(updated,[{'op':'set-tags','tags':[],'reason':'clear'}]),previous=updated)
        self.assertNotIn('tags',cleared)
        self.assertEqual(cleared['revision'],3)
        self.assertEqual(save(self.path,set_tags(cleared,[]),previous=cleared),cleared)
        for tags in [['space','space'],[' space'],[''],[1]]:
            with self.assertRaises(ValueError): set_tags(first,tags)

    def test_reject_altered_and_missing_snapshot(self):
        bad=deepcopy(self.fragment)
        bad['structured']['entries'][0]['value']['exact'][0]=1
        with self.assertRaisesRegex(ValueError,'structured-value-mismatch'):
            answer_fragments(self.plan,None,[bad],snapshots=self.snapshots)
        with self.assertRaises(ValueError):
            answer_fragments(self.plan,None,[self.fragment])
        valid=save(self.path,self.authored())
        altered=deepcopy(valid)
        altered['rootAnswer']['fragments'][0]['structured']=bad['structured']
        report=validate_scope(json.loads(self.registry.read_text()),{'doc':altered},snapshots=self.snapshots)
        self.assertEqual(report['status'],'invalid')
        self.assertTrue(any(x['code']=='structured-value-mismatch' for x in report['diagnostics']))
        self.assertEqual(validate_scope(json.loads(self.registry.read_text()),{'doc':valid})['status'],'unverified')
        for index in (True,-1,1):
            invalid=deepcopy(valid)
            invalid['rootAnswer']['fragments'][0]['structured']['entries'][0]['sourceIndex']=index
            with self.assertRaises(ValueError): validate(invalid)

    def test_revise_and_remove_structured(self):
        first=save(self.path,self.authored())
        fragment=first['rootAnswer']['fragments'][0]
        revised={'record':{**self.value,'empty':['now known']}}
        new_ref=cite_json('json','source',revised,'/record')
        new_block={'format':'json-excerpts-v1','entries':[{'sourceIndex':0,'value':revised['record']}]}
        op={'op':'update','kind':'fragment','id':fragment['id'],
            'data':{'sources':[new_ref],'structured':new_block}}
        with self.assertRaises(EditError): apply_operations(first,[op],snapshots=self.snapshots)
        second=save(self.path,apply_operations(first,[op],snapshots=[('source',revised)]),previous=first)
        self.assertEqual(second['rootAnswer']['id'],first['rootAnswer']['id'])
        self.assertEqual(second['rootAnswer']['fragments'][0]['id'],fragment['id'])
        self.assertEqual(second['rootAnswer']['fragments'][0]['structured'],new_block)
        op['data']['structured']=None
        third=apply_operations(second,[op],snapshots=[('source',revised)])
        self.assertNotIn('structured',third['rootAnswer']['fragments'][0])

    def test_projection(self):
        first=save(self.path,set_tags(self.authored(),['space','custom topic']))
        views=self.root/'views'
        project_files(self.registry,views,[(self.path,'doc.md')],snapshots=self.snapshots)
        rendered=(views/'doc.md').read_text()
        self.assertIn('  tags:\n    - "space"',rendered)
        self.assertIn('Contenido estructurado',rendered)
        self.assertIn('"empty": []',rendered)
        self.assertIn('información',rendered)
        self.assertEqual(load(self.path),first)


if __name__=='__main__':
    unittest.main()
