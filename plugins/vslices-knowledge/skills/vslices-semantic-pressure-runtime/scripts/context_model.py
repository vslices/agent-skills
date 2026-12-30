"""Semantic Pressure v1 context: deterministic invariants, ID indexing and revisions.

Only structural and transition invariants are verified. Semantic truth and human
approval authenticity remain outside this library's authority.
"""
from __future__ import annotations

import copy
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

STATES = ('Pending', 'Rejected', 'Partial', 'Answered', 'Incongruent', 'Incorrect', 'Absorbed')
ACCEPTED = ('Partial', 'Answered')
QUESTION_STATES = ('InvalidQuestion', 'Answered', 'Partial', 'IncorrectAnswer', 'Incongruent', 'Pending', 'Unanswered')
CONSEQUENCE_STATES = ('Pending', 'Approved', 'Rejected')
TRANSITIONS = {
    'Pending': {'Rejected', 'Partial', 'Answered', 'Absorbed'},
    'Rejected': set(),
    'Absorbed': set(),
    'Partial': {'Partial', 'Answered', 'Incongruent', 'Incorrect'},
    'Answered': {'Partial', 'Answered', 'Incongruent', 'Incorrect'},
    'Incongruent': {'Incorrect', 'Partial', 'Answered'},
    'Incorrect': {'Partial', 'Answered'},
}

class ContextError(ValueError):
    def __init__(self, message, code='invalid_operation', requirements=None, authorization='none'):
        super().__init__(message)
        self.code = code
        self.requirements = list(requirements or [])
        self.authorization = authorization

def require(condition, message):
    if not condition:
        raise ContextError(message)

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def requires_approval(action, kind, obj, target=None):
    if action == 'move': return True
    if action == 'edit': return kind == 'summary' or kind == 'answer' and obj.get('state') in ACCEPTED
    if action == 'transition':
        return (kind == 'answer' and target in ACCEPTED + ('Rejected','Absorbed','Incongruent','Incorrect')
                or kind in ('orientation','consequence')
                or kind == 'activity' and target == 'closed')
    return False

def evidence(meta, approval=False):
    require(isinstance(meta, dict) and nonempty(meta.get('actor')) and nonempty(meta.get('reason')),
            'change requires metadata with nonempty actor and reason')
    if approval:
        if not (isinstance(meta.get('approval'), dict)
                and nonempty(meta['approval'].get('by'))
                and nonempty(meta['approval'].get('reference'))):
            raise ContextError('this change requires approval {by, reference}; presence is not authentication',
                code='authorization_required',requirements=['metadata.approval'],authorization='human_approval')

def derive(question):
    answers = question['answers']
    accepted = [a for a in answers if a['state'] in ACCEPTED]
    if accepted:
        a = accepted[0]
        if a.get('effect', 'answersQuestion') == 'invalidatesQuestion':
            return 'InvalidQuestion'  # validation requires state Answered for this effect
        return a['state']
    current = next((a for a in answers if a['id'] == question.get('currentAnswerId')), None)
    if current and current['state'] == 'Incorrect':
        return 'IncorrectAnswer'
    if current and current['state'] == 'Incongruent':
        return 'Incongruent'
    if any(a['state'] == 'Pending' for a in answers):
        return 'Pending'
    return 'Unanswered'

