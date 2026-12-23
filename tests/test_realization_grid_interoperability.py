"""DI-07/08: actual model CLI, documentary writer, independent reader process."""
from copy import deepcopy
import json
from pathlib import Path
from skill_location import resolve_skill
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
def scripts(name):
    return resolve_skill(name)/'scripts'
sys.path.insert(0,str(scripts('vslices-docs-standard')))
from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, answer_fragments, add_question, limit, set_tags
from realization_grids import document_grid, grid_operations, prepare_grid
from composition import add_reference, node_reference
from provenance import cite_json, resolve_json, _digest
from persistence import save, load
from editing import edit_file
from validation import validate_scope

SRM=scripts('vslices-system-realizations-modeling')
KR=scripts('vslices-knowledge-reader')
META={'actor':'fixture','reason':'test model','approval':{'by':'fixture','reference':'test-only decision'}}

def call(script,*args):
    proc=subprocess.run([sys.executable,str(script),*map(str,args)],capture_output=True,text=True)
    if proc.returncode:
        raise AssertionError(proc.stdout+proc.stderr)
    return json.loads(proc.stdout)

class GridContinuity(unittest.TestCase):
    def test_roundtrip_revision_and_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            root=base/'docs'
            root.mkdir()
            source=base/'context.json'
            initial=call(SRM/'context.py','init',source,'--orientation','Payment application')
            ops=[]
            for ident,kind,value in [
                ('s','space',{'name':'Applicant','meaning':'Person eligible to apply','parts':[]}),
                ('p','point',{'name':'Internal applicant','characteristics':['eligible']}),
                ('f','feature',{'name':'Apply','inputs':['Applicant'],'outputs':[],'conditions':['Internal only']}),
                ('c','capability',{'name':'Persist application','need':'Retain submitted request','operations':['save'],'guarantees':['durability required']}),
                ('k','contract',{'name':'Save','conditions':['authorized']}),
                ('condition','condition',{'name':'Authorized','meaning':'Internal applicants only'}),
                ('r1','relation',{'from':'s','to':'p','predicate':'admits','justification':'fixture'}),
                ('r2','relation',{'from':'f','to':'c','predicate':'requires','justification':'fixture'}),
                ('r3','relation',{'from':'c','to':'k','predicate':'has-contract','justification':'fixture'}),
                ('r4','relation',{'from':'f','to':'s','predicate':'accepts','justification':'fixture'}),
                ('r5','relation',{'from':'f','to':'condition','predicate':'requires-condition','justification':'fixture'})]:
                ops.extend([{'op':'add','parent':initial['id'],'metadata':META,
                             'value':{'type':'element','id':ident,'kind':kind}},
                            {'op':'add','parent':ident,'metadata':META,
                             'value':{'type':'interpretation','id':ident+'i','author':'fixture','value':value}},
                            {'op':'transition','id':ident+'i','to':'Partial' if ident=='s' else 'Defined','metadata':META}])
            ops.append({'op':'add','parent':'s','metadata':META,'value':{'type':'interpretation',
                        'id':'proposal','author':'fixture','value':{'name':'Alternative applicant'}}})
            ops.append({'op':'add','parent':initial['id'],'metadata':META,'value':{'type':'question',
                        'id':'q1','text':'External applicants not yet examined','elementIds':['s']}})
            operation_file=base/'operations.json'
            def mutate(operations,rev):
                operation_file.write_text(json.dumps({'operations':operations}))
                return call(SRM/'context.py','apply',source,'--input',operation_file,'--expected-revision',rev)
            mutate(ops,0)
            model=json.loads(source.read_text())
            locator='model/context.json'
            exports={x:call(SRM/'grids.py',source,x,'--locator',locator) for x in ('s','f','c')}
            # Independent expected related element sets, not only exporter equality.
            expected={'s':{'s','p','r1','f','r4'},'f':{'f','s','c','condition','r2','r4','r5'},
                      'c':{'c','f','k','r2','r3'}}
            for key,export in exports.items():
                self.assertEqual({e['value']['id'] for e in export['structured']['entries']
                                  if 'interpretations' in e['value']},expected[key])
                for e in export['structured']['entries']:
                    self.assertEqual(_digest(e['value']),_digest(resolve_json(export['sources'][e['sourceIndex']],model)))
            registry=root/'registry.json'
            target(registry,'create','payments')
            target(registry,'create','other')
            snapshot=[(locator,model)]
            source_ref=cite_json('system-realizations-modeling',locator,model,'/openQuestions/0/text')
            annex={'text':'External applicants not yet examined','sources':[source_ref]}
            documents={}
            for ident,kind in [('s','space'),('f','feature'),('c','capability')]:
                register(registry,'register','doc-'+ident,'document','payments','behavior')
                doc=set_tags(start_document(registry,'doc-'+ident,'Payment application'),['payment'])
                doc=document_grid(doc,None,exports[ident],snapshots=snapshot,annex=[annex] if ident=='s' else [])
                self.assertEqual(doc['tags'],['payment',kind])
                if ident=='s':
                    doc=limit(doc,None,'partial',annex['text'],annex['sources'],snapshots=snapshot)
                documents[ident]=doc
            # Separate documentary relationship; model relations also survive within grid.
            documents['f']=add_reference(documents['f'],node_reference(documents['f']),documents['c'],
                                         node_reference(documents['c']),'requires','Feature requires persistence',
                                         [exports['f']['sources'][0]],snapshots=snapshot)
            register(registry,'register','ordinary','document','other','context')
            ordinary=set_tags(start_document(registry,'ordinary','Other topic'),['space'])
            plain=deepcopy(exports['s'])
            del plain['structured']['profile']
            ordinary=answer_fragments(ordinary,None,[plain],snapshots=snapshot)
            with self.assertRaisesRegex(ValueError,'declared-realization-grid-required'):
                prepare_grid(plain,snapshot)
            for key,doc in documents.items():
                documents[key]=save(root/('doc-'+key+'.json'),doc)
            ordinary=save(root/'ordinary.json',ordinary)
            files={str(root/('doc-'+k+'.json')):doc for k,doc in documents.items()}
            files[str(root/'ordinary.json')]=ordinary
            self.assertEqual(validate_scope(json.loads(registry.read_text()),files,snapshots=snapshot,complete=True)['status'],'valid')
            ids={key:doc['rootAnswer']['fragments'][0]['id'] for key,doc in documents.items()}
            target_id=documents['s']['artifact']['targetId']
            def read(mode,*args,expect=None,fail=None,stats=False):
                cmd=[sys.executable,str(KR/'reader.py'),'--registry',str(registry),'--root',str(root),'--mode',mode,'--complete']
                if expect: cmd+=['--expect-snapshot',expect]
                result=subprocess.run(cmd+list(args),capture_output=True,text=True)
                data=json.loads(result.stdout)
                if fail:
                    self.assertNotEqual(result.returncode,0)
                    self.assertIn(fail,data['error'])
                    return data
                self.assertEqual(result.returncode,0,result.stdout+result.stderr)
                self.assertEqual(data['diagnostics'],[])
                cache=data.pop('cache')
                return (data,cache) if stats else data
            # Source is outside the reader's scope, and temporarily absent.
            source.rename(base/'hidden.json')
            def canonical():
                return {str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*')
                        if p.is_file() and '.knowledge-reader' not in p.relative_to(root).parts}
            before=canonical()
            queries=[['list-tags'],['tag-artifacts','--tag','space'],['tag-artifacts','--tag','space','--tag','payment',
                    '--target-id',target_id,'--perspective','behavior'],
                     ['find-grids','--tag','space'],['find-grids','--context-id',model['contextId'],'--element-id','f'],
                     *[['get-grid','doc-'+key,ids[key]] for key in ('s','f','c')]]
            baseline=[read('native',*q) for q in queries]
            digest=baseline[0]['snapshot']
            for mode in ('auto','cached'):
                self.assertEqual([read(mode,*q,expect=digest) for q in queries],baseline)
            self.assertEqual(canonical(),before)
            results=[r['result'] for r in baseline]
            self.assertEqual({t['tag']:t['instances'] for t in results[0]['tags']},
                             {'space':2,'feature':1,'capability':1,'payment':3})
            self.assertEqual(results[1]['total'],2)
            self.assertEqual([r['artifactId'] for r in results[2]['matches']],['doc-s'])
            self.assertEqual([r['artifactId'] for r in results[3]['matches']],['doc-s'])
            self.assertEqual(results[4]['matches'][0]['elementId'],'f')
            for key,result in zip(('s','f','c'),results[5:]):
                self.assertEqual(result['grid']['kind'],{'s':'space','f':'feature','c':'capability'}[key])
                self.assertEqual(result['grid']['sourceRevision'],1)
                self.assertEqual(result['fragment']['structured'],exports[key]['structured'])
                self.assertEqual(result['fragment']['sources'],exports[key]['sources'])
                self.assertEqual(result['fragment']['id'],ids[key])
            self.assertEqual(results[5]['grid']['state'],'Partial')
            self.assertEqual(results[5]['annexFragments'][0]['text'],annex['text'])
            self.assertEqual(results[5]['questionPath'][0]['limitation']['status'],'partial')
            self.assertEqual(results[6]['references'][0]['to']['artifactId'],'doc-c')
            _,stats=read('cached','list-tags',stats=True)
            self.assertEqual(stats['reads'],0)
            self.assertLessEqual(stats['payloads'],1) # registry only
            self.assertEqual(read('native','get-grid','ordinary',ordinary['rootAnswer']['fragments'][0]['id'])['result']['status'],'not-found')
            # A source revision alone cannot rewrite documentary knowledge.
            (base/'hidden.json').rename(source)
            mutate([{'op':'transition','id':'si','to':'Defined','value':{'name':'Applicant','parts':['Identity'],
                     'meaning':'Internal applicant'},'metadata':META}],1)
            revised=json.loads(source.read_text())
            self.assertEqual(read('native','get-grid','doc-s',ids['s'],expect=digest),baseline[5])
            export=call(SRM/'grids.py',source,'s','--locator',locator)
            path=root/'doc-s.json'
            old=load(path)
            with self.assertRaises(ValueError):
                grid_operations(old,None,export,snapshots=snapshot)
            operations=grid_operations(old,None,export,snapshots=[(locator,revised)])
            all_paths=list(root.glob('doc-*.json'))+[root/'ordinary.json']
            snapshots=[(locator,model),(locator,revised)]
            preview=edit_file(registry,path,all_paths,operations,snapshots=snapshots,complete=True)
            edit_file(registry,path,all_paths,operations,snapshots=snapshots,complete=True,
                      apply=True,expected=preview['baseSha256'])
            new=load(path)
            self.assertEqual(new['revision'],old['revision']+1)
            self.assertEqual(new['rootAnswer']['id'],old['rootAnswer']['id'])
            self.assertEqual(new['rootAnswer']['fragments'][0]['id'],ids['s'])
            self.assertEqual(new['rootAnswer']['fragments'][1:],old['rootAnswer']['fragments'][1:])
            self.assertEqual(new['rootLimitation'],old['rootLimitation'])
            self.assertEqual(new['tags'],old['tags'])
            read('cached','get-grid','doc-s',ids['s'],fail='cache-observation-missing')
            read('native','get-grid','doc-s',ids['s'],expect=digest,fail='snapshot-changed')
            after=read('native','get-grid','doc-s',ids['s'])
            self.assertNotEqual(after['snapshot'],digest)
            self.assertEqual(after['result']['grid']['sourceRevision'],2)
            self.assertEqual(after['result']['grid']['state'],'Defined')
            self.assertEqual(after['result']['fragment']['structured'],export['structured'])
            revised_before=canonical()
            for mode in ('auto','cached'):
                self.assertEqual(read(mode,'get-grid','doc-s',ids['s'],expect=after['snapshot']),after)
            self.assertEqual(canonical(),revised_before)
            # Updating the grid leaves the old evidence and other documents untouched.
            self.assertEqual(load(root/'doc-f.json'),documents['f'])
            self.assertEqual(load(root/'doc-c.json'),documents['c'])
            self.assertEqual(new['rootAnswer']['fragments'][1]['sources'][0]['revision'],1)

if __name__=='__main__':unittest.main()
