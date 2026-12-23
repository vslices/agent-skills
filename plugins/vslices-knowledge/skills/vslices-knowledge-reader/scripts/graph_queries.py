"""Read-only graph and reference navigation."""
from collections import deque

def nodes(instance, kind):
    if kind == 'artifact':
        return [instance['artifact']]
    questions = list(instance['questions'])
    if 'rootId' in instance:
        root = {'id':instance['rootId'],'text':instance['responsibility']['question']['text'],'parent':None}
        for key in ('Answer','Limitation'):
            if 'root'+key in instance:
                root[key.lower()] = instance['root'+key]
        questions.insert(0,root)
    if kind == 'question':
        return questions
    answers = [q['answer'] for q in questions if 'answer' in q]
    if kind == 'answer':
        return answers
    if kind == 'fragment':
        return [f for a in answers for f in a['fragments']]
    if kind in ('point','connection'):
        return instance.get(kind+'s',[])
    raise ValueError('unknown-node-kind')

def resolve(snapshot, endpoint):
    entries = snapshot.instances.get(endpoint['artifactId'],[])
    if not entries:
        return {'status':'not-found-in-scope' if snapshot.complete else 'outside-or-missing-in-scope','endpoint':endpoint}
    if len(entries)!=1:
        return {'status':'ambiguous','endpoint':endpoint,'locations':[e['path'] for e in entries]}
    entry=entries[0]
    matches=[n for n in nodes(entry['instance'],endpoint['kind']) if n['id']==endpoint['nodeId']]
    return {**snapshot.result(matches),'endpoint':endpoint,'path':entry['path'],'revision':entry['instance']['revision'],'digest':entry['digest']}

def references(snapshot, endpoint, direction):
    if direction not in ('incoming','outgoing'):
        raise ValueError('invalid-direction')
    key='to' if direction=='incoming' else 'from'
    result=[]
    for ident, entries in sorted(snapshot.instances.items()):
        for entry in entries:
            for ref in entry['instance']['references']:
                if ref[key]==endpoint:
                    result.append({'reference':ref,'declaredBy':ident,'path':entry['path'],'revision':entry['instance']['revision'],'digest':entry['digest']})
    return result

def path_query(instance, operation, start=None, limit=50):
    if instance['artifact']['kind']!='path':
        raise ValueError('not-path')
    points=instance['points']
    edges=instance['connections']
    index={p['id']:p for p in points}
    if len(index)!=len(points) or len({e['id'] for e in edges})!=len(edges):
        raise ValueError('duplicate-graph-id')
    if any(e['from'] not in index or e['to'] not in index for e in edges):
        raise ValueError('missing-graph-endpoint')
    if operation=='get-points':
        return points
    if operation=='get-connections':
        return edges
    if operation=='get-entry-points':
        return [p for p in points if p['id'] not in {e['to'] for e in edges}]
    if operation!='traverse':
        raise ValueError('unknown-operation')
    if not 1<=limit<=1000:
        raise ValueError('invalid-limit')
    if start not in index:
        return {'status':'not-found','points':[],'connections':[]}
    queue=deque([start])
    seen=set()
    ordered=[]
    while queue and len(seen)<limit:
        ident=queue.popleft()
        if ident in seen:
            continue
        seen.add(ident)
        ordered.append(index[ident])
        queue.extend(e['to'] for e in edges if e['from']==ident and e['to'] not in seen)
    frontier=list(dict.fromkeys(x for x in queue if x not in seen))
    return {'status':'found','points':ordered,'connections':[e for e in edges if e['from'] in seen and e['to'] in seen],'frontier':frontier,'truncated':bool(frontier)}
