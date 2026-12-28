#!/usr/bin/env python3
"""Granular Semantic Pressure JSON CLI; stdlib-only; JSON output for agents."""
import argparse
import copy
import json
import sys
import uuid
from pathlib import Path
from context_model import (ContextError, ACCEPTED, TRANSITIONS, evidence,
                           nonempty, visit, validate, derive, refs, load,
                           projection, atomic_save, lock)

def read_input(path):
    return json.load(sys.stdin if path == '-' else open(path, encoding='utf-8'))

def emit(value):
    print(json.dumps(value, ensure_ascii=False, separators=(',', ':')))

def item(data, ident):
    index = visit(data)
    if ident not in index:
        raise ContextError(f'unknown id: {ident}')
    return index[ident]

def record(data, kind, targets, meta, before=None):
    data['events'].append({'id': 'event-' + uuid.uuid4().hex,
        'revision': data['revision'], 'type': kind,
        'targetIds': list(targets), 'metadata': copy.deepcopy(meta),
        'before': copy.deepcopy(before or {})})

def history(obj, field, old, meta):
    obj.setdefault('history', []).append({'field': field, 'before': copy.deepcopy(old),
                                          'reason': meta['reason'], 'actor': meta['actor'],
                                          'approval': copy.deepcopy(meta.get('approval'))})

def change(obj, field, value, meta):
    old = copy.deepcopy(obj.get(field))
    if old != value:
        history(obj, field, old, meta)
        obj[field] = value
    return old != value

def make(obj_type, payload):
    d = copy.deepcopy(payload)
    d.pop('type', None)
    if obj_type == 'topic':
        d.setdefault('summary', {'id': d['id'] + '-summary', 'text': '', 'citations': [], 'history': []})
        d.setdefault('questions', [])
        d.setdefault('subtopics', [])
    elif obj_type == 'question':
        d.setdefault('answers', [])
        d.setdefault('history', [])
        d.setdefault('currentAnswerId', None)
    elif obj_type == 'answer':
        d['state'] = 'Pending'
        d.setdefault('effect', 'answersQuestion')
        d.setdefault('citations', [])
        d.setdefault('history', [])
    elif obj_type == 'consequence':
        d['state'] = 'Pending'
        d.setdefault('dependsOn', [])
        d.setdefault('originAnswerIds', [])
        d.setdefault('affectedTopicIds', [])
    return d