def visit(context):
    """Return ID -> (kind, object, parent, owning topic), recursively."""
    index = {}
    def add(obj, kind, parent=None, topic=None):
        ident = obj.get('id')
        require(nonempty(ident), f'{kind} missing nonempty id')
        require(ident not in index, f'duplicate id: {ident}')
        index[ident] = (kind, obj, parent, topic)
    add(context, 'context')
    ori = context.get('orientation')
    require(isinstance(ori, dict), 'orientation required')
    add(ori, 'orientation', context)
    require(isinstance(context.get('activity'), dict), 'activity required')
    add(context['activity'], 'activity', context)
    for topic in context.get('topics', []):
        def walk(t, parent, root):
            add(t, 'topic', parent, t)
            s = t.get('summary')
            require(isinstance(s, dict), f"topic {t['id']} missing summary")
            add(s, 'summary', t, t)
            for q in t.get('questions', []):
                add(q, 'question', t, t)
                for a in q.get('answers', []):
                    add(a, 'answer', q, t)
            for sub in t.get('subtopics', []):
                walk(sub, t, root)
        walk(topic, context, topic)
    for c in context.get('pendingConsequences', []):
        add(c, 'consequence', context)
    for ev in context.get('events', []):
        add(ev, 'event', context)
    for source in context.get('sources', []):
        add(source, 'source', context)
    return index

def refs(kind, obj):
    if kind == 'summary':
        return obj.get('citations', [])
    if kind == 'answer':
        return obj.get('citations', []) + ([obj['absorbedInto']] if obj.get('absorbedInto') else [])
    if kind == 'consequence':
        return obj.get('originAnswerIds', []) + obj.get('affectedTopicIds', []) + obj.get('dependsOn', [])
    if kind == 'event':
        return obj.get('targetIds', [])
    return []

