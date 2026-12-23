#!/usr/bin/env python3
"""Incremental modeling context CLI."""
import argparse
import copy
import json
import sys
import uuid
from pathlib import Path
from context_model import *

def uid():
    return uuid.uuid4().hex

def change(obj, field, value, meta):
    if obj.get(field)!=value:
        obj.setdefault('history',[]).append(dict(field=field,before=copy.deepcopy(obj.get(field)),actor=meta['actor'],reason=meta['reason'],approval=meta.get('approval')))
        obj[field]=copy.deepcopy(value)

def apply_one(data, op):
    meta=op['metadata']
    evidence(meta)
    index=visit(data)
    action=op['op']
    before={}
    if action=='add':
        kind=op['value']['type']
        obj=copy.deepcopy(op['value'])
        del obj['type']
        pk,parent,_=index[op['parent']]
        buckets={('context','element'):'elements',('context','question'):'openQuestions',('context','source'):'sources',('context','consequence'):'pendingConsequences',('element','interpretation'):'interpretations'}
        require((pk,kind) in buckets,'invalid parent')
        if kind=='element':
            obj.update(interpretations=[],currentInterpretationId=None)
        elif kind=='interpretation':
            obj.update(state='Pending',history=[])
            for k in ('citations','provenance'):
                obj.setdefault(k,[])
            obj.setdefault('effect','definesElement')
        elif kind=='question':
            obj.setdefault('history',[])
        elif kind=='consequence':
            obj['state']='Pending'
            obj.pop('decision',None)
        parent[buckets[pk,kind]].append(obj)
        targets=[obj['id'],parent['id']]
    else:
        kind,obj,parent=index[op['id']]
        before=copy.deepcopy(obj)
        targets=[obj['id']]
        if action=='edit':
            allowed={'interpretation':{'value','citations','provenance','effect'},'question':{'text','elementIds'},'orientation':{'text'}}
            patch=op['changes']
            require(patch and not set(patch)-allowed.get(kind,set()),'unsupported edit')
            if kind=='interpretation':
                require(obj['state'] not in ('Rejected','Absorbed'),'terminal interpretation')
                if obj['state']!='Pending':
                    evidence(meta,True)
            for field,value in patch.items():
                change(obj,field,value,meta)
            if kind=='orientation':
                change(obj,'confirmed',False,meta)
                data['activity']['phase']='awaitingOrientation'
        elif action=='transition':
            target=op['to']
            evidence(meta,True)
            if kind=='interpretation':
                require(target in TRANSITIONS[obj['state']],'illegal transition')
                if target in ACCEPTED:
                    require(not any(a is not obj and a['state'] in ACCEPTED for a in parent['interpretations']),'second accepted interpretation')
                    parent['currentInterpretationId']=obj['id']
                if target=='Absorbed':
                    rk,receiver,rp=index[op['into']]
                    require(rk=='interpretation' and rp is parent and receiver['state'] in ACCEPTED,'invalid absorption target')
                    change(receiver,'value',op['value'],meta)
                    obj['absorbedInto']=receiver['id']
                    targets.append(receiver['id'])
                elif 'value' in op:
                    change(obj,'value',op['value'],meta)
                change(obj,'state',target,meta)
            elif kind=='orientation':
                require(target=='Confirmed' and not obj['confirmed'],'invalid confirmation')
                change(obj,'confirmed',True,meta)
                data['activity']['phase']='exploring'
            elif kind=='consequence':
                require(obj['state']=='Pending' and target in ('Approved','Rejected'),'invalid consequence transition')
                if target=='Approved':
                    require(all(index[d][1]['state']=='Approved' for d in obj['dependsOn']),'unapproved dependencies')
                obj.update(state=target,decision=copy.deepcopy(meta))
            elif kind=='activity':
                allowed={'exploring':{'awaitingApproval','closureProposed'},'awaitingApproval':{'exploring','closureProposed'},'closureProposed':{'exploring','closed'}}
                require(target in allowed.get(obj['phase'],set()),'invalid activity transition')
                obj['phase']=target
            else:
                raise ContextError('unsupported transition')
        else:
            raise ContextError('unsupported operation')
    data['events'].append(dict(id=uid(),revision=data['revision'],type=action+'-'+kind,targetIds=targets,metadata=copy.deepcopy(meta),before=before))

def mutate(path, operations, expected, dry=False):
    with lock(path):
        old=load(path)
        require(old['revision']==expected,'stale revision')
        require(isinstance(operations,list) and operations,'empty operations')
        data=copy.deepcopy(old)
        data.update(previousRevision=expected,revision=expected+1)
        for op in operations:
            apply_one(data,op)
        validate(data,old)
        if not dry:
            atomic_save(path,data)
        return dict(ok=True,revision=data['revision'],dryRun=dry)

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('init','validate','get','list','search','references','backlinks','history','apply'):
        s=sub.add_parser(cmd)
        s.add_argument('file')
        if cmd=='init': s.add_argument('--orientation',required=True)
        if cmd in ('get','references','backlinks','history'): s.add_argument('id')
        if cmd=='list': s.add_argument('--type'); s.add_argument('--state')
        if cmd=='search': s.add_argument('--text',required=True)
        if cmd=='apply':
            s.add_argument('--input',required=True)
            s.add_argument('--expected-revision',type=int,required=True)
            s.add_argument('--dry-run',action='store_true')
    a=p.parse_args()
    try:
        if a.cmd=='init':
            with lock(a.file):
                require(not Path(a.file).exists(),'context already exists')
                ident=uid()
                data=dict(schemaVersion='1.0.0',kind=MODEL_KIND,id=ident,contextId=ident,revision=0,previousRevision=None,orientation=dict(id=uid(),text=a.orientation,confirmed=False,history=[]),activity=dict(id=uid(),phase='awaitingOrientation'),elements=[],openQuestions=[],pendingConsequences=[],events=[],sources=[])
                validate(data)
                atomic_save(a.file,data)
                out=data
        elif a.cmd=='apply':
            with open(a.input,encoding='utf-8') as f: ops=json.load(f)['operations']
            out=mutate(a.file,ops,a.expected_revision,a.dry_run)
        else:
            data=load(a.file)
            idx=visit(data)
            def state(k,o): return derive(o) if k=='element' else o.get('state')
            def links(k,o):
                r=refs(k,o)
                if k=='interpretation':
                    r=r+[o['value'][x] for x in ('from','to') if x in o['value'] and isinstance(o['value'][x],str) and o['value'][x] in idx]
                return r
            if a.cmd=='validate': out=dict(ok=True,revision=data['revision'])
            elif a.cmd=='list': out=[dict(id=i,type=k,state=state(k,o)) for i,(k,o,_) in idx.items() if (not a.type or k==a.type) and (not a.state or state(k,o)==a.state)]
            elif a.cmd=='search': out=[dict(id=i,type=k) for i,(k,o,_) in idx.items() if k not in ('context','event') and a.text.casefold() in json.dumps(o,ensure_ascii=False).casefold()]
            else:
                k,o,_=idx[a.id]
                if a.cmd=='get': out=dict(type=k,value=o,state=state(k,o))
                elif a.cmd=='references': out=links(k,o)
                elif a.cmd=='backlinks': out=[i for i,(t,v,_) in idx.items() if a.id in links(t,v)]
                else: out=dict(history=o.get('history',[]),events=[e for e in data['events'] if a.id in e['targetIds']])
        print(json.dumps(out,ensure_ascii=False))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(json.dumps(dict(ok=False,error=str(e))))
        return 1

if __name__=='__main__':
    sys.exit(main())
