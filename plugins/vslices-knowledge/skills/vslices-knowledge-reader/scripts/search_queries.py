"""Deterministic lexical candidates, not semantic similarity."""
import re
import unicodedata
from graph_queries import nodes

def tokens(text):
    text=unicodedata.normalize('NFKD',text.casefold())
    return re.findall(r'[^\W_]+',''.join(c for c in text if not unicodedata.combining(c)))

def units(snapshot):
    for ident, entries in sorted(snapshot.instances.items()):
        for entry in entries:
            obj=entry['instance']
            a=obj['artifact']
            targets=a.get('targetIds',[a.get('targetId')])
            labels=[]
            for t in targets:
                target=snapshot.targets.get(t,{})
                labels.extend([target.get('key',''),target.get('name',''),*target.get('aliases',[])])
            responsibility=obj['responsibility']
            context=' '.join(labels+[str(responsibility.get('type') or '')])
            for kind in ('artifact','question','fragment','point','connection'):
                for node in nodes(obj,kind):
                    if kind=='artifact':
                        text=' '.join(str(responsibility.get(k) or '') for k in ('purpose','target','type','typelessReason'))
                    else:
                        text=' '.join(str(node.get(k) or '') for k in ('text','label','reason','relation'))
                    if not text.strip() and not context.strip():
                        continue
                    yield {'artifactId':ident,'artifactKind':a['kind'],'kind':kind,'nodeId':node['id'],'path':entry['path'],'revision':obj['revision'],'digest':entry['digest'],'targetIds':targets,'perspective':responsibility.get('type'),'text':text,'context':context}

def search(snapshot, query, *, limit=20, offset=0, target=None, perspective=None, kind=None):
    terms=set(tokens(query))
    if not terms or not 1<=limit<=100 or offset<0:
        raise ValueError('invalid-search-query-or-window')
    matches=[]
    for unit in units(snapshot):
        if target is not None and target not in unit['targetIds']:
            continue
        if perspective is not None and perspective!=unit['perspective']:
            continue
        if kind is not None and kind!=unit['kind']:
            continue
        body=set(tokens(unit['text']))
        context=set(tokens(unit['context']))
        hits=terms & (body|context)
        if not hits:
            continue
        score=3*len(terms&body)+len(terms&context)
        text=unit['text']
        preview=text[:240]
        matches.append({**{k:v for k,v in unit.items() if k not in ('text','context')},'score':score,'matchedTerms':sorted(hits),'preview':preview,'previewTruncated':len(text)>240})
    matches.sort(key=lambda m:(-m['score'],m['artifactId'],m['path'],m['kind'],m['nodeId']))
    return {'method':'lexical-v1','status':'found' if matches else 'not-found','total':len(matches),'offset':offset,'limit':limit,'nextOffset':offset+limit if offset+limit<len(matches) else None,'matches':matches[offset:offset+limit]}
