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
        return []
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or set(data) != {'schemaVersion', 'targets'} or type(data['schemaVersion']) is not int or data['schemaVersion'] != 1 or not isinstance(data['targets'], list):
        raise ValueError('invalid-registry')
    keys = [key(x) for x in data['targets']]
    if any(a >= b for a, b in zip(keys, keys[1:])):
        raise ValueError('unordered-or-duplicate-targets')
    return keys


def normalize_name(value):
    value = ' '.join(unicodedata.normalize('NFKC', value).casefold().split())
    if not value:
        raise ValueError('empty-search-name')
    return value


def operate(path, operation, target):
    if operation != 'search':
        target = key(target)
    else:
        target = normalize_name(target)
    path = path.resolve()
    with open(str(path) + '.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX if operation == 'create' else fcntl.LOCK_SH)
        keys = load(path)
        if operation == 'search':
            # Initial deterministic lexical projection; not semantic equivalence.
            matches = sorted(k for k in keys if normalize_name(re.sub(r'[.-]', ' ', k)) == target or k == target)
            return {'query': target, 'matches': matches, 'status': 'not-found' if not matches else 'found' if len(matches) == 1 else 'ambiguous'}
        i = bisect.bisect_left(keys, target)
        found = i < len(keys) and keys[i] == target
        if operation == 'find':
            return {'found': found, 'target': target}
        if found:
            raise ValueError('target-already-exists')
        keys.insert(i, target)
        fd, temp = tempfile.mkstemp(dir=path.parent)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                json.dump({'schemaVersion': 1, 'targets': keys}, stream, indent=2)
                stream.write('\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
        return {'created': True, 'target': target}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True, type=Path)
    parser.add_argument('operation', choices=['find', 'create', 'search'])
    parser.add_argument('target')
    args = parser.parse_args()
    try:
        print(json.dumps(operate(args.registry, args.operation, args.target)))
    except (ValueError, OSError) as error:
        print(json.dumps({'error': str(error), 'target': args.target}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
