"""DS-07: deterministic read-only validation of an explicit registry scope."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

import persistence
import provenance
import targets
from vocabulary import inventory
from composition import composition_inventory

JSON_KINDS = {'json', *provenance.MODEL_KINDS}


def read_json(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'),
                      object_pairs_hook=persistence.unique_pairs)
    persistence.json_value(data)
    return data


def normalize(text):
    return ' '.join(text.casefold().split())


def pointer(value):
    return isinstance(value, str) and value.startswith('/') and not re.search(r'~(?![01])', value)


def cite_shape(source):
    base = {'kind', 'locator', 'pointer', 'snapshotSha256', 'anchors'}
    model = source['kind'] in provenance.MODEL_KINDS
    if set(source) != base | ({'schemaVersion', 'contextId', 'revision'} if model else set()):
        return False
    if not pointer(source['pointer']) or not isinstance(source['snapshotSha256'], str) or not re.fullmatch(
            '[0-9a-f]{64}', source['snapshotSha256']):
        return False
    anchors = source['anchors']
    if not isinstance(anchors, list):
        return False
    last = ''
    for anchor in anchors:
        if (not isinstance(anchor, dict) or set(anchor) != {'pointer', 'id'}
                or not pointer(anchor['pointer']) or not isinstance(anchor['id'], str)
                or not anchor['id'].strip()):
            return False
        p = anchor['pointer']
        if not (p == source['pointer'] or source['pointer'].startswith(p + '/')):
            return False
        if last and not p.startswith(last + '/'):
            return False
        last = p
    return not model or (source['schemaVersion'] == '1.0.0'
                         and isinstance(source['contextId'], str) and bool(source['contextId'].strip())
                         and type(source['revision']) is int and source['revision'] >= 0)


class Validator:
    def __init__(self, snapshots, complete):
        self.diagnostics = []
        self.complete = complete
        self.snapshots = defaultdict(dict)
        for locator, snapshot in snapshots:
            self.snapshots[locator][provenance._digest(snapshot)] = snapshot
        self.nodes = {}
        self.instances = defaultdict(list)
        self.associations = {}
        self.registry_ok = False
        self.definitions = {}
        self.inventory_ok = False
        self.target_ids = {}
        self.redirects = {}

    def issue(self, file, path, code, severity='error', detail=None):
        item = {'file': file, 'pointer': path, 'code': code, 'severity': severity}
        if detail is not None:
            item['detail'] = str(detail)
        self.diagnostics.append(item)

    def check_sources(self, file, path, sources):
        for num, source in enumerate(sources):
            at = f'{path}/{num}'
            if source['kind'] not in JSON_KINDS:
                if {'pointer', 'snapshotSha256', 'anchors'} & source.keys():
                    self.issue(file, at, 'unsupported-json-source-kind')
                else:
                    self.issue(file, at, 'non-json-source-unverified', 'unverified')
                continue
            if not cite_shape(source):
                self.issue(file, at, 'invalid-json-citation')
                continue
            candidates = self.snapshots.get(source['locator'], {})
            if source['snapshotSha256'] not in candidates:
                self.issue(file, at, 'source-revision-unavailable', 'unverified',
                           'Supplied locator has a different digest' if candidates else 'No snapshot supplied')
                continue
            try:
                provenance.resolve_json(source, candidates[source['snapshotSha256']])
            except (ValueError, TypeError, KeyError, OverflowError) as exc:
                self.issue(file, at, 'invalid-json-citation', detail=exc)

    def check_structured(self, file, path, fragment):
        for n, entry in enumerate(fragment.get('structured', {}).get('entries', [])):
            source = fragment['sources'][entry['sourceIndex']]
            candidate = self.snapshots.get(source['locator'], {}).get(source.get('snapshotSha256'))
            if candidate is None:
                continue  # check_sources reports unavailable evidence
            try:
                expected = provenance.resolve_json(source, candidate)
                if provenance._digest(expected) != provenance._digest(entry['value']):
                    self.issue(file, f'{path}/structured/entries/{n}/value', 'structured-value-mismatch')
            except (ValueError, TypeError, KeyError, OverflowError):
                pass  # check_sources reports invalid citations

    def check_registry(self, registry, label):
        try:
            if not isinstance(registry, dict) or registry.get('schemaVersion') != 2:
                raise ValueError('registry-v2-required')
            keys, _, self.associations, history, self.target_ids = targets.validate_registry(registry)
            self.redirects = targets.redirects(keys, history)
            self.registry_ok = True
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            self.issue(label, '', 'invalid-registry', detail=exc)

    def check_inventory(self):
        try:
            comp = composition_inventory()
            self.definitions = {'document': inventory()['documents'],
                                'nexus': comp['nexus'], 'path': comp['continuity-paths']}
            self.inventory_ok = True
        except (ValueError, OSError, TypeError, KeyError) as exc:
            self.issue('@inventory', '', 'invalid-inventory', detail=exc)

    def association(self, file, instance):
        if not self.registry_ok:
            return
        art, resp = instance['artifact'], instance['responsibility']
        kind = art['kind']
        expected = self.associations.get(art['id'])
        if expected is None:
            self.issue(file, '/artifact/id', 'unregistered-artifact')
        elif expected['kind'] != kind:
            self.issue(file, '/artifact/kind', 'association-kind-mismatch')
        elif kind == 'path':
            if art['targetIds'] != expected['targets']:
                self.issue(file, '/artifact/targetIds', 'association-targets-mismatch')
        else:
            if art['targetId'] != expected['target']:
                self.issue(file, '/artifact/targetId', 'association-target-mismatch')
            if kind == 'document' and resp.get('type') != expected['perspective']:
                self.issue(file, '/responsibility', 'association-perspective-mismatch')
        if kind != 'path':
            name = self.redirects.get(resp['target'], resp['target'])
            if self.target_ids.get(name) != art['targetId']:
                self.issue(file, '/responsibility/target', 'target-denomination-mismatch')

    def definition(self, file, instance):
        resp = instance['responsibility']
        if 'type' not in resp or not self.inventory_ok:
            return None
        kind = instance['artifact']['kind']
        matches = [d for d in self.definitions[kind] if d['type'] == resp['type']]
        if not matches:
            self.issue(file, '/responsibility/type', 'unregistered-definition-type')
            return None
        entry = matches[0]
        if resp['definition']['path'] != entry['path']:
            self.issue(file, '/responsibility/definition/path', 'definition-path-mismatch')
            return None
        if resp['definition']['blob'] != entry['blob']:
            self.issue(file, '/responsibility/definition/blob', 'definition-revision-unavailable', 'unverified')
            return None
        if kind != 'nexus':
            expected = {k: entry['question'][k] for k in ('id', 'text')}
            if resp['question'] != expected:
                self.issue(file, '/responsibility/question', 'definition-root-mismatch')
        return entry

    def instance(self, file, instance):
        art, resp = instance['artifact'], instance['responsibility']
        kind = art['kind']
        self.association(file, instance)
        definition = self.definition(file, instance)
        nodes = defaultdict(list)
        self.nodes[file] = nodes
        ids = defaultdict(list)

        def node(ident, typ, at):
            nodes[(typ, ident)].append(at)
            if typ != 'artifact':
                ids[ident].append(at)
                try:
                    targets.stable_id(ident)
                except (ValueError, TypeError):
                    self.issue(file, at, 'invalid-node-id')

        def answer(item, at):
            node(item['id'], 'answer', at + '/id')
            for n, fragment in enumerate(item['fragments']):
                p = f'{at}/fragments/{n}'
                node(fragment['id'], 'fragment', p + '/id')
                self.check_sources(file, p + '/sources', fragment['sources'])
                self.check_structured(file, p, fragment)

        def limitation(item, at, known):
            if (item['status'] == 'partial') != known and kind != 'path':
                # Non-partial limitations cannot coexist with Document-style answers.
                self.issue(file, at, 'limitation-answer-inconsistent')
            if kind == 'path' and item['status'] == 'partial' and not known:
                self.issue(file, at, 'partial-point-required')
            self.check_sources(file, at + '/sources', item['sources'])
            positions = item.get('positions', [])
            if positions and len({normalize(p['text']) for p in positions}) < 2:
                self.issue(file, at + '/positions', 'distinct-positions-required')
            for index, position in enumerate(positions):
                self.check_sources(file, f'{at}/positions/{index}/sources', position['sources'])

        def check_content(item, at, qid, root=False):
            akey, lkey = ('rootAnswer', 'rootLimitation') if root else ('answer', 'limitation')
            if akey in item:
                answer(item[akey], at + '/' + akey)
            if lkey in item:
                known = (any(p['questionId'] == qid for p in instance['points']) if kind == 'path'
                         else akey in item)
                limitation(item[lkey], at + '/' + lkey, known)

        node(art['id'], 'artifact', '/artifact/id')
        root = instance.get('rootId')
        if root is not None:
            node(root, 'question', '/rootId')
            check_content(instance, '', root, root=True)
        questions = defaultdict(list)
        siblings = set()
        for index, q in enumerate(instance['questions']):
            at = f'/questions/{index}'
            node(q['id'], 'question', at + '/id')
            questions[q['id']].append((q, at))
            pair = (q['parent'], normalize(q['text']))
            if pair in siblings or (root is not None and pair[1] == normalize(resp['question']['text'])):
                self.issue(file, at + '/text', 'duplicate-question')
            siblings.add(pair)
            check_content(q, at, q['id'])
        for ident, entries in questions.items():
            for q, at in entries:
                parent = q['parent']
                if parent is not None and len(questions.get(parent, [])) != 1:
                    self.issue(file, at + '/parent', 'unknown-or-ambiguous-parent')
                # The parent links form a forest (root is implicit for null).
                seen = {ident}
                while parent is not None and len(questions.get(parent, [])) == 1:
                    if parent in seen:
                        self.issue(file, at + '/parent', 'question-cycle')
                        break
                    seen.add(parent)
                    parent = questions[parent][0][0]['parent']
                if 'definitionId' in q:
                    if 'type' not in resp:
                        self.issue(file, at + '/definitionId', 'typeless-defined-question')
                    elif definition is not None:
                        parent = q['parent']
                        parent_id = (definition['question']['id'] if parent is None else
                                     questions[parent][0][0].get('definitionId')
                                     if len(questions.get(parent, [])) == 1 else None)
                        # Search the actual selected parent's definition, not a global text match.
                        def find(d):
                            if d['id'] == parent_id:
                                return d
                            for child in d.get('children', []):
                                found = find(child)
                                if found is not None:
                                    return found
                            return None
                        owner = find(definition['question'])
                        matches = [c for c in (owner or {}).get('children', [])
                                   if c['id'] == q['definitionId'] and c['text'] == q['text']]
                        if len(matches) != 1:
                            self.issue(file, at + '/definitionId', 'definition-child-mismatch')
        if kind == 'path':
            points = defaultdict(list)
            for index, point in enumerate(instance['points']):
                at = f'/points/{index}'
                node(point['id'], 'point', at + '/id')
                points[point['id']].append(at)
                if len(nodes.get(('question', point['questionId']), [])) != 1:
                    self.issue(file, at + '/questionId', 'unknown-or-ambiguous-point-question')
                if 'targetId' in point and point['targetId'] not in art['targetIds']:
                    self.issue(file, at + '/targetId', 'unknown-path-participant')
                self.check_sources(file, at + '/sources', point['sources'])
            edges = set()
            for index, edge in enumerate(instance['connections']):
                at = f'/connections/{index}'
                node(edge['id'], 'connection', at + '/id')
                triple = (edge['from'], edge['to'], edge['relation'])
                if triple in edges:
                    self.issue(file, at, 'duplicate-connection')
                edges.add(triple)
                if edge['from'] == edge['to'] or any(len(points.get(edge[k], [])) != 1 for k in ('from', 'to')):
                    self.issue(file, at, 'invalid-connection-endpoints')
                self.check_sources(file, at + '/sources', edge['sources'])
        links = set()
        for index, ref in enumerate(instance['references']):
            at = f'/references/{index}'
            node(ref['id'], 'reference', at + '/id')
            triple = tuple(tuple(ref[k][v] for v in ('artifactId', 'kind', 'nodeId'))
                           for k in ('from', 'to')) + (ref['relation'],)
            if triple in links:
                self.issue(file, at, 'duplicate-reference')
            links.add(triple)
            if ref['from']['artifactId'] != art['id']:
                self.issue(file, at + '/from', 'reference-owner-mismatch')
            if ref['from']['artifactId'] == ref['to']['artifactId']:
                self.issue(file, at, 'cross-artifact-reference-required')
            self.check_sources(file, at + '/sources', ref['sources'])
        for ident, paths in ids.items():
            if len(paths) > 1:
                for at in paths:
                    self.issue(file, at, 'duplicate-node-id', detail=ident)

    def cross_references(self, file, instance):
        for index, ref in enumerate(instance['references']):
            for side in ('from', 'to'):
                endpoint = ref[side]
                at = f'/references/{index}/{side}'
                aid = endpoint['artifactId']
                matches = self.instances.get(aid, [])
                if not matches:
                    outside = self.registry_ok and aid in self.associations and not self.complete
                    self.issue(file, at, 'reference-artifact-outside-scope' if outside else 'missing-reference-artifact',
                               'unverified' if outside else 'error')
                elif len(matches) != 1:
                    self.issue(file, at, 'ambiguous-reference-artifact')
                elif len(self.nodes[matches[0]].get((endpoint['kind'], endpoint['nodeId']), [])) != 1:
                    self.issue(file, at, 'unknown-or-ambiguous-reference-node')

    def report(self, count):
        diagnostics = sorted(self.diagnostics, key=lambda d: (d['file'], d['pointer'], d['code'], d.get('detail', '')))
        errors = sum(d['severity'] == 'error' for d in diagnostics)
        unverified = len(diagnostics) - errors
        return {'status': 'invalid' if errors else 'unverified' if unverified else 'valid',
                'instances': count, 'errors': errors, 'unverified': unverified,
                'diagnostics': diagnostics}


def validate_scope(registry, instances, *, snapshots=(), complete=False, registry_label='@registry'):
    """instances: mapping of explicit file labels to persisted instances; snapshots:
    iterable of (locator, JSON snapshot) pairs, allowing multiple revisions per locator.
    """
    v = Validator(snapshots, complete)
    v.check_registry(registry, registry_label)
    v.check_inventory()
    valid = {}
    for file, instance in sorted(instances.items()):
        try:
            persistence.validate(instance)
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            v.issue(file, '', 'invalid-instance', detail=exc)
            continue
        valid[file] = instance
        v.instances[instance['artifact']['id']].append(file)
    for ident, files in v.instances.items():
        if len(files) > 1:
            for file in files:
                v.issue(file, '/artifact/id', 'duplicate-artifact-id', detail=ident)
    for file, instance in valid.items():
        v.instance(file, instance)
    for file, instance in valid.items():
        v.cross_references(file, instance)
    return v.report(len(instances))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True, type=Path)
    parser.add_argument('--source', nargs=2, action='append', default=[], metavar=('LOCATOR', 'FILE'))
    parser.add_argument('--complete', action='store_true', help='Missing referenced artifact is an error')
    parser.add_argument('instances', nargs='+', type=Path)
    args = parser.parse_args()
    # Explicit labels/paths only; no repository traversal or mutation.
    failures = []

    def read(path):
        try:
            return True, read_json(path)
        except (ValueError, OSError, TypeError) as exc:
            failures.append({'file': str(Path(path).resolve()), 'pointer': '',
                             'code': 'input-read-error', 'severity': 'error', 'detail': str(exc)})
            return False, None

    registry_ok, registry = read(args.registry)
    snapshots = []
    for locator, path in args.source:
        ok, snapshot = read(path)
        if ok:
            snapshots.append((locator, snapshot))
    instances = {}
    for p in sorted({p.resolve() for p in args.instances}):
        ok, instance = read(p)
        if ok:
            instances[str(p)] = instance
    result = validate_scope(registry, instances, snapshots=snapshots,
                            complete=args.complete, registry_label=str(args.registry.resolve()))
    if failures:
        if not registry_ok:
            # The read diagnostic already explains why the registry could not be verified.
            result['diagnostics'] = [d for d in result['diagnostics'] if d['code'] != 'invalid-registry']
        result['diagnostics'] = sorted(result['diagnostics'] + failures,
                                       key=lambda d: (d['file'], d['pointer'], d['code'], d.get('detail', '')))
        result['errors'] = sum(d['severity'] == 'error' for d in result['diagnostics'])
        result['status'] = 'invalid'
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return {'valid': 0, 'invalid': 1, 'unverified': 2}[result['status']]


if __name__ == '__main__':
    raise SystemExit(main())