def apply_one(data, operation):
    action = operation['op']
    meta = operation.get('metadata', {})
    evidence(meta)
    if action == 'add':
        parent_id, payload = operation['parent'], operation['value']
        typ = payload['type']
        pkind, parent, _, _ = item(data, parent_id)
        allowed = {'context': {'topic': ('topics',), 'consequence': ('pendingConsequences',),
                               'source': ('sources',)},
                   'topic': {'topic': ('subtopics',), 'question': ('questions',)},
                   'question': {'answer': ('answers',)}}
        require = typ in allowed.get(pkind, {})
        if not require:
            raise ContextError(f'cannot add {typ} under {pkind}')
        obj = make(typ, payload)
        if typ == 'answer':
            if not nonempty(obj.get('author')) or not nonempty(obj.get('provenance')):
                raise ContextError('answer requires author and provenance')
        parent[allowed[pkind][typ][0]].append(obj)
        record(data, 'add-' + typ, [obj['id'], parent_id], meta)
        return [obj['id']]
    if action == 'edit':
        ident = operation['id']
        kind, obj, parent, _ = item(data, ident)
        patch = operation['changes']
        allowed = {'orientation': {'text'}, 'topic': {'title'},
                   'question': {'text'}, 'summary': {'text', 'citations'},
                   'answer': {'text', 'citations'}, 'consequence': {'proposal'},
                   'source': {'uri', 'role'}}
        if not isinstance(patch, dict) or not patch or set(patch) - allowed.get(kind, set()):
            raise ContextError(f'edit {kind}: unsupported or empty fields {list(patch)}')
        if kind == 'answer' and obj['state'] in ACCEPTED:
            evidence(meta, approval=True)
        if kind == 'summary':
            evidence(meta, approval=True)  # never propagate an unapproved summary change
            for dep in operation.get('approvedConsequenceIds', []):
                k, c, *_ = item(data, dep)
                if k != 'consequence' or c['state'] != 'Approved':
                    raise ContextError(f'consequence not approved: {dep}')
        if kind == 'orientation' and obj['confirmed'] and patch.get('text', obj['text']) != obj['text']:
            # New orientation requires re-confirmation, never silently carry approval.
            change(obj, 'confirmed', False, meta)
            data['activity']['phase'] = 'awaitingOrientation'
        before = {}
        for field, value in patch.items():
            before[field] = copy.deepcopy(obj.get(field))
            change(obj, field, value, meta)
        record(data, 'edit-' + kind, [ident], meta, before)
        return [ident]
    if action == 'transition':
        ident, target = operation['id'], operation['to']
        kind, obj, parent, _ = item(data, ident)
        before = copy.deepcopy(obj)
        if kind == 'answer':
            source = obj['state']
            if target not in TRANSITIONS[source]:
                raise ContextError(f'illegal answer transition: {source} -> {target}')
            if target in ACCEPTED or target in ('Rejected', 'Absorbed', 'Incongruent', 'Incorrect'):
                evidence(meta, approval=True)
            if target == 'Absorbed':
                into = operation.get('into')
                pkind, receiving, *_ = item(data, into)
                if pkind != 'answer' or receiving not in parent['answers'] or receiving['state'] not in ACCEPTED:
                    raise ContextError('absorption requires accepted answer in same question')
                new_text = operation.get('text')
                if not nonempty(new_text):
                    raise ContextError('absorption requires integrated current answer text')
                change(receiving, 'text', new_text, meta)
                obj['absorbedInto'] = into
            elif target in ACCEPTED:
                if any(a['id'] != ident and a['state'] in ACCEPTED for a in parent['answers']):
                    raise ContextError('cannot create a second accepted answer; use absorption')
                if obj.get('effect') == 'invalidatesQuestion' and target != 'Answered':
                    raise ContextError('question invalidation requires sufficient Answered response')
                parent['currentAnswerId'] = ident
            if target in ('Incongruent', 'Incorrect'):
                new_text = operation.get('text')
                if not isinstance(new_text, str) or not new_text.startswith('No hay respuesta aún'):
                    raise ContextError('unresolved answer must begin "No hay respuesta aún"')
                change(obj, 'text', new_text, meta)
            elif target in ACCEPTED and 'text' in operation:
                change(obj, 'text', operation['text'], meta)
            change(obj, 'state', target, meta)
        elif kind == 'consequence':
            if obj['state'] != 'Pending' or target not in ('Approved', 'Rejected'):
                raise ContextError('consequence can only transition Pending -> Approved/Rejected')
            evidence(meta, approval=True)
            if target == 'Approved':
                index = visit(data)
                if any(index[dep][1]['state'] != 'Approved' for dep in obj['dependsOn']):
                    raise ContextError('dependencies must be approved before this consequence')
            obj['decision'] = copy.deepcopy(meta)
            obj['state'] = target
        elif kind == 'orientation':
            if target != 'Confirmed' or obj['confirmed']:
                raise ContextError('orientation can only transition unconfirmed -> Confirmed')
            evidence(meta, approval=True)
            change(obj, 'confirmed', True, meta)
            data['activity']['phase'] = 'exploring'
        elif kind == 'activity':
            allowed = {'exploring': {'awaitingApproval', 'closureProposed'},
                       'awaitingApproval': {'exploring', 'closureProposed'},
                       'closureProposed': {'exploring', 'closed'}}
            source = obj['phase']
            if target not in allowed.get(source, set()):
                raise ContextError(f'illegal activity transition: {source} -> {target}')
            if target == 'closed':
                evidence(meta, approval=True)
            obj['phase'] = target
        else:
            raise ContextError('transition only supports answers, consequences, orientation, activity')
        record(data, 'transition-' + kind, [ident], meta, before)
        return [ident]
    if action == 'move':
        ident, destination = operation['id'], operation['to']
        evidence(meta, approval=True)
        kind, obj, old_parent, _ = item(data, ident)
        pkind, new_parent, *_ = item(data, destination)
        if not (kind in ('topic', 'question') and pkind == 'topic'):
            raise ContextError('move only supports topic/subtopic or question into topic')
        if kind == 'topic':
            # Reject moving under itself or its descendants.
            def contained(t, wanted):
                return t['id'] == wanted or any(contained(x, wanted) for x in t['subtopics'])
            if contained(obj, destination):
                raise ContextError('cannot move topic into its descendant')
            bucket = 'subtopics'
            old_bucket = 'topics' if old_parent is data else 'subtopics'
        else:
            bucket = old_bucket = 'questions'
        old_parent[old_bucket].remove(obj)
        new_parent[bucket].append(obj)
        record(data, 'move-' + kind, [ident, destination], meta, {'parentId': old_parent['id']})
        return [ident]
    raise ContextError(f'unknown operation: {action}')

