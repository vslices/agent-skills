"""DS-08: identity-addressed, single-artifact edits with scoped validation."""
import argparse
from contextlib import ExitStack
from copy import deepcopy
import fcntl
import json
from pathlib import Path
from uuid import uuid4

import persistence
from provenance import _digest
from validation import Validator, read_json, validate_scope
from interrogation import add_question
from composition import add_defined_path_question, validate_reference


class EditError(ValueError):
    def __init__(self, code, report=None):
        super().__init__(code)
        self.report = report


def require(condition, code):
    if not condition:
        raise EditError(code)


def fields(item, required, optional=()):
    require(isinstance(item, dict) and set(required) <= item.keys()
            and item.keys() <= set(required) | set(optional), 'invalid-operation-fields')


def find(items, ident):
    matches = [item for item in items if item['id'] == ident]
    require(len(matches) == 1, 'unknown-or-ambiguous-edit-id')
    return matches[0]


def question_slot(instance, ident):
    if 'rootId' in instance and ident == instance['rootId']:
        return instance, 'rootAnswer', 'rootLimitation'
    return find(instance['questions'], ident), 'answer', 'limitation'


def answer_slots(instance):
    if 'rootAnswer' in instance:
        yield instance, 'rootAnswer'
    for q in instance['questions']:
        if 'answer' in q:
            yield q, 'answer'


def answer_slot(instance, ident):
    matches = [(q, key) for q, key in answer_slots(instance) if q[key]['id'] == ident]
    require(len(matches) == 1, 'unknown-or-ambiguous-edit-id')
    return matches[0]


def fragment_list(instance, ident):
    matches = [q[key]['fragments'] for q, key in answer_slots(instance)
               if any(f['id'] == ident for f in q[key]['fragments'])]
    require(len(matches) == 1, 'unknown-or-ambiguous-edit-id')
    return matches[0]


COLLECTIONS = {'question': 'questions', 'point': 'points',
               'connection': 'connections', 'reference': 'references'}
DATA_FIELDS = {
    'question': ({'text', 'reason', 'parent'}, set()),
    'fragment': ({'text', 'sources'}, {'structured'}),
    'point': ({'questionId', 'label', 'sources'}, {'targetId'}),
    'connection': ({'from', 'to', 'relation', 'sources'}, set()),
    'reference': ({'from', 'to', 'relation', 'reason', 'sources'}, set()),
}
CHECKS = {'fragment': persistence.fragment, 'point': persistence.point,
          'connection': persistence.connection, 'reference': persistence.reference}


def collection(instance, kind):
    require(kind in COLLECTIONS and COLLECTIONS[kind] in instance, 'invalid-edit-kind-for-family')
    return instance[COLLECTIONS[kind]]


def check_evidence(verifier, item):
    """Require exact revisions for newly supplied JSON evidence, not untouched evidence."""
    verifier.diagnostics.clear()
    verifier.check_sources('@edit', '/sources', item['sources'])
    verifier.check_structured('@edit', '', item)
    if any(d['severity'] == 'error' or d['code'] == 'source-revision-unavailable'
           for d in verifier.diagnostics):
        raise EditError('changed-evidence-not-verified', verifier.report(0))
    # Non-JSON evidence remains explicitly unverified in the final report.


def insert(instance, kind, op, verifier):
    data = deepcopy(op['data'])
    if kind == 'question':
        fields(op, ('op', 'kind', 'data'))
        fields(data, ('reason', 'parent'), ('text', 'definitionId'))
        require(('text' in data) != ('definitionId' in data), 'question-text-or-definition-required')
        if 'definitionId' in data:
            return add_defined_path_question(instance, data['definitionId'], data['reason'], data['parent'])
        return add_question(instance, data['text'], data['reason'], data['parent'])
    if kind == 'answer':
        fields(op, ('op', 'kind', 'parent', 'data'))
        fields(data, ('fragments',))
        require(instance['artifact']['kind'] != 'path', 'path-answers-use-graph')
        owner, akey, lkey = question_slot(instance, op['parent'])
        require(akey not in owner, 'answer-already-exists')
        require(lkey not in owner, 'clear-limitation-explicitly')
        require(isinstance(data['fragments'], list) and bool(data['fragments']), 'answer-fragments-required')
        items = []
        for fragment in data['fragments']:
            fields(fragment, ('text', 'sources'), ('structured',))
            item = {'id': str(uuid4()), **fragment}
            persistence.fragment(item)
            check_evidence(verifier, item)
            items.append(item)
        owner[akey] = {'id': str(uuid4()), 'fragments': items}
        return instance
    if kind == 'fragment':
        fields(op, ('op', 'kind', 'parent', 'data'))
        owner, akey = answer_slot(instance, op['parent'])
        items = owner[akey]['fragments']
    else:
        fields(op, ('op', 'kind', 'data'))
        items = collection(instance, kind)
    required, optional = DATA_FIELDS[kind]
    fields(data, required, optional)
    item = {'id': str(uuid4()), **data}
    CHECKS[kind](item)
    check_evidence(verifier, item)
    items.append(item)
    return instance


