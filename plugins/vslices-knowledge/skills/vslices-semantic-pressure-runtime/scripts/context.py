#!/usr/bin/env python3
"""Granular Semantic Pressure JSON CLI; stdlib-only; JSON output for agents."""
import argparse
import copy
import json
import sys
import uuid
from pathlib import Path
from context_model import (ContextError, ACCEPTED, TRANSITIONS, evidence,
                           nonempty, visit, validate, derive, refs, load, requires_approval,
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
        if requires_approval('edit',kind,obj):
            evidence(meta, approval=True)
        if kind == 'summary':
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
            if requires_approval('transition',kind,obj,target):
                evidence(meta, approval=True)
            if target == 'Absorbed':
                into = operation.get('into')
                pkind, receiving, *_ = item(data, into)
                if pkind != 'answer' or receiving not in parent['answers'] or receiving['state'] not in ACCEPTED:
                    raise ContextError('absorption requires accepted answer in same question',
                        code='precondition_unsatisfied',requirements=['into: accepted answer in same question'])
                new_text = operation.get('text')
                if not nonempty(new_text):
                    raise ContextError('absorption requires integrated current answer text',
                        code='parameter_required',requirements=['text: integrated current answer text'])
                change(receiving, 'text', new_text, meta)
                obj['absorbedInto'] = into
            elif target in ACCEPTED:
                if any(a['id'] != ident and a['state'] in ACCEPTED for a in parent['answers']):
                    raise ContextError('cannot create a second accepted answer; use absorption',
                        code='precondition_unsatisfied',requirements=['resolve the existing accepted answer or use absorption'])
                if obj.get('effect') == 'invalidatesQuestion' and target != 'Answered':
                    raise ContextError('question invalidation requires sufficient Answered response',
                        code='precondition_unsatisfied',requirements=['state must be Answered for invalidation'])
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
            evidence(meta, approval=requires_approval('transition',kind,obj,target))
            if target == 'Approved':
                index = visit(data)
                if any(index[dep][1]['state'] != 'Approved' for dep in obj['dependsOn']):
                    raise ContextError('dependencies must be approved before this consequence',
                        code='precondition_unsatisfied',requirements=['approve dependencies first'])
            obj['decision'] = copy.deepcopy(meta)
            obj['state'] = target
        elif kind == 'orientation':
            if target != 'Confirmed' or obj['confirmed']:
                raise ContextError('orientation can only transition unconfirmed -> Confirmed')
            evidence(meta, approval=requires_approval('transition',kind,obj,target))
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
                evidence(meta, approval=requires_approval('transition',kind,obj,target))
            obj['phase'] = target
        else:
            raise ContextError('transition only supports answers, consequences, orientation, activity')
        record(data, 'transition-' + kind, [ident], meta, before)
        return [ident]
    if action == 'move':
        ident, destination = operation['id'], operation['to']
        kind, obj, old_parent, _ = item(data, ident)
        evidence(meta, approval=requires_approval('move',kind,obj))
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

def operation_candidates(data, entity_id=None, operation=None, destination=None):
    """Build read-only probes; apply_one remains the source of execution rules."""
    index = visit(data)
    if entity_id:
        if entity_id not in index:
            raise ContextError(f'unknown id: {entity_id}')
        entities = [entity_id]
    else:
        entities = [ident for ident, (kind, *_rest) in index.items() if kind != 'event']
    base = {'actor': 'operations-query', 'reason': 'read-only availability probe'}
    # Never manufacture approval in a query. A failed probe reports it as a
    # requirement while the mutation path still checks the real supplied data.
    probe_meta = base
    out = []
    def add(ident, label, op):
        if operation is None or operation == label:
            out.append((ident, label, op))
    for ident in entities:
        kind, obj, parent, _topic = index[ident]
        if kind == 'context':
            for typ in ('topic', 'consequence', 'source'):
                value = {'type': typ, 'id': '__availability_probe__'}
                value.update({'title':'Probe'} if typ == 'topic' else
                             {'proposal':'Probe'} if typ == 'consequence' else
                             {'uri':'probe:', 'role':'probe'})
                add(ident, f'add:{typ}', {'op':'add','parent':ident,'value':value,'metadata':base})
        if kind == 'topic':
            for typ in ('topic', 'question'):
                value = {'type':typ,'id':'__availability_probe__',
                         'title':'Probe'} if typ == 'topic' else {
                         'type':'question','id':'__availability_probe__','text':'Probe'}
                add(ident, f'add:{typ}', {'op':'add','parent':ident,'value':value,'metadata':base})
        if kind == 'question':
            add(ident, 'add:answer', {'op':'add','parent':ident,'value':{
                'type':'answer','id':'__availability_probe__','text':'Probe',
                'author':'availability-query','provenance':'availability-probe'},'metadata':base})
        edit_fields = {'orientation': {'text': obj.get('text')}, 'topic': {'title':'Probe'},
            'question': {'text':'Probe'}, 'summary': {'text':obj.get('text','')},
            'answer': {'text':obj.get('text','')}, 'consequence': {'proposal':'Probe'},
            'source': {'uri':obj.get('uri'), 'role':obj.get('role')}}
        if kind in edit_fields:
            meta = probe_meta if (kind == 'summary' or kind == 'answer' and obj['state'] in ACCEPTED) else base
            add(ident, 'edit', {'op':'edit','id':ident,'changes':edit_fields[kind],
                                'metadata':meta,'approvedConsequenceIds':[]})
        if kind == 'answer':
            for target in sorted(TRANSITIONS[obj['state']]):
                op = {'op':'transition','id':ident,'to':target,'metadata':probe_meta}
                if target == 'Absorbed':
                    receiving = next((a for a in parent['answers'] if a['id'] != ident and a['state'] in ACCEPTED), None)
                    if receiving:
                        op.update({'into':receiving['id'],'text':receiving['text'] + ' (probe)'})
                    else:
                        op.update({'into':'__missing_accepted_answer__','text':'Probe integrated text'})
                if target in ('Incongruent','Incorrect'):
                    op['text'] = 'No hay respuesta aún. Probe.'
                add(ident, f'transition:{target}', op)
        elif kind == 'consequence':
            for target in (('Approved','Rejected') if obj['state'] == 'Pending' else ()):
                add(ident, f'transition:{target}', {'op':'transition','id':ident,'to':target,'metadata':probe_meta})
        elif kind == 'orientation' and not obj['confirmed']:
            add(ident, 'transition:Confirmed', {'op':'transition','id':ident,'to':'Confirmed','metadata':probe_meta})
        elif kind == 'activity':
            allowed = {'exploring':('awaitingApproval','closureProposed'),
                       'awaitingApproval':('exploring','closureProposed'),
                       'closureProposed':('exploring','closed')}
            for target in allowed.get(obj['phase'], ()):
                add(ident, f'transition:{target}', {'op':'transition','id':ident,'to':target,'metadata':probe_meta})
        if kind in ('topic','question'):
            destinations = [i for i,(k,_o,*_r) in index.items() if k == 'topic' and i != ident
                            and (destination is None or i == destination)]
            for destination_id in destinations:
                add(ident, 'move', {'op':'move','id':ident,'to':destination_id,'metadata':probe_meta})
    return out

def query_operations(data, entity_id=None, operation=None, projection='operational', destination=None):
    index = visit(data)
    operations = []
    for ident, label, candidate in operation_candidates(data, entity_id, operation, destination):
        try:
            apply_one(copy.deepcopy(data), candidate)
            status, requirements, authorization = 'available', [], 'none'
        except ContextError as exc:
            status, requirements, authorization = classify_operation_error(exc)
        kind, obj, _parent, _topic = index[ident]
        if label == 'transition:Absorbed' and isinstance(_parent, dict):
            if not any(a['id'] != ident and a['state'] in ACCEPTED for a in _parent['answers']):
                requirements.append({'code':'accepted_answer_required','parameter':'into',
                    'message':'requires an accepted answer in the same question'})
                status='conditional'
            requirements.append({'code':'integrated_text_required','parameter':'text',
                'message':'integrated current answer text must be supplied at execution'})
        if label == 'transition:Approved' and kind == 'consequence':
            pending = [dep for dep in obj.get('dependsOn', [])
                       if index[dep][1]['state'] != 'Approved']
            if pending:
                requirements.append({'code':'dependencies_pending','ids':pending})
        state = derive(obj) if kind == 'question' else obj.get('state', obj.get('phase', obj.get('confirmed')))
        arguments = {k:copy.deepcopy(v) for k,v in candidate.items() if k != 'metadata'}
        missing = ['metadata.actor', 'metadata.reason']
        if candidate['op'] == 'add':
            typ = candidate['value']['type']
            arguments['value'] = {'type':typ}
            missing.extend(['value.id'] + (['value.title'] if typ == 'topic' else
                ['value.text'] if typ == 'question' else ['value.proposal'] if typ == 'consequence' else
                ['value.uri','value.role'] if typ == 'source' else ['value.text','value.author','value.provenance']))
        elif candidate['op'] == 'edit':
            arguments.pop('changes',None)
            missing.append('changes')
        if candidate['op'] == 'transition' and candidate.get('to') == 'Absorbed':
            arguments.pop('text',None)
            if not any(a['id'] != ident and a['state'] in ACCEPTED for a in _parent['answers']):
                arguments.pop('into', None)
                missing.append('into')
            missing.append('text')
        if candidate['op'] == 'transition' and candidate.get('to') in ('Incongruent','Incorrect'):
            arguments.pop('text',None); missing.append('text')
        requires_approval=authorization_required(candidate,kind,obj)
        if requires_approval:
            authorization='human_approval'
            missing.append('metadata.approval')
        if projection == 'compact':
            operations.append({'entityId':ident,'entityType':kind,'entityState':state,
                'operation':label,'status':status,'missing':missing,'authorization':authorization,
                'requirements':requirements})
            continue
        parameters = operation_parameters(candidate, kind, obj, index)
        operations.append({'entityId':ident,'entityType':kind,'entityState':state,
            'operation':label,'command':candidate['op'],'arguments':arguments,
            'parameters':parameters,'missing':missing,'status':status,
            'authorization':authorization,'requirements':requirements})
    return {'revision':data['revision'],'entityId':entity_id,'operations':operations}

def classify_operation_error(error):
    if error.code == 'authorization_required':
        return 'conditional',[{'code':error.code,'parameter':r} for r in error.requirements],error.authorization
    if error.code in ('precondition_unsatisfied','parameter_required'):
        return 'conditional',[{'code':error.code,'message':r} for r in error.requirements],'none'
    return 'unavailable',[{'code':error.code}],'none'

def operation_parameters(candidate, kind, obj, index):
    action=candidate['op']; params=[]
    def field(path, typ, required=True, allowed=None, when=None, properties=None):
        item={'path':path,'type':typ,'required':required}
        if allowed is not None: item['allowedValues']=allowed
        if when: item['when']=when
        if properties: item['properties']=properties
        params.append(item)
    if action=='add':
        typ=candidate['value']['type']
        field('parent','string')
        field('value','object',properties=['type','id'] + (['title'] if typ=='topic' else
            ['text'] if typ in ('question','answer') else ['proposal'] if typ=='consequence' else ['uri','role']))
        field('value.type','string',allowed=[typ]);field('value.id','string')
        required_fields={'topic':['title'],'question':['text'],'answer':['text','author','provenance'],
                         'consequence':['proposal'],'source':['uri','role']}[typ]
        for path in required_fields: field('value.'+path,'string')
        if typ=='answer': field('value.effect','string',required=False,allowed=['answersQuestion','invalidatesQuestion'])
        if typ in ('answer','question'): field('value.citations','array',required=False)
    elif action=='edit':
        fields={'orientation':['text'],'topic':['title'],'question':['text'],'summary':['text','citations'],
                'answer':['text','citations'],'consequence':['proposal'],'source':['uri','role']}[kind]
        field('id','string');field('changes','object',properties=fields)
        for name in fields: field('changes.'+name,'array' if name=='citations' else 'string',required=False)
        field('approvedConsequenceIds','array',required=False,when='approved consequences referenced by the edit')
    elif action=='transition':
        field('id','string');
        allowed=sorted(TRANSITIONS[obj['state']]) if kind=='answer' else (['Approved','Rejected'] if kind=='consequence' else ['Confirmed'] if kind=='orientation' else sorted({'exploring':['awaitingApproval','closureProposed'],'awaitingApproval':['exploring','closureProposed'],'closureProposed':['exploring','closed']}.get(obj['phase'],[])))
        field('to','string',allowed=allowed)
        if candidate.get('to')=='Absorbed':
            parent=index[candidate['id']][2]
            receivers=[a['id'] for a in parent['answers'] if a['id']!=candidate['id'] and a['state'] in ACCEPTED]
            field('into','string',allowed=receivers,when='accepted answer in same question')
            field('text','string',when='integrated current answer')
        if candidate.get('to') in ('Incongruent','Incorrect'): field('text','string',when='must begin No hay respuesta aún')
    elif action=='move':
        field('id','string');field('to','string',allowed=[candidate['to']])
    field('metadata','object',properties=['actor','reason','approval'])
    field('metadata.actor','string');field('metadata.reason','string')
    if authorization_required(candidate,kind,obj):
        field('metadata.approval','object',when='human approval',properties=['by','reference'])
        field('metadata.approval.by','string');field('metadata.approval.reference','string')
    return params

def authorization_required(candidate,kind,obj):
    return requires_approval(candidate['op'],kind,obj,candidate.get('to'))

def run_mutation(path, operations, expected, dry_run, result_mode='compact'):
    with lock(path):
        before = load(path)
        if expected is None:
            raise ContextError('mutation requires --expected-revision',code='parameter_required',
                requirements=['--expected-revision'])
        if expected != before['revision']:
            raise ContextError(f'stale revision: expected {expected}, actual {before["revision"]}',
                code='revision_conflict',requirements=['reload current context and reconsider operation'])
        data = copy.deepcopy(before)
        data['previousRevision'] = before['revision']
        data['revision'] += 1
        affected = []
        for op in operations:
            affected.extend(apply_one(data, op))
        validate(data, before)
        if not dry_run:
            atomic_save(path, data)
        index=visit(data)
        result = {'ok': True, 'dryRun': dry_run, 'persisted': not dry_run,
                'revision': data['revision'], 'previousRevision': before['revision'],
                'affectedIds': list(dict.fromkeys(affected))}
        result['states'] = {ident: (derive(index[ident][1]) if index[ident][0] == 'question'
                          else index[ident][1].get('state', index[ident][1].get('phase')))
                            for ident in result['affectedIds'] if ident in index}
        if result_mode == 'full':
            result['context'] = data
        return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    init = sub.add_parser('init'); init.add_argument('file'); init.add_argument('--orientation', required=True)
    for cmd in ('get', 'list', 'search', 'tree', 'references', 'backlinks', 'history', 'operations',
                'add', 'edit', 'transition', 'move', 'apply'):
        s = sub.add_parser(cmd)
        s.add_argument('file')
        if cmd in ('get', 'references', 'backlinks', 'history', 'edit', 'transition', 'move'):
            s.add_argument('id')
        if cmd == 'operations':
            s.add_argument('id', nargs='?'); s.add_argument('--operation'); s.add_argument('--to',dest='destination')
        if cmd == 'get': s.add_argument('--expand', action='store_true')
        if cmd in ('get', 'operations'):
            s.add_argument('--projection', choices=('compact','operational','full'), default=None)
        if cmd in ('add','edit','transition','move','apply'):
            s.add_argument('--result', choices=('compact','full'), default='compact')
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
            level = a.projection or ('full' if a.expand else 'compact')
            result = {'type':kind,'value':projection(kind,obj,level == 'full')}
            if level == 'operational':
                result['operations'] = query_operations(data,a.id)['operations']
            emit(result)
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
        elif a.command == 'operations':
            result = query_operations(data, a.id, a.operation,a.projection or 'operational',a.destination)
            emit(result)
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
            emit(run_mutation(a.file,operations,a.expected_revision,a.dry_run,a.result))
    except (ContextError, KeyError, ValueError, OSError, json.JSONDecodeError) as ex:
        if isinstance(ex,ContextError):
            emit({'ok':False,'code':ex.code,'requirements':ex.requirements,
                  'authorization':ex.authorization,'error':str(ex)})
        elif isinstance(ex,OSError):
            emit({'ok':False,'code':'io_error','requirements':[],'authorization':'none','error':str(ex)})
        else:
            emit({'ok':False,'code':'invalid_input','requirements':[],'authorization':'none','error':str(ex)})
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
