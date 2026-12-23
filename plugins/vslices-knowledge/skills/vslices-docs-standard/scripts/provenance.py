"""Exact JSON source references, not semantic entailment or source authority."""
import hashlib
import json
import re

MODEL_KINDS = {
    'semantic-pressure': None,
    'work-semantics-modeling': 'work-semantics',
    'system-realizations-modeling': 'system-realizations',
}

def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def _digest(snapshot):
    encoded = json.dumps(snapshot, ensure_ascii=True, sort_keys=True,
                         separators=(',', ':'), allow_nan=False).encode('utf-8')
    return hashlib.sha256(encoded).hexdigest()

def _resolve(snapshot, pointer):
    if not isinstance(pointer, str) or not pointer.startswith('/'):
        raise ValueError('non-root-json-pointer-required')
    node, anchors, path = snapshot, [], ''
    for raw in pointer[1:].split('/'):
        if re.search(r'~(?![01])', raw):
            raise ValueError('invalid-json-pointer-escape')
        key = raw.replace('~1', '/').replace('~0', '~')
        path += '/' + raw
        if isinstance(node, dict) and key in node:
            node = node[key]
        elif isinstance(node, list) and re.fullmatch(r'0|[1-9][0-9]*', key):
            if int(key) >= len(node):
                raise ValueError('unresolved-json-pointer')
            node = node[int(key)]
        else:
            raise ValueError('unresolved-json-pointer')
        if isinstance(node, dict) and _nonempty(node.get('id')):
            anchors.append({'pointer': path, 'id': node['id']})
    return node, anchors

def cite_json(kind, locator, snapshot, pointer):
    """Derive provenance from the supplied snapshot; locator identifies that input."""
    if not _nonempty(kind) or not _nonempty(locator):
        raise ValueError('invalid-source')
    if kind not in MODEL_KINDS and kind != 'json':
        raise ValueError('unsupported-json-source-kind')
    _, anchors = _resolve(snapshot, pointer)
    reference = {'kind': kind, 'locator': locator, 'pointer': pointer,
                 'snapshotSha256': _digest(snapshot), 'anchors': anchors}
    if kind in MODEL_KINDS:
        expected_kind = MODEL_KINDS[kind]
        if (not isinstance(snapshot, dict)
                or snapshot.get('schemaVersion') != '1.0.0'
                or not _nonempty(snapshot.get('contextId'))
                or type(snapshot.get('revision')) is not int
                or snapshot['revision'] < 0):
            raise ValueError('unsupported-or-invalid-model-snapshot')
        if expected_kind is None:
            if 'kind' in snapshot or not isinstance(snapshot.get('topics'), list):
                raise ValueError('model-kind-mismatch')
        elif snapshot.get('kind') != expected_kind or not isinstance(snapshot.get('elements'), list):
            raise ValueError('model-kind-mismatch')
        reference.update({k: snapshot[k] for k in ('schemaVersion', 'contextId', 'revision')})
    return reference

def resolve_json(source, snapshot):
    """Reject changed snapshots, wrong metadata and anchors; return exact source value."""
    expected = cite_json(source['kind'], source['locator'], snapshot, source.get('pointer'))
    if _digest(expected) != _digest(source):
        raise ValueError('source-reference-mismatch')
    return _resolve(snapshot, source['pointer'])[0]

def snapshot_index(snapshots):
    """Accept legacy locator maps or explicit (locator, snapshot) pairs."""
    index = {}
    pairs = snapshots.items() if isinstance(snapshots, dict) else snapshots
    for locator, snapshot in pairs:
        index.setdefault(locator, {})[_digest(snapshot)] = snapshot
    return index


def validate_sources(sources, snapshots=None):
    if not isinstance(sources, list) or not sources:
        raise ValueError('sources-required')
    index = snapshot_index(snapshots if snapshots is not None else ())
    for source in sources:
        if not isinstance(source, dict) or not all(_nonempty(source.get(k)) for k in ('kind', 'locator')):
            raise ValueError('invalid-source')
        if source['kind'] in MODEL_KINDS or source['kind'] == 'json':
            if source['locator'] not in index:
                raise ValueError('source-snapshot-required')
            candidates = index[source['locator']]
            if source.get('snapshotSha256') not in candidates:
                raise ValueError('source-reference-mismatch')
            resolve_json(source, candidates[source['snapshotSha256']])
        elif 'pointer' in source or 'snapshotSha256' in source:
            raise ValueError('unsupported-json-source-kind')


def verify_structured(fragment, snapshots=None):
    """Require exact value equality, not merely a resolvable citation."""
    if 'structured' not in fragment:
        return
    index = snapshot_index(snapshots if snapshots is not None else ())
    for entry in fragment['structured']['entries']:
        source = fragment['sources'][entry['sourceIndex']]
        candidates = index.get(source['locator'], {})
        if source.get('snapshotSha256') not in candidates:
            raise ValueError('source-snapshot-required')
        expected = resolve_json(source, candidates[source['snapshotSha256']])
        if _digest(expected) != _digest(entry['value']):
            raise ValueError('structured-value-mismatch')
