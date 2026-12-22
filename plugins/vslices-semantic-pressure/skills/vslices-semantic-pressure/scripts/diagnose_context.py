"""Generate review requests, never semantic verdicts or knowledge mutations."""
import argparse
import json
from pathlib import Path
from context_model import validate, refs, projection, derive, ContextError

def diagnose(context, previous=None):
    index=validate(context, previous)
    selected=set(index)
    if previous is not None:
        old=validate(previous)
        # Compare local content, including history, without treating descendants
        # or revision bookkeeping as changes to their ancestors.
        def local(k,o):
            return {key:value for key,value in o.items() if key not in
                    ('topics','subtopics','questions','answers','summary','events',
                     'sources','pendingConsequences','revision','previousRevision')}
        selected={i for i,(k,o,p,t) in index.items() if k not in ('event','context') and
                  (i not in old or local(k,o)!=local(k,old[i][1]) or
                   (p or {}).get('id')!=(old[i][2] or {}).get('id'))}
        changed=set(selected)
        # Include old and new reference edges, so removed citations are visible.
        for snapshot in (old,index):
            for i,(k,o,p,t) in snapshot.items():
                if k in ('event','context'): continue
                links=set(refs(k,o))
                if p and p['id']!=context['id']: links.add(p['id'])
                if i in changed: selected.update(links)
                if links & changed: selected.add(i)
        # Lift affected answers to questions and affected questions to summaries.
        for i in list(selected):
            k,o,p,t=index[i]
            if k=='answer': selected.add(p['id'])
            if t: selected.update((t['id'],t['summary']['id']))
        if context['orientation']['id'] in changed:
            selected=set(index)
    reviews=[]
    def request(kind, ident, dimensions, question, subjects):
        reviews.append(dict(id=kind+':'+ident,status='pending',dimensions=dimensions,question=question,subjectIds=list(dict.fromkeys(subjects))))
    ori=context['orientation']['id']
    for i,(k,o,p,t) in index.items():
        if i not in selected: continue
        if k=='question':
            current=o.get('currentAnswerId')
            if current:
                request('answer',i,['coherence'],'Does the current answer address the question and justify its declared sufficiency?',[i,current,*refs('answer',index[current][1])])
            if derive(o) not in ('Answered','InvalidQuestion'):
                request('continuity',i,['continuity'],'Could later or distributed knowledge resolve this question?',[i,t['id'],ori])
        elif k=='topic':
            request('topic',i,['cohesion'],'Does this topic and its organization contribute to the orientation?',[ori,i,*([p['id']] if p and p['id']!=context['id'] else []),*[q['id'] for q in o['questions']],*[s['id'] for s in o['subtopics']]])
        elif k=='summary':
            request('summary',i,['coherence','continuity'],'Does the summary reflect current knowledge and distinguish history?',[i,t['id'],*refs(k,o),*[q['id'] for q in t['questions']]])
        elif k=='consequence':
            request('consequence',i,['coherence','cohesion'],'Do origins justify the proposal, scope and dependencies?',[i,*refs(k,o)])
    if previous is None:
        request('context',context['id'],['coherence','continuity'],'Review cross-topic tensions and distributed knowledge; inspect history and available evidence.',[ori,*[i for i,(k,o,p,t) in index.items() if k=='topic']])
    subjects={i:projection(index[i][0],index[i][1]) for i in dict.fromkeys(i for r in reviews for i in r['subjectIds'])}
    return dict(contextId=context['id'],revision=context['revision'],scope='full' if previous is None else 'incremental-candidates',dimensions=dict(integrity='no-detected-errors',coherence='not-assessed',cohesion='not-assessed',continuity='not-assessed'),semanticReviews=reviews,subjects=subjects,sources=context['sources'])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path)
    p.add_argument('--previous',type=Path)
    a=p.parse_args()
    try:
        report=diagnose(json.loads(a.file.read_text(encoding='utf-8')),json.loads(a.previous.read_text(encoding='utf-8')) if a.previous else None)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.error(str(exc))
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
