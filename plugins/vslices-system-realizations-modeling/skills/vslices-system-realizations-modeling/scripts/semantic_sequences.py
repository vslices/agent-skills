import argparse,json
from collections import deque

def validate(m):
    def names(x):
        if not isinstance(x,list) or any(not isinstance(v,str) or not v for v in x) or len(set(x))!=len(x): raise ValueError('Expected unique nonempty strings')
        return set(x)
    if not isinstance(m,dict) or set(m)!={'conditions','features'}: raise ValueError('Expected conditions and features')
    universe=names(m['conditions']); features=m['features']
    if not isinstance(features,dict): raise ValueError('Expected feature object')
    for k,v in features.items():
        if not k or not isinstance(v,dict) or set(v)-{'requires','ensures','invalidates'}: raise ValueError('Invalid feature '+k)
        r,e,i=(names(v.get(x,[])) for x in ('requires','ensures','invalidates'))
        if (r|e|i)-universe or e&i: raise ValueError('Unknown or contradictory condition: '+k)
    return universe,features

def apply(s,f):
    missing=set(f.get('requires',[]))-s
    return (None,sorted(missing)) if missing else ((s-set(f.get('invalidates',[])))|set(f.get('ensures',[])),[])

def run(m,op,initial=(),sequence=(),goal=(),depth=8,limit=10000):
    u,fs=validate(m); s=set(initial); g=set(goal)
    if (s|g)-u or depth<0 or limit<1: raise ValueError('Invalid initial state, goal or search bound')
    if op=='validate': return {'valid':True}
    if op=='verify':
        for index,k in enumerate(sequence):
            if k not in fs: raise ValueError('Unknown feature '+k)
            n,missing=apply(s,fs[k])
            if n is None:return {'valid':False,'index':index,'feature':k,'missing':missing,'state':sorted(s)}
            s=n
        return {'valid':True,'state':sorted(s),'goal_reached':g<=s}
    if op=='analyze':
        return {'conditions':{c:{'required_by':[k for k,f in fs.items() if c in f.get('requires',[])],'ensured_by':[k for k,f in fs.items() if c in f.get('ensures',[])],'invalidated_by':[k for k,f in fs.items() if c in f.get('invalidates',[])],'initial':c in s} for c in sorted(u)}}
    q=deque([(s,[])]); seen={frozenset(s)}; count=0; cutoff=False
    while q and count<limit:
        state,path=q.popleft(); count+=1
        if g<=state:return {'found':True,'sequence':path,'state':sorted(state),'explored':count}
        for k in sorted(fs):
            n,_=apply(state,fs[k])
            if n is None or frozenset(n) in seen:continue
            if len(path)>=depth:cutoff=True;continue
            seen.add(frozenset(n));q.append((n,path+[k]))
    return {'found':False,'bounded':bool(q) or cutoff,'explored':count}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['validate','verify','discover','analyze']);p.add_argument('model');p.add_argument('--initial',nargs='*',default=[]);p.add_argument('--sequence',nargs='*',default=[]);p.add_argument('--goal',nargs='*',default=[]);p.add_argument('--depth',type=int,default=8);p.add_argument('--limit',type=int,default=10000);a=p.parse_args()
    try:
        with open(a.model,encoding='utf-8') as f:m=json.load(f)
        print(json.dumps(run(m,a.operation,a.initial,a.sequence,a.goal,a.depth,a.limit),ensure_ascii=False))
    except (ValueError,OSError,TypeError) as e:
        print(json.dumps({'error':str(e)}));raise SystemExit(2)
