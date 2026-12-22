"""DI-M05: deliberate semantic revision, not automatic generation from hashes.

Invoked by prepare.py after the original source was removed. Only temporary
fixture copies and explicitly authorized synthetic documents are modified.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from persistence import load
from realization_grids import grid_operations
from editing import edit_file
from provenance import _digest


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_replace(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def exercise(root, base, docs, registry, source, model, metadata, initial, output):
    from prepare import run, scripts
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    kr = scripts('vslices-knowledge-reader')/'reader.py'
    srm = scripts('vslices-system-realizations-modeling')
    validator = scripts('vslices-development-guide')/'realization_metadata.py'
    fixture = root/'tests/realization-development'
    paths = {'space':'RequestedUnits.cs','feature':'AssessRequest.cs','capability':'FileAvailability.cs'}
    symbols = {'space':'DocumentaryDevelopment.Spaces.Definitions.RequestedUnits',
               'feature':'DocumentaryDevelopment.Work.Features.AssessRequest',
               'capability':'DocumentaryDevelopment.Grounding.FileAvailability'}
    interpretations = {
        'space':'Accept integer quantities from 1 through 100, inclusive.',
        'feature':'Observe availability once, compare, and do not reserve.',
        'capability':'Read nonnegative availability once per execution; propagate failure; no reservation or durability guarantee.'
    }
    assert not source.exists()
    def read(kind, mode='native', snapshot=None):
        flags=['--registry',registry,'--root',docs,'--mode',mode,'--complete']
        if snapshot:
            flags += ['--expect-snapshot',snapshot]
        prior=initial[kind]
        result=run(kr,*flags,'get-grid',prior['artifactId'],prior['fragment']['id'])
        assert result['diagnostics']==[],result
        assert result['result']['status']=='found',result
        return result
    def ref(result):
        g=result['grid']
        return {'kind':'document','artifactId':result['artifactId'],
                'fragmentId':result['fragment']['id'],'revision':result['revision'],
                'digest':result['digest'],'fragmentSha256':_digest(result['fragment']),
                'grid':{'contextId':g['contextId'],'elementId':g['elementId'],
                        'interpretationId':g['currentInterpretationId']}}
    def value(result, element=None):
        records=[e['value'] for e in result['fragment']['structured']['entries']
                 if isinstance(e['value'],dict) and e['value'].get('id')==(element or result['grid']['elementId'])
                 and 'interpretations' in e['value']]
        assert len(records)==1,records
        record=records[0]
        return next(i['value'] for i in record['interpretations']
                    if i['id']==record['currentInterpretationId'])
    def canonical():
        return {p.name:p.read_bytes() for p in docs.glob('*.json')}
    def inspect(code, mode):
        flags=['--code-root',code,'--reader',kr,'--registry',registry,'--root',docs,
               '--mode',mode,'--complete']
        for name in paths.values():
            flags+=['--file',name]
        before=canonical()
        code_before={p.name:p.read_bytes() for p in code.glob('*.cs*') if p.is_file()}
        proc=subprocess.run([sys.executable,str(validator),*map(str,flags)],capture_output=True,text=True)
        data=json.loads(proc.stdout)
        assert proc.returncode=={'unchanged-observed':0,'review-required':2,'invalid':1}[data['status']],data
        assert data['semanticVerification']=='not-performed'
        assert canonical()==before
        assert code_before=={p.name:p.read_bytes() for p in code.glob('*.cs*') if p.is_file()}
        return data
    def codes(report,name):
        f=next(x for x in report['files'] if x['path']==name)
        return {d['code'] for d in f['diagnostics']} | {
            d['code'] for c in f['correspondences'] for d in c['diagnostics']} | {
            d['code'] for c in f['correspondences'] for s in c['sources'] for d in s['diagnostics']}
    def companion(code,kind,observed,interpretation):
        file=code/paths[kind]
        refs=[ref(observed[kind])]
        if kind=='feature':
            refs.append(ref(observed['capability']))
        return {'schemaVersion':'1.0.0','codeSha256':sha(file),
                'correspondences':[{'target':{'symbol':symbols[kind]},'sources':refs,
                                   'interpretation':interpretation}]}
    def write_companion(code,kind,record):
        write(code/(paths[kind]+'.meta.json'),record)

    # Copy at the same directory depth so the existing Framework project
    # references resolve, without modifying the original C# fixture.
    with tempfile.TemporaryDirectory(prefix='di-m05-',dir=root/'tests') as directory:
        code=Path(directory)
        for file in fixture.iterdir():
            if file.suffix in ('.cs','.csproj'):
                shutil.copyfile(file,code/file.name)
        initial_meta={}
        for kind in paths:
            initial_meta[kind]=companion(code,kind,initial,interpretations[kind])
            write_companion(code,kind,initial_meta[kind])
        write(output/'metadata-before.json',initial_meta)
        for mode in ('native','auto','cached'):
            report=inspect(code,mode)
            assert report['status']=='unchanged-observed',report
        original_docs=canonical()
        original_code={k:sha(code/p) for k,p in paths.items()}
        # Explicit decision by the synthetic fixture authority, not inferred
        # from implementation or a change of digest.
        source.write_text(json.dumps(model),encoding='utf-8')
        revised_value=deepcopy(value(initial['space']))
        revised_value['limits']=['Integer from 1 through 80 inclusive']
        operation=base/'revision-operation.json'
        write(operation,{'operations':[{'op':'transition','id':'units-i','to':'Defined',
                                         'value':revised_value,'metadata':{
                                             **metadata,'reason':'Fixture authority lowers the maximum to 80'}}]})
        run(srm/'context.py','apply',source,'--input',operation,'--expected-revision',model['revision'])
        revised_model=json.loads(source.read_text())
        assert revised_model['revision']==model['revision']+1
        # A model revision alone must not change the documents.
        assert canonical()==original_docs
        assert inspect(code,'native')['status']=='unchanged-observed'
        for kind,element in [('space','units'),('feature','assess')]:
            path=docs/(kind+'.json')
            old=load(path)
            export=run(srm/'grids.py',source,element,'--locator','model.json')
            snapshots=[('model.json',model),('model.json',revised_model)]
            operations=grid_operations(old,None,export,snapshots=snapshots)
            scope=[p for p in docs.glob('*.json') if p!=registry]
            preview=edit_file(registry,path,scope,operations,snapshots=snapshots,complete=True)
            edit_file(registry,path,scope,operations,snapshots=snapshots,complete=True,
                      apply=True,expected=preview['baseSha256'])
            new=load(path)
            assert new['revision']==old['revision']+1
            assert new['rootAnswer']['id']==old['rootAnswer']['id']
            assert new['rootAnswer']['fragments'][0]['id']==old['rootAnswer']['fragments'][0]['id']
        source.unlink()
        assert (docs/'capability.json').read_bytes()==original_docs['capability.json']
        observed={}
        snap=None
        for kind in ('space','feature','capability'):
            envelope=read(kind,snapshot=snap)
            snap=envelope['snapshot']
            observed[kind]=envelope['result']
        assert value(observed['space'])['limits']==['Integer from 1 through 80 inclusive']
        assert value(observed['feature'],'units')['limits']==['Integer from 1 through 80 inclusive']
        assert value(observed['feature'])==value(initial['feature'])
        assert ref(observed['capability'])==ref(initial['capability'])
        changed=inspect(code,'native')
        for kind,name in paths.items():
            if kind=='capability':
                assert codes(changed,name)=={'symbol-textual-match'},changed
                continue
            assert {'document-changed','fragment-changed'} <= codes(changed,name),changed
            assert 'code-changed' not in codes(changed,name),changed
        write(output/'diagnostics-before-reconciliation.json',changed)
        # Rebuild cache from the new snapshot; both modes must agree with native.
        for mode in ('auto','cached'):
            for kind in observed:
                assert read(kind,mode,snap)['result']==observed[kind]
        write(output/'revised-input.json',observed)

        # Authored test update (not calculated from the model): the old code
        # must fail the revised boundary; the new code must pass.
        program=code/'Program.cs'
        text=program.read_text()
        text=require_replace(text,'Integer from 1 through 100 inclusive','Integer from 1 through 80 inclusive')
        text=require_replace(text,'value is >= 1 and <= 100','value is >= 1 and <= 80')
        text=require_replace(text,'(100,100,true)','(80,80,true)')
        program.write_text(text,encoding='utf-8')
        cmd=['dotnet','run','--project',str(code/'DocumentaryDevelopment.csproj'),
             '--',str(output/'revised-input.json')]
        old_run=subprocess.run(cmd,capture_output=True,text=True)
        (output/'old-code.log').write_text(old_run.stdout+old_run.stderr,encoding='utf-8')
        assert old_run.returncode!=0 and 'reject 81' in old_run.stderr,old_run.stdout+old_run.stderr

        space=code/paths['space']
        text=require_replace(space.read_text(),'input.Value is >= 1 and <= 100','input.Value is >= 1 and <= 80')
        text=require_replace(text,'between 1 and 100.','between 1 and 80.')
        space.write_text(text,encoding='utf-8')
        stale=inspect(code,'native')
        assert 'code-changed' in codes(stale,paths['space'])
        assert 'code-changed' not in codes(stale,paths['feature'])
        write(output/'diagnostics-after-code-change.json',stale)
        new_run=subprocess.run(cmd,capture_output=True,text=True)
        (output/'revised-code.log').write_text(new_run.stdout+new_run.stderr,encoding='utf-8')
        assert new_run.returncode==0,new_run.stdout+new_run.stderr
        assert 'PASS reject 81' in new_run.stdout and 'PASS accept 80' in new_run.stdout
        # Explicit semantic review: feature still compares once; the Space
        # owns the changed boundary. Capability contract is unchanged.
        assert sha(code/paths['feature'])==original_code['feature']
        assert sha(space)!=original_code['space']
        revised_meta={}
        for kind in paths:
            meaning=('Accept integer quantities from 1 through 80, inclusive.'
                     if kind=='space' else interpretations[kind])
            revised_meta[kind]=companion(code,kind,observed,meaning)
            old=initial_meta[kind]['correspondences'][0]['sources'][0]
            new=revised_meta[kind]['correspondences'][0]['sources'][0]
            assert old['artifactId']==new['artifactId'] and old['fragmentId']==new['fragmentId']
            assert old['grid']==new['grid']
            if kind=='capability':
                assert old==new and initial_meta[kind]==revised_meta[kind]
            else:
                assert new['revision']==old['revision']+1
            write_companion(code,kind,revised_meta[kind])
        assert revised_meta['feature']['correspondences'][0]['sources'][1]==initial_meta['feature']['correspondences'][0]['sources'][1]
        write(output/'metadata-after.json',revised_meta)
        for mode in ('native','auto','cached'):
            final=inspect(code,mode)
            assert final['status']=='unchanged-observed',final
            write(output/('final-'+mode+'.json'),final)
        print('DI-M05 revision cycle: old behavior rejected, revised behavior passed, identities preserved.')
