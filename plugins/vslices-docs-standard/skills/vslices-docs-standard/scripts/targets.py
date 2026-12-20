"""Experimental exact target registry; one JSON file defines one identity scope."""
import argparse
import bisect
import json
import os
import re
import tempfile
import unicodedata
from pathlib import Path
import fcntl


def key(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9]+(?:[.-][a-z0-9]+)*', value):
        raise ValueError('invalid-target-key')
    return value


def load(path):
    if not path.exists():
        return [], {}, {}
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or not {'schemaVersion', 'targets'} <= set(data) or not set(data) <= {'schemaVersion', 'targets', 'names', 'artifacts'} or type(data['schemaVersion']) is not int or data['schemaVersion'] != 1 or not isinstance(data['targets'], list):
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
    validate_artifacts(keys, artifacts)
    return keys, names, artifacts


def validate_artifacts(keys, artifacts):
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
            if set(item) != expected or key(item['target']) not in known:
                raise ValueError('invalid-artifact-target')
            if kind == 'document':
                key(item['perspective'])
        elif kind == 'path':
            if set(item) != {'kind', 'targets'} or not isinstance(item['targets'], list):
                raise ValueError('invalid-path')
            values = [key(t) for t in item['targets']]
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


def operate(path, operation, target, name=None, aliases=None):
    if operation not in ('find', 'search', 'create', 'name'):
        raise ValueError('invalid-operation')
    if operation not in ('create', 'name') and (name is not None or aliases):
        raise ValueError('unexpected-denominations')
    if operation == 'name' and name is None:
        raise ValueError('name-required')
    if aliases and name is None:
        raise ValueError('name-required')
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
        fcntl.flock(lock, fcntl.LOCK_EX if operation in ('create', 'name') else fcntl.LOCK_SH)
        keys, names, artifacts = load(path)
        if operation == 'search':
            index = denomination_index(keys, names)
            left = bisect.bisect_left(index, (target, ''))
            right = bisect.bisect_right(index, (target, chr(0x10ffff)))
            matches = [k for _, k in index[left:right]]
            return {'query': target, 'matches': matches, 'status': 'not-found' if not matches else 'found' if len(matches) == 1 else 'ambiguous'}
        i = bisect.bisect_left(keys, target)
        found = i < len(keys) and keys[i] == target
        if operation == 'find':
            return {'found': found, 'target': target}
        if operation == 'name':
            if not found:
                raise ValueError('target-not-found')
        else:
            if found:
                raise ValueError('target-already-exists')
            keys.insert(i, target)
        if entry is not None:
            names[target] = entry
        save(path, keys, names, artifacts)
        return {'created' if operation == 'create' else 'updated': True, 'target': target}


def save(path, keys, names, artifacts):
        fd, temp = tempfile.mkstemp(dir=path.parent)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                json.dump({'schemaVersion': 1, 'targets': keys, **({'names': names} if names else {}), **({'artifacts': artifacts} if artifacts else {})}, stream, indent=2, ensure_ascii=False, sort_keys=True)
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
    parser.add_argument('operation', choices=['find', 'create', 'search', 'name'])
    parser.add_argument('target')
    parser.add_argument('--name')
    parser.add_argument('--alias', action='append', default=[])
    args = parser.parse_args()
    try:
        print(json.dumps(operate(args.registry, args.operation, args.target, args.name, args.alias)))
    except (ValueError, OSError) as error:
        print(json.dumps({'error': str(error), 'target': args.target}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
