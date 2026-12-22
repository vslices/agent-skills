"""Experimental association metadata, not documentary content."""
import argparse
import json
from pathlib import Path
import fcntl
from targets import key, load, save, validate_artifacts, stable_id, redirects


def operate(path, operation, ident, kind=None, target=None, perspective=None, targets=None, *, typeless=False):
    ident = key(ident)
    path = path.resolve()
    with open(str(path) + '.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX if operation == 'register' else fcntl.LOCK_SH)
        keys, names, artifacts, history, ids = load(path)
        reverse = {v: k for k, v in ids.items()}
        def project(item):
            return {k: (reverse.get(v, v) if k == 'target' else sorted(reverse.get(x, x) for x in v) if k == 'targets' else v) for k, v in item.items()}
        if operation == 'for-target':
            ident = redirects(keys, history).get(ident, ident)
            if ident not in keys:
                raise ValueError('target-not-found')
            reference = ids.get(ident, ident)
            direct, contextual = [], []
            for aid, item in sorted(artifacts.items()):
                if item.get('target') == reference:
                    direct.append({'id': aid, **project(item)})
                elif item['kind'] == 'path' and reference in item['targets']:
                    contextual.append({'id': aid, **project(item)})
            return {'target': ident, 'direct': direct, 'contextual': contextual}
        if operation != 'register':
            raise ValueError('invalid-operation')
        if ident in artifacts:
            raise ValueError('artifact-already-exists')
        if typeless and (kind != 'document' or perspective is not None):
            raise ValueError('invalid-typeless-association')
        if kind == 'document' and target and (perspective or typeless) and not targets:
            item = {'kind': kind, 'target': target, 'perspective': perspective}
        elif kind == 'nexus' and target and not perspective and not targets:
            item = {'kind': kind, 'target': target}
        elif kind == 'path' and not target and not perspective:
            item = {'kind': kind, 'targets': sorted(set(targets or []))}
        else:
            raise ValueError('invalid-association')
        if keys and not ids:
            raise ValueError('migration-required')
        if 'target' in item:
            item['target'] = ids.get(item['target'], item['target'])
        else:
            item['targets'] = sorted(ids.get(k, k) for k in item['targets'])
        artifacts[ident] = item
        validate_artifacts(ids.values(), artifacts, stable_id)
        save(path, keys, names, artifacts, history, ids)
        return {'registered': True, 'id': ident, **project(item)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True, type=Path)
    sub = parser.add_subparsers(dest='operation', required=True)
    register = sub.add_parser('register')
    register.add_argument('ident')
    register.add_argument('--kind', required=True, choices=['document', 'nexus', 'path'])
    register.add_argument('--target')
    choice = register.add_mutually_exclusive_group()
    choice.add_argument('--perspective')
    choice.add_argument('--typeless', action='store_true')
    register.add_argument('--participates', action='append', default=[])
    query = sub.add_parser('for-target')
    query.add_argument('ident')
    args = parser.parse_args()
    try:
        result = operate(args.registry, args.operation, args.ident, getattr(args, 'kind', None), getattr(args, 'target', None), getattr(args, 'perspective', None), getattr(args, 'participates', None), typeless=getattr(args, 'typeless', False))
        print(json.dumps(result))
    except (ValueError, OSError) as error:
        print(json.dumps({'error': str(error)}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
