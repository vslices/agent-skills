"""Focused document queries. IDs are scoped to an artifact."""
def query_document(instance, operation, node=None):
    if instance['artifact']['kind'] != 'document':
        raise ValueError('not-document')
    root = {'id': instance['rootId'], 'text': instance['responsibility']['question']['text'], 'parent': None}
    for source, dest in [('rootAnswer','answer'),('rootLimitation','limitation')]:
        if source in instance:
            root[dest] = instance[source]
    questions = [root] + instance['questions']
    by_id = {}
    for q in questions:
        if q['id'] in by_id:
            raise ValueError('duplicate-question-id')
        by_id[q['id']] = q
    def path(q):
        result, seen = [], set()
        while True:
            if q['id'] in seen:
                raise ValueError('question-cycle')
            seen.add(q['id'])
            result.append(summary(q))
            if q['id'] == root['id']:
                return list(reversed(result))
            parent = q['parent'] or root['id']
            if parent not in by_id:
                raise ValueError('missing-parent')
            q = by_id[parent]
    def summary(q):
        return {**{k:v for k,v in q.items() if k != 'answer'}, 'answerId': q.get('answer',{}).get('id')}
    if operation == 'get-questions':
        return [summary(q) for q in questions]
    if operation == 'get-subtree':
        if node not in by_id:
            return []
        return [{'question':q, 'questionPath':path(q)} for q in questions if node in [x['id'] for x in path(q)]]
    matches = []
    for q in questions:
        a = q.get('answer')
        if operation == 'get-question' and q['id'] == node:
            matches.append({'question':q,'questionPath':path(q)})
        elif operation == 'get-answer' and a and a['id'] == node:
            matches.append({'answer':a,'questionPath':path(q)})
        elif operation == 'get-question-path' and (q['id']==node or (a and a['id']==node)):
            matches.append({'questionPath':path(q)})
        elif operation == 'get-fragment' and a:
            for f in a['fragments']:
                if f['id']==node:
                    matches.append({'fragment':f,'answerId':a['id'],'siblingFragmentIds':[s['id'] for s in a['fragments'] if s['id']!=node],'questionPath':path(q)})
    return matches
