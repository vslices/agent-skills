"""DS-06: experimental JSON snapshots of the same authoring instances.

Storage shape and lossless round trips, not cross-artifact or semantic validation.
"""
from copy import deepcopy
import fcntl
import json
import math
import os
from pathlib import Path
import re
import tempfile

SCHEMA_VERSION = '1.0.0'


def require(condition, message='invalid-instance-shape'):
    if not condition:
        raise ValueError(message)


def fields(obj, required, optional=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys()
            and obj.keys() <= set(required) | set(optional))


def text(value):
    require(isinstance(value, str) and bool(value.strip()))


def sequence(value, check):
    require(isinstance(value, list))
    for item in value:
        check(item)


def json_value(value):
    """Reject Python-only values that JSON would silently coerce."""
    if type(value) is dict:
        for k, v in value.items():
            require(type(k) is str, 'non-json-key')
            json_value(v)
    elif type(value) is list:
        for v in value:
            json_value(v)
    else:
        require(value is None or type(value) in (str, int, bool, float), 'non-json-value')
        if type(value) is float:
            require(math.isfinite(value), 'non-finite-number')


def source(item):
    # Exact pointer resolution and source authority are not storage operations.
    require(isinstance(item, dict))
    text(item.get('kind'))
    text(item.get('locator'))


def sources(items, *, empty=False):
    require(isinstance(items, list) and (empty or bool(items)))
    sequence(items, source)


def tags(items):
    require(isinstance(items, list), 'invalid-tags')
    for item in items:
        text(item)
        require(item == item.strip(), 'invalid-tag-whitespace')
    require(len(set(items)) == len(items), 'duplicate-tag')


def fragment(item):
    fields(item, ('id', 'text', 'sources'), ('structured',))
    text(item['id'])
    text(item['text'])
    sources(item['sources'])
    if 'structured' in item:
        block = item['structured']
        fields(block, ('format', 'entries'), ('profile',))
        if 'profile' in block:
            from grid_profile import PROFILE
            require(block['profile'] == PROFILE, 'unknown-structured-profile')
        require(block['format'] == 'json-excerpts-v1', 'unknown-structured-format')
        require(isinstance(block['entries'], list) and bool(block['entries']), 'structured-entries-required')
        used = set()
        for entry in block['entries']:
            fields(entry, ('sourceIndex', 'value'))
            n = entry['sourceIndex']
            require(type(n) is int and 0 <= n < len(item['sources']) and n not in used,
                    'invalid-structured-source-index')
            used.add(n)
            require(item['sources'][n]['kind'] in ('json', 'semantic-pressure',
                    'work-semantics-modeling', 'system-realizations-modeling'),
                    'structured-json-source-required')
            json_value(entry['value'])
        if 'profile' in block:
            from grid_profile import identify
            identify(item)


def answer(item):
    fields(item, ('id', 'fragments'))
    text(item['id'])
    require(bool(item['fragments']))
    sequence(item['fragments'], fragment)


def limitation(item):
    fields(item, ('status', 'reason', 'sources'), ('positions',))
    require(item['status'] in ('partial', 'unknown', 'conflicting', 'not-applicable'))
    text(item['reason'])
    sources(item['sources'], empty=item['status'] == 'conflicting')
    if item['status'] == 'conflicting':
        require(isinstance(item.get('positions'), list) and len(item['positions']) >= 2)
        for position in item['positions']:
            fields(position, ('text', 'sources'))
            text(position['text'])
            sources(position['sources'])
    else:
        require('positions' not in item)


def question(item, kind):
    optional = {'limitation'} | ({'definitionId'} if kind == 'path' else {'answer'})
    fields(item, ('id', 'text', 'reason', 'parent'), optional)
    for k in ('id', 'text', 'reason'):
        text(item[k])
    if item['parent'] is not None:
        text(item['parent'])
    if 'definitionId' in item:
        text(item['definitionId'])
    if 'answer' in item:
        answer(item['answer'])
    if 'limitation' in item:
        limitation(item['limitation'])


def point(item):
    fields(item, ('id', 'questionId', 'label', 'sources'), ('targetId',))
    for k in ('id', 'questionId', 'label'):
        text(item[k])
    if 'targetId' in item:
        text(item['targetId'])
    sources(item['sources'])


def connection(item):
    fields(item, ('id', 'from', 'to', 'relation', 'sources'))
    for k in ('id', 'from', 'to', 'relation'):
        text(item[k])
    sources(item['sources'])


