"""Experimental association metadata, not documentary content."""
import argparse
import json
from pathlib import Path
import fcntl
from targets import key, load, save, validate_artifacts


def operate(path, operation, ident, kind=None, target=None, perspective=None, targets=None):
    ident = key(ident)
    path = path.resolve()
    with open(str(path) + '.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX if operation == 'register' else fcntl.LOCK_SH)
        keys, names, artifacts, history = load(path)
        if operation == 'for-target':
            if ident not in keys:
                raise ValueError('target-not-found')
            direct, contextual = [], []
            for aid, item in sorted(artifacts.items()):
                if item.get('target') == ident:
                    direct.append({'id': aid, **item})
                elif item['kind'] == 'path' and ident in item['targets']:
                    contextual.append({'id': aid, **item})
            return {'target': ident, 'direct': direct, 'contextual': contextual}
        if operation != 'register':
            raise ValueError('invalid-operation')
        if ident in artifacts:
            raise ValueError('artifact-already-exists')
        if kind == 'document' and target and perspective and not targets:
            item = {'kind': kind, 'target': target, 'perspective': perspective}
        elif kind == 'nexus' and target and not perspective and not targets:
            item = {'kind': kind, 'target': target}
        elif kind == 'path' and not target and not perspective:
            item = {'kind': kind, 'targets': sorted(set(targets or []))}
        else:
            raise ValueError('invalid-association')
        artifacts[ident] = item
        validate_artifacts(keys, artifacts)
        save(path, keys, names, artifacts, history)
        return {'registered': True, 'id': ident, **item}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True, type=Path)
    sub = parser.add_subparsers(dest='operation', required=True)
    register = sub.add_parser('register')
    register.add_argument('ident')
    register.add_argument('--kind', required=True, choices=['document', 'nexus', 'path'])
    register.add_argument('--target')
    register.add_argument('--perspective')
    register.add_argument('--participates', action='append', default=[])
    query = sub.add_parser('for-target')
    query.add_argument('ident')
    args = parser.parse_args()
    try:
        result = operate(args.registry, args.operation, args.ident, getattr(args, 'kind', None), getattr(args, 'target', None), getattr(args, 'perspective', None), getattr(args, 'participates', None))
        print(json.dumps(result))
    except (ValueError, OSError) as error:
        print(json.dumps({'error': str(error)}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
