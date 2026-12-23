"""Experimental exact target registry; one JSON file defines one identity scope."""
import json
import re
import unicodedata
import uuid


def key(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9]+(?:[.-][a-z0-9]+)*', value):
        raise ValueError('invalid-target-key')
    return value


def validate_registry(data):
    if not isinstance(data, dict) or not {'schemaVersion', 'targets'} <= set(data) or not set(data) <= {'schemaVersion', 'targets', 'names', 'artifacts', 'history', 'ids'} or type(data['schemaVersion']) is not int or data['schemaVersion'] not in (1, 2) or not isinstance(data['targets'], list):
        raise ValueError('invalid-registry')
    keys = [key(x) for x in data['targets']]
    if any(a >= b for a, b in zip(keys, keys[1:])):
        raise ValueError('unordered-or-duplicate-targets')
    names = data.get('names', {})
    if not isinstance(names, dict) or any(k not in keys for k in names):
        raise ValueError('invalid-names')
    for entry in names.values():
        if not isinstance(entry, dict) or set(entry) != {'name', 'aliases'} or not isinstance(entry['aliases'], list):
            raise ValueError('invalid-name-entry')
        normalized = [normalize_name(x) for x in [entry['name']] + entry['aliases']]
        if len(set(normalized)) != len(normalized):
            raise ValueError('duplicate-denomination')
    artifacts = data.get('artifacts', {})
    ids = data.get('ids', {})
    if data['schemaVersion'] == 2:
        if not isinstance(ids, dict) or set(ids) != set(keys) or len(set(stable_id(v) for v in ids.values())) != len(keys):
            raise ValueError('invalid-target-ids')
        validate_artifacts(ids.values(), artifacts, stable_id)
    else:
        if 'ids' in data:
            raise ValueError('unexpected-target-ids')
        validate_artifacts(keys, artifacts)
    history = data.get('history', [])
    redirects(keys, history)
    return keys, names, artifacts, history, ids


def redirects(keys, history):
    if not isinstance(history, list):
        raise ValueError('invalid-history')
    result = {}
    for event in history:
        if not isinstance(event, dict) or set(event) != {'from', 'to', 'reason'}:
            raise ValueError('invalid-history-event')
        old, new = key(event['from']), key(event['to'])
        normalize_name(event['reason'])
        if old == new or old in result or new in result or old in keys:
            raise ValueError('invalid-key-history')
        for k in result:
            if result[k] == old:
                result[k] = new
        result[old] = new
    if not set(result.values()) <= set(keys):
        raise ValueError('dangling-key-history')
    return result


def stable_id(value):
    if not isinstance(value, str) or str(uuid.UUID(value)) != value:
        raise ValueError('invalid-target-id')
    return value


def validate_artifacts(keys, artifacts, reference=key):
    if not isinstance(artifacts, dict):
        raise ValueError('invalid-artifacts')
    known = set(keys)
    for ident, item in artifacts.items():
        key(ident)
        if not isinstance(item, dict):
            raise ValueError('invalid-artifact')
        kind = item.get('kind')
        if kind in ('document', 'nexus'):
            expected = {'kind', 'target'} | ({'perspective'} if kind == 'document' else set())
            if set(item) != expected or reference(item['target']) not in known:
                raise ValueError('invalid-artifact-target')
            if kind == 'document' and item['perspective'] is not None:
                key(item['perspective'])
        elif kind == 'path':
            if set(item) != {'kind', 'targets'} or not isinstance(item['targets'], list):
                raise ValueError('invalid-path')
            values = [reference(t) for t in item['targets']]
            if values != sorted(set(values)) or not set(values) <= known:
                raise ValueError('invalid-path-targets')
        else:
            raise ValueError('invalid-artifact-kind')


def normalize_name(value):
    if not isinstance(value, str):
        raise ValueError('invalid-name')
    value = ' '.join(unicodedata.normalize('NFKC', value).casefold().split())
    if not value:
        raise ValueError('empty-search-name')
    return value


def denomination_index(keys, names):
    pairs = set()
    for k in keys:
        entry = names.get(k)
        labels = [k, re.sub(r'[.-]', ' ', k)]
        if entry:
            labels += [entry['name']] + entry['aliases']
        pairs.update((normalize_name(label), k) for label in labels)
    return sorted(pairs)


