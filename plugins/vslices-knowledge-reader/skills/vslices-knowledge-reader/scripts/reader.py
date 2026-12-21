"""Read-only native snapshot; explicit registry and bounded directory scope."""
import argparse
import hashlib
import json
from pathlib import Path
from storage_contract import decode, unique_pairs, json_value
from registry_contract import validate_registry, normalize_name, denomination_index, redirects

def read_json(raw):
    value = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_pairs)
    json_value(value)
    return value

class Snapshot:
    def __init__(self, registry, root, *, complete=False):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError('scope-not-directory')
        registry = Path(registry).resolve(strict=True)
        registry.relative_to(self.root)
        raw = registry.read_bytes()
        data = read_json(raw)
        if data.get('schemaVersion') != 2:
            raise ValueError('unsupported-registry-version')
        keys, names, associations, history, ids = validate_registry(data)
        self.targets = {ids[k]: {'id': ids[k], 'key': k, **names.get(k, {})} for k in keys}
        self.labels = {}
        for label, k in denomination_index(keys, names) + [(normalize_name(k), v) for k,v in redirects(keys, history).items()]:
            self.labels.setdefault(label, set()).add(ids[k])
        self.associations = associations
        self.instances = {}
        self.diagnostics = []
        manifest = {registry.relative_to(self.root).as_posix(): hashlib.sha256(raw).hexdigest()}
        for path in sorted(self.root.rglob('*.json')):
            if path.is_symlink() or path.resolve() == registry or not path.is_file() or any(part in ('.git', '.knowledge-reader') for part in path.relative_to(self.root).parts):
                continue
            if not path.resolve().is_relative_to(self.root):
                continue
            locator = path.relative_to(self.root).as_posix()
            raw = path.read_bytes()
            manifest[locator] = hashlib.sha256(raw).hexdigest()
            try:
                obj = read_json(raw)
            except (ValueError, UnicodeError) as e:
                self.diagnostics.append({'path': locator, 'code': 'unreadable-json', 'reason': str(e)})
                continue
            if not isinstance(obj, dict) or not {'artifact', 'responsibility'} <= obj.keys():
                continue
            try:
                obj = decode(raw.decode('utf-8'))
                a = obj['artifact']
                expected = associations.get(a['id'])
                if expected is None or expected['kind'] != a['kind']:
                    raise ValueError('unregistered-artifact')
                if a['kind'] == 'path':
                    if a['targetIds'] != expected['targets']:
                        raise ValueError('target-mismatch')
                elif a['targetId'] != expected['target']:
                    raise ValueError('target-mismatch')
                elif a['kind'] == 'document' and obj['responsibility'].get('type') != expected['perspective']:
                    raise ValueError('perspective-mismatch')
                self.instances.setdefault(a['id'], []).append({'path': locator, 'digest': manifest[locator], 'instance': obj})
            except (ValueError, TypeError, KeyError) as e:
                self.diagnostics.append({'path': locator, 'code': 'invalid-instance', 'reason': str(e)})
        for ident, entries in self.instances.items():
            if len(entries) > 1:
                self.diagnostics.append({'artifactId': ident, 'code': 'duplicate-instance'})
        self.complete = complete
        self.digest = hashlib.sha256(json.dumps({'files': manifest, 'complete': complete, 'registry': registry.relative_to(self.root).as_posix()}, sort_keys=True).encode()).hexdigest()

    def find_target(self, query):
        matches = {query} if query in self.targets else self.labels.get(normalize_name(query), set())
        return self.result([self.targets[k] for k in sorted(matches)])

    def get_artifact(self, ident):
        return self.result(self.instances.get(ident, []))

    def overview(self):
        return {'targets': list(self.targets.values()), 'artifacts': [
            {'id': k, **v, 'locations': [{ 'path': e['path'], 'revision': e['instance']['revision'], 'digest': e['digest']} for e in self.instances.get(k, [])]}
            for k,v in sorted(self.associations.items())]}

    def result(self, matches):
        return {'status': 'not-found' if not matches else 'found' if len(matches)==1 else 'ambiguous', 'matches': matches}

    def envelope(self, result):
        return {'snapshot': self.digest, 'scope': str(self.root), 'completeDeclared': self.complete, 'diagnostics': self.diagnostics, 'result': result}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True)
    parser.add_argument('--root', required=True)
    parser.add_argument('--complete', action='store_true')
    parser.add_argument('operation', choices=['overview','find-target','get-artifact'])
    parser.add_argument('query', nargs='?')
    args = parser.parse_args()
    try:
        snapshot = Snapshot(args.registry, args.root, complete=args.complete)
        if args.operation != 'overview' and not args.query:
            raise ValueError('query-required')
        result = snapshot.overview() if args.operation == 'overview' else snapshot.find_target(args.query) if args.operation == 'find-target' else snapshot.get_artifact(args.query)
        print(json.dumps(snapshot.envelope(result), ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, OSError, TypeError, KeyError) as e:
        print(json.dumps({'error': str(e)}))
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
