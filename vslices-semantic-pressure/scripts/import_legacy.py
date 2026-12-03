#!/usr/bin/env python3
"""Conservative import of retrospective experimental-context-reconstruction v1.

It NEVER fabricates approvals: legacy Answered becomes Pending with legacyState.
Original source may be kept alongside the new context as immutable evidence.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from context_model import ContextError, validate, atomic_save

def convert(old):
    if old.get('format') != 'experimental-context-reconstruction':
        raise ContextError('expected experimental-context-reconstruction input')
    digest=hashlib.sha256(json.dumps(old,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:16]
    ident='legacy-'+digest
    def topic(t):
        questions=[]
        for q in t.get('questions',[]):
            answers=[]
            for a in q.get('answers',[]):
                answers.append({'id':a['id'], 'state':'Pending',
                    'legacyState':a['state'], 'effect':'answersQuestion',
                    'text':a.get('text',''), 'author':a.get('author','unknown historical author'),
                    'provenance':'Retrospective reconstruction; approval/sufficiency unverified',
                    'legacyProvenance':a.get('provenance','unknown'),
                    'citations':a.get('citations',[]),'history':[]})
            questions.append({'id':q['id'],'text':q['text'],'history':[],
                              'currentAnswerId':None,'answers':answers})
        return {'id':t['id'],'title':t['title'],
            'summary':{'id':t['id']+'-summary', 'text':'[Resumen histórico reconstruido; ratificación pendiente] '+t.get('summary',{}).get('text',''),
                       'citations':t.get('summary',{}).get('citations',[]), 'history':[]},
            'questions':questions,'subtopics':[topic(x) for x in t.get('subtopics',[])]}
    new={'schemaVersion':'1.0.0','id':ident,'contextId':ident,
         'revision':0,'previousRevision':None,
         'activity':{'id':ident+'-activity','phase':'awaitingOrientation'},
         'orientation':{'id':ident+'-orientation',
                        'text':old['orientation']['current'], 'confirmed':False,
                        'provenance':old['orientation'].get('provenance','retrospective'),
                        'history':[]},
         'topics':[topic(t) for t in old['topics']],
         'pendingConsequences':[], 'events':[],
         'sources':[{'id':ident+'-source-'+str(i),'uri':s['url'],
                     'role':s.get('role','Historical reference')}
                    for i,s in enumerate(old.get('sources',[]))]}
    validate(new)
    return new

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('old_file');p.add_argument('new_file')
    a=p.parse_args()
    try:
        src=json.loads(Path(a.old_file).read_text(encoding='utf-8'))
        dest=Path(a.new_file)
        if dest.exists():raise ContextError('refusing to overwrite existing context')
        new=convert(src)
        atomic_save(dest,new)
        print(json.dumps({'ok':True,'contextId':new['contextId'],'topics':len(new['topics']),
                          'note':'Answered preserved as legacyState; formal acceptance not assumed'}))
        return 0
    except (ValueError,KeyError,OSError) as ex:
        print(json.dumps({'ok':False,'error':str(ex)}))
        return 1

if __name__=='__main__':sys.exit(main())