def validate(context, previous=None):
    from external_provenance import validate_external_sources
    try:
        validate_external_sources(context.get('sources', []))
    except ValueError as exc:
        raise ContextError(str(exc)) from exc
    require(isinstance(context, dict), 'root must be object')
    require(context.get('schemaVersion') == '1.0.0', 'schemaVersion must be 1.0.0')
    require(context.get('contextId') == context.get('id') and nonempty(context.get('contextId')), 'contextId and id must match')
    require(isinstance(context.get('revision'), int) and not isinstance(context.get('revision'), bool)
            and context['revision'] >= 0, 'revision must be nonnegative integer')
    require(context.get('previousRevision') is None or isinstance(context['previousRevision'], int),
            'previousRevision must be integer or null')
    for field in ('topics', 'events', 'sources', 'pendingConsequences'):
        require(isinstance(context.get(field), list), f'{field} must be array')
    activity = context.get('activity')
    require(isinstance(activity, dict) and activity.get('phase') in
            ('awaitingOrientation', 'exploring', 'awaitingApproval', 'closureProposed', 'closed'),
            'activity.phase invalid')
    ori = context.get('orientation', {})
    require(nonempty(ori.get('text')) and isinstance(ori.get('confirmed'), bool)
            and isinstance(ori.get('history'), list), 'orientation text/confirmed/history invalid')
    if activity['phase'] in ('exploring', 'awaitingApproval', 'closureProposed', 'closed'):
        require(ori['confirmed'], 'activity cannot proceed before orientation confirmation')
    index = visit(context)
    for ident, (kind, obj, parent, topic) in index.items():
        if kind == 'topic':
            require(nonempty(obj.get('title')) and all(isinstance(obj.get(k), list)
                    for k in ('questions', 'subtopics')), f'topic {ident} malformed')
        elif kind == 'summary':
            require(isinstance(obj.get('text'), str) and isinstance(obj.get('history'), list)
                    and isinstance(obj.get('citations'), list), f'summary {ident} malformed')
        elif kind == 'question':
            require(nonempty(obj.get('text')) and isinstance(obj.get('answers'), list)
                    and isinstance(obj.get('history'), list), f'question {ident} malformed')
            ans = obj['answers']
            accepted = [a for a in ans if a.get('state') in ACCEPTED]
            require(len(accepted) <= 1, f'question {ident}: two accepted answers')
            current = obj.get('currentAnswerId')
            require(current is None or any(a.get('id') == current for a in ans),
                    f'question {ident}: currentAnswerId missing')
            if accepted:
                require(current == accepted[0]['id'], f'question {ident}: currentAnswerId must match accepted')
            if obj.get('state') is not None:
                require(obj['state'] == derive(obj), f'question {ident}: state disagrees with derivation')
        elif kind == 'answer':
            require(obj.get('state') in STATES and isinstance(obj.get('text'), str)
                    and obj.get('effect', 'answersQuestion') in ('answersQuestion', 'invalidatesQuestion')
                    and isinstance(obj.get('history'), list)
                    and isinstance(obj.get('citations', []), list), f'answer {ident} malformed')
            if obj.get('effect') == 'invalidatesQuestion' and obj['state'] in ACCEPTED:
                require(obj['state'] == 'Answered', f'answer {ident}: invalidation must be sufficient')
            if obj['state'] == 'Absorbed':
                require(nonempty(obj.get('absorbedInto')), f'absorbed answer {ident} missing target')
            require(nonempty(obj.get('author')) and nonempty(obj.get('provenance')),
                    f'answer {ident} missing authorship/provenance')
        elif kind == 'consequence':
            require(obj.get('state') in CONSEQUENCE_STATES and nonempty(obj.get('proposal'))
                    and isinstance(obj.get('originAnswerIds'), list)
                    and isinstance(obj.get('affectedTopicIds'), list)
                    and isinstance(obj.get('dependsOn'), list), f'consequence {ident} malformed')
            if obj['state'] != 'Pending':
                require(isinstance(obj.get('decision'), dict), f'consequence {ident} missing decision')
        elif kind == 'event':
            require(obj.get('revision') <= context['revision'] and nonempty(obj.get('type'))
                    and isinstance(obj.get('targetIds'), list)
                    and isinstance(obj.get('metadata'), dict), f'event {ident} malformed')
        elif kind == 'source':
            require(nonempty(obj.get('uri')) and nonempty(obj.get('role')), f'source {ident} malformed')
        for ref in refs(kind, obj):
            require(isinstance(ref, str) and ref in index, f'{ident}: dangling reference {ref}')
            refkind = index[ref][0]
            if kind in ('summary', 'answer') and ref != obj.get('absorbedInto'):
                require(refkind in ('question', 'answer'), f'{ident}: citation {ref} not question/answer')
            elif kind == 'consequence':
                expected = 'answer' if ref in obj['originAnswerIds'] else ('topic' if ref in obj['affectedTopicIds'] else 'consequence')
                require(refkind == expected, f'{ident}: reference {ref} expected {expected}')
            elif kind == 'answer' and ref == obj.get('absorbedInto'):
                require(refkind == 'answer', f'{ident}: absorbedInto not answer')
    # Absorption retains a distinct alternative in the same question.
    for ident, (kind, obj, parent, _) in index.items():
        if kind == 'answer' and obj.get('state') == 'Absorbed':
            target = obj['absorbedInto']
            require(target != ident and index[target][2] is parent,
                    f'{ident}: absorption must target another answer in the same question')
    # Consequence dependencies must admit an ordering, even while pending.
    graph = {c['id']: set(c['dependsOn']) for c in context['pendingConsequences']}
    while graph:
        ready = {ident for ident, deps in graph.items() if not deps}
        require(bool(ready), 'circular consequence dependencies')
        graph = {ident: deps - ready for ident, deps in graph.items() if ident not in ready}
    # Acceptance of dependent consequences cannot predate approval of their dependencies.
    for c in context['pendingConsequences']:
        if c['state'] == 'Approved':
            require(all(index[d][1]['state'] == 'Approved' for d in c['dependsOn']),
                    f"consequence {c['id']}: dependent approval not present")
    if previous is not None:
        require(context['contextId'] == previous['contextId'], 'context identity changed')
        require(context['revision'] == previous['revision'] + 1, 'revision must increment once')
        require(context['previousRevision'] == previous['revision'], 'previousRevision must match old revision')
        old = visit(previous)
        require(context['events'][:len(previous['events'])] == previous['events'],
                'existing events must remain an unchanged prefix')
        recent_events = context['events'][len(previous['events']):]
        require(all(e['revision'] == context['revision'] for e in recent_events),
                'new events must belong to the current revision')
        require(all(k in index for k in old), 'previous elements may not be deleted')
        for ident, (kind, obj, _p, _t) in old.items():
            now = index[ident][1]
            require(index[ident][0] == kind, f'{ident}: changed kind')
            if kind == 'event':
                require(obj == now, f'{ident}: existing event modified')
            if kind == 'answer' and obj['state'] != now['state']:
                require(now['state'] in TRANSITIONS[obj['state']],
                        f'{ident}: prohibited answer transition {obj["state"]} -> {now["state"]}')
                approvals = [e.get('metadata', {}).get('approval') for e in recent_events
                             if ident in e.get('targetIds', []) and e['type'] == 'transition-answer']
                require(any(isinstance(a, dict) and nonempty(a.get('by'))
                            and nonempty(a.get('reference')) for a in approvals),
                        f'{ident}: answer transition lacks decision evidence')
            if kind == 'consequence' and obj['state'] != now['state']:
                require(obj['state'] == 'Pending' and now['state'] in ('Approved', 'Rejected'),
                        f'{ident}: prohibited consequence transition')
                require(any(e['type'] == 'transition-consequence' and ident in e['targetIds']
                            and isinstance(e.get('metadata', {}).get('approval'), dict)
                            for e in recent_events), f'{ident}: consequence transition lacks decision evidence')
            if kind == 'orientation' and obj['confirmed'] != now['confirmed']:
                require(any(e['type'] in ('transition-orientation', 'edit-orientation')
                            and ident in e['targetIds'] for e in recent_events),
                        f'{ident}: orientation confirmation change unrecorded')
            if kind == 'activity' and obj['phase'] != now['phase']:
                allowed_activity = {
                    'exploring': {'awaitingApproval', 'closureProposed', 'awaitingOrientation'},
                    'awaitingApproval': {'exploring', 'closureProposed', 'awaitingOrientation'},
                    'closureProposed': {'exploring', 'closed', 'awaitingOrientation'},
                    'awaitingOrientation': {'exploring'},
                }
                require(now['phase'] in allowed_activity.get(obj['phase'], set()),
                        f'{ident}: prohibited activity phase transition')
                require(any(e['type'] in ('transition-activity', 'transition-orientation',
                                         'edit-orientation') for e in recent_events),
                        f'{ident}: activity transition unrecorded')
            if kind in ('answer', 'question', 'summary', 'orientation'):
                prior_hist = obj.get('history', [])
                new_hist = now.get('history', [])
                require(new_hist[:len(prior_hist)] == prior_hist, f'{ident}: history rewritten')
                for field in ('text', 'state', 'effect', 'confirmed', 'citations'):
                    if field in obj and obj[field] != now.get(field):
                        require(any(e.get('field') == field and e.get('before') == obj[field]
                                    for e in new_hist[len(prior_hist):]),
                                f'{ident}: prior {field} not preserved in history')
        require(len(context['events']) > len(previous['events']), 'mutation requires event')
    return index

def projection(kind, obj, expand=False):
    if expand:
        return copy.deepcopy(obj)
    result = {k: copy.deepcopy(v) for k, v in obj.items()
              if k not in ('questions', 'subtopics', 'answers', 'events', 'sources', 'pendingConsequences', 'topics', 'history')}
    if kind == 'topic':
        result['questionCount'] = len(obj['questions'])
        result['subtopicCount'] = len(obj['subtopics'])
    if kind == 'question':
        result['answerCount'] = len(obj['answers'])
        result['state'] = derive(obj)
    return result

def load(path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    validate(data)
    return data

@contextmanager
def lock(path):
    """POSIX advisory lock; Windows falls back to documented single-writer usage."""
    lock_path = str(path) + '.lock'
    with open(lock_path, 'a+b') as f:
        if os.name == 'posix':
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == 'posix':
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)

def atomic_save(path, context):
    path = Path(path)
    fd, temp_name = tempfile.mkstemp(prefix='.' + path.name + '.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(context, f, ensure_ascii=False, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
