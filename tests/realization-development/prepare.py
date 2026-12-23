"""Prepare a synthetic realization solely through actual SRM/DS/KR contracts."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from skill_location import resolve_skill
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
def scripts(name):
    return resolve_skill(name)/'scripts'
sys.path.insert(0,str(scripts('vslices-docs-standard')))
from artifacts import operate as register
from targets import operate as target
from interrogation import start_document
from realization_grids import document_grid
from persistence import save
from provenance import resolve_json, _digest

def run(script,*args):
    p=subprocess.run([sys.executable,str(script),*map(str,args)],capture_output=True,text=True)
    if p.returncode: raise RuntimeError(p.stdout+p.stderr)
    return json.loads(p.stdout)

def main(output, revision_output=None):
    with tempfile.TemporaryDirectory() as directory:
        base=Path(directory)
        docs=base/'docs'; docs.mkdir()
        source=base/'model.json'
        srm=scripts('vslices-system-realizations-modeling')
        kr=scripts('vslices-knowledge-reader')
        initial=run(srm/'context.py','init',source,'--orientation','Assess a quantity against observed availability')
        metadata={'actor':'fixture','reason':'explicit synthetic requirements','approval':{'by':'fixture','reference':'test only'}}
        specs=[
            ('units','space',{'name':'RequestedUnits','meaning':'Requested quantity; equality by integer value',
                'parts':['integer value'],'limits':['Integer from 1 through 100 inclusive']}),
            ('assess','feature',{'name':'AssessRequest','intention':'Assess, not reserve',
                'inputs':['RequestedUnits'],'outputs':['Accepted boolean'],
                'behavior':'Read availability once and compare; no mutation',
                'conditions':['Accept exactly when requested units do not exceed observed availability'],
                'guarantees':['Read failure propagates; no reservation or durability guarantee']}),
            ('availability','capability',{'name':'ReadAvailability','need':'Observe current quantity',
                'operations':['Read current available units once; read failure propagates'],
                'guarantees':['Nonnegative available units from controlled provider; no reservation guarantee']}),
            ('input-link','relation',{'from':'assess','to':'units','predicate':'accepts','justification':'Typed request'}),
            ('capability-link','relation',{'from':'assess','to':'availability','predicate':'requires','justification':'Observe capacity'})
        ]
        ops=[]
        for ident,kind,value in specs:
            ops.extend([{'op':'add','parent':initial['id'],'metadata':metadata,'value':{'type':'element','id':ident,'kind':kind}},
                        {'op':'add','parent':ident,'metadata':metadata,'value':{'type':'interpretation','id':ident+'-i','author':'fixture','value':value}},
                        {'op':'transition','id':ident+'-i','to':'Defined','metadata':metadata}])
        operation=base/'operations.json';operation.write_text(json.dumps({'operations':ops}))
        run(srm/'context.py','apply',source,'--input',operation,'--expected-revision',0)
        model=json.loads(source.read_text())
        locator='model.json'
        registry=docs/'registry.json'
        target(registry,'create','assessment')
        exports={}
        for ident,kind,_ in specs[:3]:
            export=run(srm/'grids.py',source,ident,'--locator',locator)
            exports[kind]=export
            for entry in export['structured']['entries']:
                assert _digest(entry['value'])==_digest(resolve_json(export['sources'][entry['sourceIndex']],model))
            register(registry,'register',kind,'document','assessment','behavior')
            doc=document_grid(start_document(registry,kind,'Assessment fixture'),None,export,snapshots=[(locator,model)])
            save(docs/(kind+'.json'),doc)
        source.unlink()
        def read(*args, mode='native'):
            result=run(kr/'reader.py','--registry',registry,'--root',docs,'--mode',mode,'--complete',*args)
            assert result['diagnostics']==[],result
            return result
        collected={}
        digest=read('list-tags')['snapshot']
        for kind in ('space','feature','capability'):
            found=read('find-grids','--tag',kind,'--expect-snapshot',digest)['result']['matches']
            assert len(found)==1
            result=read('get-grid',found[0]['artifactId'],found[0]['fragmentId'],'--expect-snapshot',digest)['result']
            assert result['status']=='found' and result['grid']['state']=='Defined'
            assert result['fragment']['structured']==exports[kind]['structured'],kind
            collected[kind]=result
        canonical={p.name:p.read_bytes() for p in docs.glob('*.json')}
        for mode in ('auto','cached'):
            assert read('list-tags',mode=mode)['snapshot']==digest
            for kind,original in collected.items():
                found=read('find-grids','--tag',kind,'--expect-snapshot',digest,mode=mode)['result']['matches']
                assert len(found)==1
                assert read('get-grid',found[0]['artifactId'],found[0]['fragmentId'],'--expect-snapshot',digest,mode=mode)['result']==original
        assert canonical=={p.name:p.read_bytes() for p in docs.glob('*.json')}
        print('DI-14: original structured grids equal recovered grids; three modes agree; canonical bytes unchanged.')
        Path(output).write_text(json.dumps(collected,indent=2),encoding='utf-8')
        print("Documentary input recovered after removing source; snapshot:",digest)
        if revision_output is not None:
            from revision_cycle import exercise
            exercise(ROOT, base, docs, registry, source, model, metadata, collected, revision_output)

if __name__=='__main__':main(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else None)
