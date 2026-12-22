"""Read-only native snapshot; explicit registry and bounded directory scope."""
import argparse
import hashlib
import json
from pathlib import Path
from cache import open_cache
from search_queries import search
from source_queries import occurrences, inverse, passage, revisions
from graph_queries import resolve, references, path_query
from document_queries import query_document
from grid_queries import list_tags, tag_artifacts, find_grids, get_grid
from storage_contract import decode, unique_pairs, json_value
from registry_contract import validate_registry, normalize_name, denomination_index, redirects

def read_json(raw):
    value = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_pairs)
    json_value(value)
    return value

class LazyInstance(dict):
    def __init__(self,summary,load):
        super().__init__(summary)
        self.load=load
        self.loaded=False
    def materialize(self):
        if not self.loaded:
            self.update(self.load())
            self.loaded=True
        return self
    def items(self):
        self.materialize()
        return super().items()
    def keys(self):
        self.materialize()
        return super().keys()
    def values(self):
        self.materialize()
        return super().values()
    def __iter__(self):
        self.materialize()
        return super().__iter__()
    def __getitem__(self,key):
        if not dict.__contains__(self,key):self.materialize()
        return super().__getitem__(key)
    def __contains__(self,key):
        if not dict.__contains__(self,key):self.materialize()
        return dict.__contains__(self,key)
    def get(self,key,default=None):
        if key not in self:self.materialize()
        return super().get(key,default)

