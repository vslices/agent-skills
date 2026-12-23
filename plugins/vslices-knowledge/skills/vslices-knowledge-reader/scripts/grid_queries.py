"""Exact tag classification and recovery of declared realization grids."""
from collections import Counter
from graph_queries import nodes
from grid_profile import identify


def selected(snapshot, *, tags=(), target=None, perspective=None):
    requested = set(tags)
    for ident, entries in sorted(snapshot.instances.items()):
        for entry in entries:
            obj = entry['instance']
            artifact = obj['artifact']
            targets = artifact.get('targetIds', [artifact.get('targetId')])
            if target is not None and target not in targets:
                continue
            if perspective is not None and obj['responsibility'].get('type') != perspective:
                continue
            # Compact observations carry tags separately, so classification
            # never needs to deserialize a document payload on a warm cache.
            actual = entry['tags'] if 'tags' in entry else obj.get('tags', [])
            if requested <= set(actual):
                yield ident, entry, actual


def location(ident, entry, tags):
    obj = entry['instance']
    return {'artifactId':ident,'artifactKind':obj['artifact']['kind'],
            'path':entry['path'],'revision':obj['revision'],'digest':entry['digest'],
            'tags':tags,'targetIds':obj['artifact'].get('targetIds',[obj['artifact'].get('targetId')]),
            'perspective':obj['responsibility'].get('type')}


def list_tags(snapshot, **filters):
    count = Counter(tag for _, _, tags in selected(snapshot, **filters) for tag in tags)
    return {'tags':[{'tag':tag,'instances':n} for tag,n in sorted(count.items())]}


def page(matches, limit, offset):
    if not 1 <= limit <= 1000 or offset < 0:
        raise ValueError('invalid-query-window')
    return {'status':'found' if matches else 'not-found','total':len(matches),
            'offset':offset,'limit':limit,'nextOffset':offset+limit if offset+limit<len(matches) else None,
            'matches':matches[offset:offset+limit]}


def tag_artifacts(snapshot, *, limit=50, offset=0, **filters):
    return page([location(i,e,t) for i,e,t in selected(snapshot, **filters)],limit,offset)


def grid_fragments(instance):
    if instance['artifact']['kind'] != 'document':
        return
    for question in nodes(instance,'question'):
        answer = question.get('answer')
        if not answer:
            continue
        for fragment in answer['fragments']:
            info = identify(fragment)
            if info is not None:
                yield question, answer, fragment, info


def find_grids(snapshot, *, element=None, context=None, limit=50, offset=0, **filters):
    matches=[]
    for ident,entry,tags in selected(snapshot, **filters):
        for question,answer,fragment,info in grid_fragments(entry['instance']):
            if element is not None and info['elementId'] != element:
                continue
            if context is not None and info['contextId'] != context:
                continue
            matches.append({**location(ident,entry,tags), **info,
                            'questionId':question['id'],'answerId':answer['id'],'fragmentId':fragment['id']})
    return page(matches,limit,offset)


def get_grid(snapshot, artifact, fragment_id):
    found=snapshot.get_artifact(artifact)
    if found['status']!='found':
        return {'status':found['status'],'locations':[e['path'] for e in found['matches']]}
    entry=found['matches'][0]
    obj=entry['instance']
    matches=[(q,a,f,i) for q,a,f,i in grid_fragments(obj) if f['id']==fragment_id]
    # A duplicate ordinary fragment ID also prevents unambiguous recovery.
    all_matches=[f for f in nodes(obj,'fragment') if f['id']==fragment_id]
    if len(all_matches)>1:
        return {'status':'ambiguous','artifactId':artifact,'fragmentId':fragment_id}
    if not matches:
        return {'status':'not-found','artifactId':artifact,'fragmentId':fragment_id}
    question,answer,fragment,info=matches[0]
    from document_queries import query_document
    paths=query_document(obj,'get-fragment',fragment_id)
    return {'status':'found',**location(artifact,entry,obj.get('tags',[])),
            'grid':info,'fragment':fragment,'answerId':answer['id'],
            'questionPath':paths[0]['questionPath'],
            'annexFragments':[f for f in answer['fragments'] if f['id']!=fragment_id],
            'questions':query_document(obj,'get-questions'),
            'references':obj['references'],
            'continuity':obj['continuity'],'responsibility':obj['responsibility']}