def run_mutation(path, operations, expected, dry_run):
    with lock(path):
        before = load(path)
        if expected is None:
            raise ContextError('mutation requires --expected-revision')
        if expected != before['revision']:
            raise ContextError(f'stale revision: expected {expected}, actual {before["revision"]}')
        data = copy.deepcopy(before)
        data['previousRevision'] = before['revision']
        data['revision'] += 1
        affected = []
        for op in operations:
            affected.extend(apply_one(data, op))
        validate(data, before)
        if not dry_run:
            atomic_save(path, data)
        return {'ok': True, 'dryRun': dry_run, 'revision': data['revision'],
                'previousRevision': before['revision'], 'affectedIds': list(dict.fromkeys(affected))}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    init = sub.add_parser('init'); init.add_argument('file'); init.add_argument('--orientation', required=True)
    for cmd in ('get', 'list', 'search', 'tree', 'references', 'backlinks', 'history',
                'add', 'edit', 'transition', 'move', 'apply'):
        s = sub.add_parser(cmd)
        s.add_argument('file')
        if cmd in ('get', 'references', 'backlinks', 'history', 'edit', 'transition', 'move'):
            s.add_argument('id')
        if cmd in ('get',): s.add_argument('--expand', action='store_true')
        if cmd in ('list',):
            s.add_argument('--type'); s.add_argument('--state'); s.add_argument('--topic')
        if cmd == 'search': s.add_argument('--text', required=True)
        if cmd in ('add',): s.add_argument('parent'); s.add_argument('--input', required=True)
        if cmd in ('edit', 'transition', 'move', 'apply'): s.add_argument('--input', required=True)
        if cmd in ('transition', 'move'): s.add_argument('--to', required=True)
        if cmd in ('add', 'edit', 'transition', 'move', 'apply'):
            s.add_argument('--expected-revision', type=int, required=True)
            s.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    try:
        if a.command == 'init':
            path = Path(a.file)
            if path.exists():
                raise ContextError('init will not overwrite existing context')
            ident = 'ctx-' + uuid.uuid4().hex
            data = {'schemaVersion':'1.0.0', 'id':ident, 'contextId':ident, 'revision':0,
                    'previousRevision':None, 'activity':{'id':'activity-'+uuid.uuid4().hex,
                    'phase':'awaitingOrientation'},
                    'orientation':{'id':'orientation-'+uuid.uuid4().hex,'text':a.orientation,
                    'confirmed':False,'history':[]}, 'topics':[], 'pendingConsequences':[],
                    'events':[], 'sources':[]}
            validate(data)
            atomic_save(path, data)
            emit({'ok':True, 'contextId':ident,'revision':0,
                  'orientationId':data['orientation']['id'], 'activityId':data['activity']['id']})
            return
        data = load(a.file)
        index = visit(data)
        if a.command == 'get':
            kind, obj, *_ = item(data, a.id)
            emit({'type':kind, 'value':projection(kind, obj, a.expand)})
        elif a.command == 'list':
            out = []
            for ident, (kind, obj, parent, topic) in index.items():
                if a.type and kind != a.type: continue
                state = derive(obj) if kind == 'question' else obj.get('state')
                if a.state and state != a.state: continue
                if a.topic and (topic or {}).get('id') != a.topic: continue
                out.append({'id':ident, 'type':kind, 'state':state,
                            'label':obj.get('title',obj.get('text',obj.get('proposal','')))[:100]})
            emit(out)
        elif a.command == 'search':
            query = a.text.casefold()
            emit([{'id':ident, 'type':kind, 'snippet':str(obj.get('text',
                 obj.get('title',obj.get('proposal',''))))[:160]}
                  for ident,(kind,obj,_,_) in index.items()
                  if query in str(obj.get('text', obj.get('title',obj.get('proposal','')))).casefold()])
        elif a.command == 'tree':
            def tree(t):
                return {'id':t['id'],'title':t['title'],
                        'questions':[{'id':q['id'], 'state':derive(q)} for q in t['questions']],
                        'subtopics':[tree(x) for x in t['subtopics']]}
            emit([tree(t) for t in data['topics']])
        elif a.command == 'references':
            kind, obj, *_ = item(data,a.id)
            emit([{'id':r, 'type':index[r][0]} for r in refs(kind, obj)])
        elif a.command == 'backlinks':
            item(data,a.id)
            emit([{'id':ident,'type':kind} for ident,(kind,obj,_,_) in index.items()
                  if a.id in refs(kind,obj)])
        elif a.command == 'history':
            kind, obj, *_ = item(data,a.id)
            emit({'id':a.id,'history':obj.get('history', []),
                  'events':[projection('event',ev,True) for ev in data['events']
                            if a.id in ev['targetIds']]})
        else:
            if a.command == 'apply':
                payload = read_input(a.input)
                operations = payload['operations']
            else:
                payload = read_input(a.input)
                if a.command == 'add':
                    op = {'op':'add','parent':a.parent,'value':payload['value'],
                          'metadata':payload['metadata']}
                elif a.command == 'edit':
                    op = {'op':'edit','id':a.id,'changes':payload['changes'],
                          'metadata':payload['metadata'],
                          'approvedConsequenceIds':payload.get('approvedConsequenceIds',[])}
                else:
                    op = {'op':a.command,'id':a.id,'to':a.to,'metadata':payload['metadata']}
                    for extra in ('text','into'): 
                        if extra in payload: op[extra] = payload[extra]
                operations = [op]
            emit(run_mutation(a.file,operations,a.expected_revision,a.dry_run))
    except (ContextError, KeyError, ValueError, OSError, json.JSONDecodeError) as ex:
        emit({'ok':False,'error':str(ex)})
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
