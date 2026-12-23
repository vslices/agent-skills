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

STATES = ('Pending', 'Rejected', 'Partial', 'Defined', 'Incongruent', 'Incorrect', 'Absorbed')
ACCEPTED = ('Partial', 'Defined')
QUESTION_STATES = ('InvalidElement', 'Defined', 'Partial', 'IncorrectInterpretation', 'Incongruent', 'Pending', 'Undefined')
CONSEQUENCE_STATES = ('Pending', 'Approved', 'Rejected')
TRANSITIONS = {
    'Pending': {'Rejected', 'Partial', 'Defined', 'Absorbed'},
    'Rejected': set(),
    'Absorbed': set(),
    'Partial': {'Partial', 'Defined', 'Incongruent', 'Incorrect'},
    'Defined': {'Partial', 'Defined', 'Incongruent', 'Incorrect'},
    'Incongruent': {'Incorrect', 'Partial', 'Defined'},
    'Incorrect': {'Partial', 'Defined'},
}

class ContextError(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise ContextError(message)

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def evidence(meta, approval=False):
    require(isinstance(meta, dict) and nonempty(meta.get('actor')) and nonempty(meta.get('reason')),
            'change requires metadata with nonempty actor and reason')
    if approval:
        require(isinstance(meta.get('approval'), dict)
                and nonempty(meta['approval'].get('by'))
                and nonempty(meta['approval'].get('reference')),
                'this change requires approval {by, reference}; presence is not authentication')

def derive(question):
    answers = question['interpretations']
    accepted = [a for a in answers if a['state'] in ACCEPTED]
    if accepted:
        a = accepted[0]
        if a.get('effect', 'definesElement') == 'invalidatesElement':
            return 'InvalidElement'  # validation requires state Defined for this effect
        return a['state']
    current = next((a for a in answers if a['id'] == question.get('currentInterpretationId')), None)
    if current and current['state'] == 'Incorrect':
        return 'IncorrectInterpretation'
    if current and current['state'] == 'Incongruent':
        return 'Incongruent'
    if any(a['state'] == 'Pending' for a in answers):
        return 'Pending'
    return 'Undefined'


MODEL_KIND = 'system-realizations'
ELEMENT_KINDS = ["scope","space","point","feature","capability","contract","condition","semanticGroup","solutionUnit","relation"]

VALUE_FIELDS = {"scope":{"name":"string","purpose":"string","limits":"array","extent":"string"},"space":{"name":"string","meaning":"string","parts":"array","limits":"array"},"point":{"name":"string","meaning":"string","characteristics":"array"},"feature":{"name":"string","intention":"string","inputs":"array","outputs":"array","behavior":"string","conditions":"array","guarantees":"array"},"capability":{"name":"string","need":"string","operations":"array","guarantees":"array"},"contract":{"name":"string","commitments":"array","conditions":"array","guarantees":"array"},"condition":{"name":"string","meaning":"string"},"semanticGroup":{"name":"string","purpose":"string","justification":"string"},"solutionUnit":{"name":"string","responsibilities":"array","authority":"string","justification":"string"},"relation":{"from":"string","predicate":"string","to":"string","justification":"string"}}

def validate_value(kind, value):
    fields = VALUE_FIELDS[kind]
    require(not set(value)-set(fields), 'unknown semantic field')
    for key, val in value.items():
        require(nonempty(val) if fields[key]=='string' else isinstance(val,list) and all(nonempty(x) for x in val), 'invalid semantic field: '+key)

def visit(data):
    index = {}
    def add(kind, obj, parent=None):
        ident = obj.get('id')
        require(nonempty(ident) and ident not in index, 'missing or duplicate id')
        index[ident] = (kind, obj, parent)
    add('context', data)
    for k in ('orientation', 'activity'):
        add(k, data[k], data)
    for k, bucket in [('element','elements'),('question','openQuestions'),('consequence','pendingConsequences'),('event','events'),('source','sources')]:
        for obj in data[bucket]:
            add(k, obj, data)
            if k == 'element':
                for a in obj['interpretations']:
                    add('interpretation', a, obj)
    return index

def refs(kind, obj):
    if kind == 'interpretation':
        return obj['citations'] + obj['provenance'] + ([obj['absorbedInto']] if obj.get('absorbedInto') else [])
    if kind == 'question':
        return obj['elementIds']
    if kind == 'consequence':
        return obj['originInterpretationIds'] + obj['affectedElementIds'] + obj['dependsOn']
    if kind == 'event':
        return obj['targetIds']
    return []

def validate(data, previous=None):
    from external_provenance import validate_external_sources
    try:
        validate_external_sources(data.get('sources', []))
    except ValueError as exc:
        raise ContextError(str(exc)) from exc
    require(data['schemaVersion']=='1.0.0' and data['id']==data['contextId'], 'invalid context identity')
    require(data['kind']==MODEL_KIND, 'wrong model kind')
    require(type(data['revision']) is int and data['revision']>=0, 'invalid revision')
    require(data['previousRevision']==(data['revision']-1 if data['revision'] else None), 'invalid previous revision')
    index=visit(data)
    for ident,(kind,obj,parent) in index.items():
        for ref in refs(kind,obj):
            require(ref in index, 'dangling reference: '+str(ref))
        if kind=='consequence':
            require(obj['state'] in CONSEQUENCE_STATES, 'invalid consequence state')
            for field, expected in [('originInterpretationIds','interpretation'),('affectedElementIds','element'),('dependsOn','consequence')]:
                require(all(index[r][0]==expected and r!=ident for r in obj[field]), 'invalid consequence reference')
            if obj['state']!='Pending':
                evidence(obj.get('decision'),True)
            if obj['state']=='Approved':
                require(all(index[r][1]['state']=='Approved' for r in obj['dependsOn']), 'unapproved dependencies')
        if kind=='element':
            require(obj['kind'] in ELEMENT_KINDS, 'invalid element kind')
            accepted=[a for a in obj['interpretations'] if a['state'] in ACCEPTED]
            current=obj['currentInterpretationId']
            require(current is None or any(a['id']==current for a in obj['interpretations']), 'invalid current interpretation')
            require(len(accepted)<=1 and (not accepted or current==accepted[0]['id']), 'conflicting accepted interpretations')
        if kind=='interpretation':
            require(obj['state'] in STATES and obj['effect'] in ('definesElement','invalidatesElement'), 'invalid interpretation')
            require(isinstance(obj['value'],dict) and nonempty(obj['author']), 'invalid value or author')
            require(obj['effect']!='invalidatesElement' or obj['state']!='Partial', 'partial invalidation')
            require(all(index[r][0]=='source' for r in obj['provenance']), 'invalid provenance')
            if obj['state']=='Absorbed':
                target=index.get(obj.get('absorbedInto'))
                require(target and target[0]=='interpretation' and target[2] is parent and target[1] is not obj, 'invalid absorption')
            if obj['effect']=='definesElement':
                validate_value(parent['kind'], obj['value'])
                if obj['state']=='Defined':
                    require(bool(obj['value']), 'empty defined value')
            if parent['kind']=='relation' and obj['effect']=='definesElement':
                v=obj['value']
                for key in ('from','to'):
                    if key in v:
                        require(v[key] in index and index[v[key]][0]=='element', 'invalid relation endpoint')
                if obj['state']=='Defined':
                    require(all(nonempty(v.get(k)) for k in ('from','to','predicate','justification')), 'incomplete relation')
    if previous is not None:
        require(data['revision']==previous['revision']+1 and data['id']==previous['id'], 'invalid revision lineage')
        require(data['events'][:len(previous['events'])]==previous['events'], 'event history rewritten')
        recent=data['events'][len(previous['events']):]
        require(recent and all(e['revision']==data['revision'] for e in recent), 'missing revision events')
        for ident,(kind,old,parent) in visit(previous).items():
            require(ident in index and index[ident][0]==kind, 'deleted or retyped identity')
            new=index[ident][1]
            if kind=='element':
                require(old['kind']==new['kind'], 'element kind changed')
            if kind=='interpretation':
                require(new['history'][:len(old['history'])]==old['history'], 'history rewritten')
                if old['state']!=new['state']:
                    require(new['state'] in TRANSITIONS[old['state']], 'illegal transition')
                for field in ('state','value','effect','citations','provenance'):
                    if old[field]!=new[field]:
                        require(any(h['field']==field and h['before']==old[field] for h in new['history'][len(old['history']):]), 'missing history')
                        if old['state']!='Pending' or field=='state':
                            require(any(ident in e['targetIds'] and e['metadata'].get('approval') for e in recent), 'missing approval')
    return index

def load(path):
    with open(path, encoding='utf-8') as f:
        data=json.load(f)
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