def update(instance, kind, op, verifier):
    fields(op, ('op', 'kind', 'id', 'data'))
    require(kind in DATA_FIELDS, 'invalid-update-kind')
    data = deepcopy(op['data'])
    required, optional = DATA_FIELDS[kind]
    fields(data, (), required | optional)
    require(bool(data), 'empty-update')
    items = fragment_list(instance, op['id']) if kind == 'fragment' else collection(instance, kind)
    item = find(items, op['id'])
    if kind == 'question':
        if 'definitionId' in item:
            require(set(data) <= {'reason'}, 'defined-question-responsibility-fixed')
        if 'parent' in data and 'rootId' in instance and data['parent'] == instance['rootId']:
            data['parent'] = None
        item.update(data)
        persistence.question(item, instance['artifact']['kind'])
    else:
        require('sources' in data, 'changed-content-requires-sources')
        if kind == 'point' and data.get('targetId', False) is None:
            item.pop('targetId', None)
            data.pop('targetId')
        if kind == 'fragment' and 'structured' in data and data['structured'] is None:
            item.pop('structured', None)
            data.pop('structured')
        item.update(data)
        CHECKS[kind](item)
        check_evidence(verifier, item)
    return instance


def remove(instance, kind, op, complete):
    fields(op, ('op', 'kind', 'id', 'reason'))
    persistence.text(op['reason'])
    require(complete or kind == 'reference', 'removal-requires-complete-scope')
    if kind == 'answer':
        owner, akey = answer_slot(instance, op['id'])
        del owner[akey]
        return instance
    items = fragment_list(instance, op['id']) if kind == 'fragment' else collection(instance, kind)
    item = find(items, op['id'])
    if kind == 'fragment':
        require(len(items) > 1, 'remove-answer-explicitly')
    if kind == 'question':
        require(not {'answer', 'limitation'} & item.keys(), 'remove-question-content-explicitly')
    items.remove(item)
    return instance


def edit_limitation(instance, op, verifier):
    if op['op'] == 'clear-limitation':
        fields(op, ('op', 'id', 'reason'))
        persistence.text(op['reason'])
        owner, _, lkey = question_slot(instance, op['id'])
        require(lkey in owner, 'limitation-not-found')
        del owner[lkey]
    else:
        fields(op, ('op', 'id', 'data'))
        owner, akey, lkey = question_slot(instance, op['id'])
        data = deepcopy(op['data'])
        persistence.limitation(data)
        require(data['status'] == 'partial' or akey not in owner, 'remove-answer-explicitly')
        check_evidence(verifier, data)
        for position in data.get('positions', []):
            check_evidence(verifier, position)
        owner[lkey] = data
    return instance


def apply_operations(previous, operations, *, snapshots=(), complete=False):
    """Build a candidate on a copy. Graph/scope integrity is checked before commit."""
    persistence.validate(previous)
    require(isinstance(operations, list) and bool(operations), 'operations-required')
    verifier = Validator(snapshots, complete)
    instance = deepcopy(previous)
    for op in operations:
        require(isinstance(op, dict) and isinstance(op.get('op'), str), 'invalid-edit-operation')
        action = op['op']
        if action == 'set-tags':
            fields(op, ('op', 'tags', 'reason'))
            persistence.text(op['reason'])
            from interrogation import set_tags
            instance = set_tags(instance, op['tags'])
        elif action in ('set-limitation', 'clear-limitation'):
            instance = edit_limitation(instance, op, verifier)
        else:
            kind = op.get('kind')
            require(isinstance(kind, str) and kind in set(DATA_FIELDS) | {'answer'}, 'invalid-edit-kind')
            if action == 'add':
                # Validate presence before accessing data.
                require('data' in op, 'invalid-operation-fields')
                instance = insert(instance, kind, op, verifier)
            elif action == 'update':
                instance = update(instance, kind, op, verifier)
            elif action == 'remove':
                instance = remove(instance, kind, op, complete)
            else:
                raise EditError('unknown-edit-operation')
        persistence.validate(instance)
    return instance


