"""Exact source recovery and inverse lookup over explicit snapshots."""
from provenance import _digest, resolve_json, MODEL_KINDS

def occurrences(snapshot):
    def walk(value, pointer):
        if isinstance(value, dict):
            for i, source in enumerate(value.get('sources', [])):
                yield pointer+'/sources/'+str(i), source
            for key, child in value.items():
                if key not in ('sources', 'structured'):
                    yield from walk(child,pointer+'/'+key.replace('~','~0').replace('/','~1'))
        elif isinstance(value,list):
            for i, child in enumerate(value):
                yield from walk(child,pointer+'/'+str(i))
    for ident, entries in sorted(snapshot.instances.items()):
        for entry in entries:
            for pointer, source in walk(entry['instance'],''):
                yield {'artifactId':ident,'path':entry['path'],'revision':entry['instance']['revision'],'pointer':pointer,'source':source}

def logical_key(source):
    anchors=source.get('anchors',[])
    if source.get('kind') not in MODEL_KINDS or not anchors:
        return None
    last=anchors[-1]
    pointer=source.get('pointer','')
    if not (pointer==last['pointer'] or pointer.startswith(last['pointer']+'/')):
        return None
    return (source['kind'],source.get('contextId'),tuple(a['id'] for a in anchors),pointer[len(last['pointer']):])

def inverse(snapshot, source, mode):
    if mode not in ('exact','logical'):
        raise ValueError('unknown-source-mode')
    key=logical_key(source) if mode=='logical' else _digest(source)
    if key is None:
        return {'status':'logical-identity-unavailable','matches':[]}
    matches=[o for o in occurrences(snapshot) if (logical_key(o['source']) if mode=='logical' else _digest(o['source']))==key]
    return {'status':'found' if matches else 'not-found','matches':matches}

def passage(source, snapshots):
    if source.get('kind') not in MODEL_KINDS and source.get('kind')!='json':
        return {'status':'unverified','reason':'unsupported-source-kind'}
    candidates=[s for locator,s in snapshots if locator==source.get('locator') and _digest(s)==source.get('snapshotSha256')]
    if not candidates:
        return {'status':'unverified','reason':'source-revision-unavailable'}
    try:
        return {'status':'verified','value':resolve_json(source,candidates[0]),'source':source}
    except (ValueError,KeyError,TypeError) as e:
        return {'status':'invalid','reason':str(e)}

def revisions(snapshot, locator):
    unique={}
    for o in occurrences(snapshot):
        s=o['source']
        if s.get('locator')==locator:
            key=(s.get('snapshotSha256'),s.get('contextId'),s.get('revision'))
            unique[key]={'snapshotSha256':key[0],'contextId':key[1],'revision':key[2]}
    return list(unique.values())