class Snapshot:
    def __init__(self, registry, root, *, complete=False, cache=None, strict=False):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError('scope-not-directory')
        registry = Path(registry).resolve(strict=True)
        registry.relative_to(self.root)
        def observe(path,parser,namespace,summary=False):
            if cache:
                return cache.observe(path,parser,namespace,strict,summary)
            raw=path.read_bytes()
            return hashlib.sha256(raw).hexdigest(),parser(raw)
        def parse_instance(raw):
            try:
                obj=read_json(raw)
            except (ValueError,UnicodeError) as e:
                return {'error':'unreadable-json','reason':str(e)}
            if not isinstance(obj,dict) or not {'artifact','responsibility'} <= obj.keys():
                return {}
            try:
                return {'instance':decode(raw.decode('utf-8'))}
            except (ValueError,TypeError,KeyError) as e:
                return {'error':'invalid-instance','reason':str(e)}
        registry_digest,data=observe(registry,read_json,'registry')
        if not isinstance(data,dict) or data.get('schemaVersion') != 2:
            raise ValueError('unsupported-registry-version')
        keys, names, associations, history, ids = validate_registry(data)
        self.targets = {ids[k]: {'id': ids[k], 'key': k, **names.get(k, {})} for k in keys}
        self.labels = {}
        for label, k in denomination_index(keys, names) + [(normalize_name(k), v) for k,v in redirects(keys, history).items()]:
            self.labels.setdefault(label, set()).add(ids[k])
        self.associations = associations
        self.instances = {}
        self.diagnostics = []
        manifest = {registry.relative_to(self.root).as_posix(): registry_digest}
        for path in sorted(self.root.rglob('*.json')):
            if path.is_symlink() or path.resolve() == registry or not path.is_file() or any(part in ('.git', '.knowledge-reader') for part in path.relative_to(self.root).parts):
                continue
            if not path.resolve().is_relative_to(self.root):
                continue
            locator = path.relative_to(self.root).as_posix()
            lazy=cache is not None and cache.db is not None and not strict
            manifest[locator],parsed=observe(path,parse_instance,'candidate',lazy)
            if 'error' in parsed:
                self.diagnostics.append({'path':locator,'code':parsed['error'],'reason':parsed['reason']})
                continue
            if 'instance' not in parsed:
                continue
            try:
                obj=parsed['instance']
                tags=obj.get('tags', [])
                if lazy:
                    def load(path=path,digest=manifest[locator]):
                        actual,value=observe(path,parse_instance,'candidate')
                        if actual!=digest:raise ValueError('source-changed-during-query')
                        return value['instance']
                    obj=LazyInstance(obj,load)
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
                self.instances.setdefault(a['id'], []).append({'path': locator, 'digest': manifest[locator], 'instance': obj, 'tags': tags})
            except (ValueError, TypeError, KeyError) as e:
                if str(e).startswith('cache-'):
                    raise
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
        entries=self.instances.get(ident, [])
        for e in entries:
            if isinstance(e['instance'],LazyInstance):e['instance'].materialize()
        return self.result(entries)

    def target_artifacts(self, query):
        target = self.find_target(query)
        if target['status'] != 'found':
            return target
        ident = target['matches'][0]['id']
        return {'status':'found','target':target['matches'][0],'artifacts':[a for a in self.overview()['artifacts'] if a.get('target') == ident or ident in a.get('targets',[])]}

    def document(self, artifact, operation, node=None):
        found = self.get_artifact(artifact)
        if found['status'] != 'found':
            return {'status':found['status'],'locations':[e['path'] for e in found['matches']]}
        entry = found['matches'][0]
        matches = query_document(entry['instance'], operation, node)
        result = self.result(matches)
        if operation in ('get-questions','get-subtree') and matches:
            result['status'] = 'found'
        return {**result,'artifactId':artifact,'revision':entry['instance']['revision'],'path':entry['path'],'digest':entry['digest']}

    def graph(self, artifact, operation, node=None, limit=50):
        found=self.get_artifact(artifact)
        if found['status']!='found':
            return {'status':found['status'],'locations':[e['path'] for e in found['matches']]}
        entry=found['matches'][0]
        instance=entry['instance']
        if operation=='get-references':
            result=instance['references']
        elif operation=='get-perspectives':
            if instance['artifact']['kind']!='nexus':
                raise ValueError('not-nexus')
            result=[{'reference':r,'destination':{k:v for k,v in resolve(self,r['to']).items() if k!='matches'}} for r in instance['references']]
        else:
            result=path_query(instance,operation,node,limit)
        return {'artifactId':artifact,'path':entry['path'],'revision':instance['revision'],'digest':entry['digest'],'result':result}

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
    parser.add_argument('operation', choices=['overview','find-target','get-artifact','target-artifacts','get-questions','get-question','get-answer','get-fragment','get-question-path','get-subtree','get-references','get-perspectives','get-points','get-connections','get-entry-points','traverse','resolve-reference','get-incoming','get-outgoing','get-sources','source-inverse','source-passage','source-revisions','search','list-tags','tag-artifacts','find-grids','get-grid'])
    parser.add_argument('query', nargs='?')
    parser.add_argument('node', nargs='?')
    parser.add_argument('--kind', choices=['artifact','question','answer','fragment','point','connection'])
    parser.add_argument('--limit', type=int, default=50)
    parser.add_argument('--source-mode', choices=['exact','logical'], default='exact')
    parser.add_argument('--source-snapshot', nargs=2, action='append', default=[], metavar=('LOCATOR','FILE'))
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--target-id')
    parser.add_argument('--perspective')
    parser.add_argument('--tag', action='append', default=[])
    parser.add_argument('--element-id')
    parser.add_argument('--context-id')
    parser.add_argument('--expect-snapshot',help='Reject results from a different observed snapshot')
    parser.add_argument('--strict',action='store_true',help='Read canonical bytes rather than trusting file metadata')
    parser.add_argument('--mode', choices=['auto','native','cached'], default='auto')
    args = parser.parse_args()
    try:
        if args.strict and args.mode=='cached':
            raise ValueError('strict-requires-native-or-auto')
        if not Path(args.root).is_dir():
            raise ValueError('scope-not-directory')
        with open_cache(Path(args.root).resolve()/'.knowledge-reader'/'cache.sqlite3',args.mode) as cache:
            snapshot = Snapshot(args.registry, args.root, complete=args.complete,cache=cache,strict=args.strict)
            if args.expect_snapshot and snapshot.digest != args.expect_snapshot:
                raise ValueError('snapshot-changed')
            if args.operation in ('search','get-sources','source-revisions','source-inverse','get-incoming','get-outgoing'):
                for entries in snapshot.instances.values():
                    for e in entries:
                        if isinstance(e['instance'],LazyInstance):e['instance'].materialize()
            if args.operation not in ('overview','list-tags','tag-artifacts','find-grids') and not args.query:
                raise ValueError('query-required')
            if args.operation in ('overview','find-target','get-artifact','target-artifacts'):
                result = snapshot.overview() if args.operation == 'overview' else snapshot.find_target(args.query) if args.operation == 'find-target' else snapshot.target_artifacts(args.query) if args.operation == 'target-artifacts' else snapshot.get_artifact(args.query)
            elif args.operation in ('list-tags','tag-artifacts','find-grids'):
                tags=args.tag+([args.query] if args.query else [])
                filters={'tags':tags,'target':args.target_id,'perspective':args.perspective}
                if args.operation=='list-tags':
                    result=list_tags(snapshot,**filters)
                elif args.operation=='tag-artifacts':
                    result=tag_artifacts(snapshot,limit=args.limit,offset=args.offset,**filters)
                else:
                    result=find_grids(snapshot,element=args.element_id,context=args.context_id,
                                      limit=args.limit,offset=args.offset,**filters)
            elif args.operation=='get-grid':
                if not args.node:
                    raise ValueError('fragment-id-required')
                result=get_grid(snapshot,args.query,args.node)
            elif args.operation=='search':
                result=search(snapshot,args.query,limit=args.limit,offset=args.offset,target=args.target_id,perspective=args.perspective,kind=args.kind)
            elif args.operation=='get-sources':
                result=[o for o in occurrences(snapshot) if o['artifactId']==args.query]
            elif args.operation=='source-revisions':
                result=revisions(snapshot,args.query)
            elif args.operation in ('source-inverse','source-passage'):
                source=read_json(Path(args.query).read_bytes())
                result=inverse(snapshot,source,args.source_mode) if args.operation=='source-inverse' else passage(source,[(locator,read_json(Path(file).read_bytes())) for locator,file in args.source_snapshot])
            elif args.operation in ('resolve-reference','get-incoming','get-outgoing'):
                if not args.kind or not args.node:
                    raise ValueError('kind-and-node-required')
                endpoint={'artifactId':args.query,'kind':args.kind,'nodeId':args.node}
                result=resolve(snapshot,endpoint) if args.operation=='resolve-reference' else {'endpoint':endpoint,'references':references(snapshot,endpoint,args.operation[4:])}
            elif args.operation in ('get-references','get-perspectives','get-points','get-connections','get-entry-points','traverse'):
                result=snapshot.graph(args.query,args.operation,args.node,args.limit)
            else:
                if args.operation != 'get-questions' and not args.node:
                    raise ValueError('node-required')
                result = snapshot.document(args.query,args.operation,args.node)
            cache_stats={**cache.stats,**cache.io}
            print(json.dumps({**snapshot.envelope(result),'cache':{'mode':args.mode,**cache_stats}}, ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, OSError, TypeError, KeyError) as e:
        print(json.dumps({'error': str(e)}))
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