def node_contents(instance):
    """Stable identities for change/impact reporting, including containing nodes."""
    art = instance['artifact']['id']
    nodes = {('artifact', art): instance}
    if 'rootId' in instance:
        nodes['question', instance['rootId']] = {
            k: instance[k] for k in ('responsibility', 'rootAnswer', 'rootLimitation') if k in instance}
    for kind, key in COLLECTIONS.items():
        for value in instance.get(key, []):
            nodes[kind, value['id']] = value
    for owner, key in answer_slots(instance):
        answer = owner[key]
        nodes['answer', answer['id']] = answer
        for fragment in answer['fragments']:
            nodes['fragment', fragment['id']] = fragment
    return nodes


def changes_and_impacts(previous, candidate, scope):
    old, new = node_contents(previous), node_contents(candidate)
    changed = []
    for address in sorted(old.keys() | new.keys()):
        if old.get(address) != new.get(address):
            changed.append({'kind': address[0], 'nodeId': address[1],
                            'change': 'added' if address not in old else 'removed' if address not in new else 'updated'})
    impacted = {(n['kind'], n['nodeId']) for n in changed}
    aid = previous['artifact']['id']
    incoming = []
    for file, instance in sorted(scope.items()):
        for ref in instance['references']:
            dest = ref['to']
            if dest['artifactId'] == aid and (dest['kind'], dest['nodeId']) in impacted:
                incoming.append({'file': file, 'artifactId': instance['artifact']['id'],
                                 'referenceId': ref['id'], 'target': deepcopy(dest)})
    return changed, incoming


def edit_file(registry, destination, scope_paths, operations, *, snapshots=(),
              complete=False, expected=None, apply=False):
    """Validate and optionally write one file. All cooperating writers are locked
    for the explicitly supplied registry and instance paths during the operation."""
    registry, destination = Path(registry).resolve(), Path(destination).resolve()
    paths = sorted({destination, *(Path(p).resolve() for p in scope_paths)})
    require(registry not in paths, 'registry-is-not-an-instance')
    require(not apply or isinstance(expected, str), 'expected-snapshot-required')
    snapshots = list(snapshots)
    with ExitStack() as stack:
        for path in sorted({registry, *paths}):
            lock = stack.enter_context(open(str(path) + '.lock', 'a'))
            fcntl.flock(lock, fcntl.LOCK_EX)
        registry_data = read_json(registry)
        scope = {str(p): persistence.load(p) for p in paths}
        label = str(destination)
        previous = scope[label]
        token = _digest(previous)
        require(expected is None or token == expected, 'stale-instance')
        candidate = apply_operations(previous, operations, snapshots=snapshots, complete=complete)
        before_refs = {r['id']: r for r in previous['references']}
        scope[label] = candidate
        validation = validate_scope(registry_data, scope, snapshots=snapshots,
                                    complete=complete, registry_label=str(registry))
        if validation['errors']:
            raise EditError('candidate-invalid', validation)
        # New/edited references must resolve even if pre-existing references are outside the scope.
        for ref in candidate['references']:
            if before_refs.get(ref['id']) != ref:
                validate_reference(ref, list(scope.values()))
        changes, incoming = changes_and_impacts(previous, candidate, scope)
        if apply:
            saved = persistence._save_locked(destination, candidate, previous=previous)
        else:
            saved = candidate
        return {'status': 'applied' if apply else 'preview', 'artifactId': previous['artifact']['id'],
                'baseSha256': token, 'baseRevision': previous['revision'],
                'revision': saved['revision'] if apply else previous['revision'] + int(bool(changes)),
                'changes': changes, 'incomingReviewCandidates': incoming, 'validation': validation}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True, type=Path)
    parser.add_argument('--source', nargs=2, action='append', default=[], metavar=('LOCATOR', 'FILE'))
    parser.add_argument('--scope', action='append', default=[], type=Path)
    parser.add_argument('--complete', action='store_true')
    parser.add_argument('--operations', required=True, type=Path)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--expect', help='Base snapshot SHA256 returned by preview')
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    try:
        result = edit_file(args.registry, args.destination, args.scope, read_json(args.operations),
                           snapshots=[(locator, read_json(path)) for locator, path in args.source],
                           complete=args.complete, expected=args.expect, apply=args.apply)
        code = 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        result = {'status': 'rejected', 'error': str(exc)}
        if isinstance(exc, EditError) and exc.report is not None:
            result['validation'] = exc.report
        code = 1
    print(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