def reference(item):
    fields(item, ('id', 'from', 'to', 'relation', 'reason', 'sources'))
    for k in ('id', 'relation', 'reason'):
        text(item[k])
    for k in ('from', 'to'):
        node = item[k]
        fields(node, ('artifactId', 'kind', 'nodeId'))
        text(node['artifactId'])
        text(node['nodeId'])
        require(node['kind'] in ('artifact', 'question', 'answer', 'fragment', 'point', 'connection'))
    sources(item['sources'])


def responsibility(item, kind):
    require(isinstance(item, dict))
    required = set() if kind == 'path' else {'target'}
    typed = 'type' in item
    required |= {'type', 'definition'} if typed else {'typelessReason'}
    if kind != 'nexus':
        required.add('question')
    elif not typed:
        required.add('purpose')
    fields(item, required)
    if 'target' in item:
        text(item['target'])
    if typed:
        text(item['type'])
        definition = item['definition']
        fields(definition, ('path', 'blob'))
        text(definition['path'])
        require(isinstance(definition['blob'], str) and re.fullmatch('[0-9a-f]{40}', definition['blob']))
    else:
        text(item['typelessReason'])
    if 'question' in item:
        q = item['question']
        fields(q, ('id', 'text') if typed else ('text',))
        for value in q.values():
            text(value)
    if 'purpose' in item:
        text(item['purpose'])


def validate(instance, *, persisted=True):
    """Check storage shape; no registry, inventory, source or graph traversal."""
    json_value(instance)
    require(isinstance(instance, dict) and isinstance(instance.get('artifact'), dict))
    artifact = instance['artifact']
    kind = artifact.get('kind')
    require(kind in ('document', 'nexus', 'path'))
    required = {'artifact', 'responsibility', 'continuity', 'questions', 'references'}
    optional = {'tags'}
    if persisted:
        required |= {'schemaVersion', 'revision'}
    if kind != 'nexus':
        required.add('rootId')
        optional.add('rootLimitation')
        text(instance.get('rootId'))
    if kind == 'document':
        optional.add('rootAnswer')
    if kind == 'path':
        required |= {'points', 'connections'}
    fields(instance, required, optional)
    if 'tags' in instance:
        tags(instance['tags'])
    if persisted:
        require(instance['schemaVersion'] == SCHEMA_VERSION, 'unsupported-instance-version')
        require(type(instance['revision']) is int and instance['revision'] >= 1, 'invalid-revision')
    fields(artifact, ('id', 'kind', 'targetIds' if kind == 'path' else 'targetId'))
    text(artifact['id'])
    if kind == 'path':
        sequence(artifact['targetIds'], text)
        sequence(instance['points'], point)
        sequence(instance['connections'], connection)
    else:
        text(artifact['targetId'])
    text(instance['continuity'])
    responsibility(instance['responsibility'], kind)
    sequence(instance['questions'], lambda q: question(q, kind))
    sequence(instance['references'], reference)
    if 'rootAnswer' in instance:
        answer(instance['rootAnswer'])
    if 'rootLimitation' in instance:
        limitation(instance['rootLimitation'])


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, 'duplicate-json-key')
        result[k] = v
    return result


def decode(raw):
    instance = json.loads(raw, object_pairs_hook=unique_pairs)
    validate(instance)
    return instance


def encode(instance):
    validate(instance)
    return json.dumps(instance, ensure_ascii=False, sort_keys=True,
                      indent=2, allow_nan=False) + '\n'


def load(path):
    """Read only this artifact. Do not regenerate IDs or require source files."""
    return decode(Path(path).read_text(encoding='utf-8'))


def _atomic_write(path, raw):
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def save(path, instance, *, previous=None):
    """Create, or replace one snapshot against the exact previously loaded instance.

    Return the saved instance with persistence metadata; do not mutate the caller.
    Cooperating writers share the lock, like the existing target registry.
    """
    path = Path(path).resolve()
    with open(str(path) + '.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _save_locked(path, instance, previous=previous)


def _save_locked(path, instance, *, previous=None):
    """Internal operation; caller must hold the destination lock."""
    if previous is None:
        validate(instance, persisted=False)
        result = {**deepcopy(instance), 'schemaVersion': SCHEMA_VERSION, 'revision': 1}
    else:
        validate(previous)
        validate(instance)
        require(instance['revision'] == previous['revision'], 'revision-mismatch')
        require(instance['artifact'] == previous['artifact']
                and instance.get('rootId') == previous.get('rootId'), 'instance-identity-mismatch')
        result = deepcopy(instance)
        if encode(result) != encode(previous):
            result['revision'] += 1
    raw = encode(result)
    if previous is None:
        require(not path.exists(), 'instance-already-exists')
    else:
        require(path.exists() and encode(load(path)) == encode(previous), 'stale-instance')
        if result['revision'] == previous['revision']:
            return result
    _atomic_write(path, raw)
    return result
