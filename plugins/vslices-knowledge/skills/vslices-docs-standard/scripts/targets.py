"""Experimental exact target registry; one JSON file defines one identity scope."""
import argparse
import bisect
import json
import os
import re
import tempfile
import unicodedata
import uuid
from pathlib import Path
import fcntl


def key(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9]+(?:[.-][a-z0-9]+)*', value):
        raise ValueError('invalid-target-key')
    return value


def load(path):
    if not path.exists():
        return [], {}, {}, [], {}
    return validate_registry(json.loads(path.read_text(encoding='utf-8')))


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


def operate(path, operation, target, name=None, aliases=None, new_key=None, reason=None):
    if operation not in ('find', 'search', 'create', 'name', 'rekey', 'migrate'):
        raise ValueError('invalid-operation')
    if operation not in ('create', 'name') and (name is not None or aliases):
        raise ValueError('unexpected-denominations')
    if operation == 'name' and name is None:
        raise ValueError('name-required')
    if aliases and name is None:
        raise ValueError('name-required')
    if operation == 'rekey':
        new_key = key(new_key)
        normalize_name(reason)
    elif new_key is not None or reason is not None:
        raise ValueError('unexpected-rekey-options')
    entry = None
    if name is not None:
        aliases = aliases or []
        normalized = [normalize_name(x) for x in [name] + aliases]
        if len(set(normalized)) != len(normalized):
            raise ValueError('duplicate-denomination')
        entry = {'name': name, 'aliases': aliases}
    if operation != 'search':
        target = key(target)
    else:
        target = normalize_name(target)
    path = path.resolve()
    with open(str(path) + '.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX if operation in ('create', 'name', 'rekey', 'migrate') else fcntl.LOCK_SH)
        keys, names, artifacts, history, ids = load(path)
        historical = redirects(keys, history)
        if operation == 'migrate':
            if not ids:
                ids = {k: str(uuid.uuid4()) for k in keys}
                for item in artifacts.values():
                    if 'target' in item:
                        item['target'] = ids[item['target']]
                    else:
                        item['targets'] = sorted(ids[k] for k in item['targets'])
                save(path, keys, names, artifacts, history, ids)
            return {'migrated': True, 'count': len(ids)}
        if operation in ('create', 'name', 'rekey') and keys and not ids:
            raise ValueError('migration-required')
        if operation == 'search':
            index = sorted(set(denomination_index(keys, names)) | {(normalize_name(k), v) for k, v in historical.items()})
            left = bisect.bisect_left(index, (target, ''))
            right = bisect.bisect_right(index, (target, chr(0x10ffff)))
            matches = [k for _, k in index[left:right]]
            return {'query': target, 'matches': matches, 'status': 'not-found' if not matches else 'found' if len(matches) == 1 else 'ambiguous'}
        i = bisect.bisect_left(keys, target)
        found = i < len(keys) and keys[i] == target
        if operation == 'find':
            if target in historical:
                return {'found': True, 'target': historical[target], 'redirectedFrom': target}
            return {'found': found, 'target': target}
        if operation == 'rekey':
            if not found:
                raise ValueError('target-not-found')
            if new_key in keys or new_key in historical:
                raise ValueError('target-already-exists')
            keys.remove(target)
            bisect.insort(keys, new_key)
            if target in names:
                names[new_key] = names.pop(target)
            ids[new_key] = ids.pop(target)
            history.append({'from': target, 'to': new_key, 'reason': reason})
            redirects(keys, history)
            validate_artifacts(ids.values(), artifacts, stable_id)
            save(path, keys, names, artifacts, history, ids)
            return {'rekeyed': True, 'from': target, 'target': new_key}
        if operation == 'name':
            if not found:
                raise ValueError('target-not-found')
        else:
            if found or target in historical:
                raise ValueError('target-already-exists')
            keys.insert(i, target)
            ids[target] = str(uuid.uuid4())
        if entry is not None:
            names[target] = entry
        save(path, keys, names, artifacts, history, ids)
        return {'created' if operation == 'create' else 'updated': True, 'target': target}


def save(path, keys, names, artifacts, history, ids):
        fd, temp = tempfile.mkstemp(dir=path.parent)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                json.dump({'schemaVersion': 2, 'ids': ids, 'targets': keys, **({'names': names} if names else {}), **({'artifacts': artifacts} if artifacts else {}), **({'history': history} if history else {})}, stream, indent=2, ensure_ascii=False, sort_keys=True)
                stream.write('\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True, type=Path)
    parser.add_argument('operation', choices=['find', 'create', 'search', 'name', 'rekey', 'migrate'])
    parser.add_argument('target', nargs='?', default='registry')
    parser.add_argument('--name')
    parser.add_argument('--alias', action='append', default=[])
    parser.add_argument('--new-key')
    parser.add_argument('--reason')
    args = parser.parse_args()
    try:
        print(json.dumps(operate(args.registry, args.operation, args.target, args.name, args.alias, args.new_key, args.reason)))
    except (ValueError, OSError) as error:
        print(json.dumps({'error': str(error), 'target': args.target}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
