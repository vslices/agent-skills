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


def validate_reference_shape(ref):
    if not isinstance(ref, dict):
        raise ValueError('invalid external reference')
    kind = ref.get('kind')
    fields = {'kind', 'locator', 'pointer', 'snapshotSha256', 'anchors'}
    if kind in MODEL_KINDS:
        fields |= {'schemaVersion', 'contextId', 'revision'}
        if ref.get('schemaVersion') != '1.0.0' or not _nonempty(ref.get('contextId')) or type(ref.get('revision')) is not int or ref['revision'] < 0:
            raise ValueError('invalid external model metadata')
    elif kind != 'json':
        raise ValueError('invalid external kind')
    def pointer(p):
        return isinstance(p, str) and p.startswith('/') and not re.search(r'~(?![01])', p)
    if set(ref) != fields or not _nonempty(ref.get('locator')) or not pointer(ref.get('pointer')) or not isinstance(ref.get('snapshotSha256'), str) or not re.fullmatch('[0-9a-f]{64}', ref['snapshotSha256']):
        raise ValueError('invalid external reference')
    if not isinstance(ref['anchors'], list):
        raise ValueError('invalid external anchors')
    for a in ref['anchors']:
        if not isinstance(a, dict) or set(a) != {'pointer', 'id'} or not pointer(a['pointer']) or not _nonempty(a['id']):
            raise ValueError('invalid external anchor')

def validate_external_sources(sources):
    for source in sources:
        if 'reference' in source:
            validate_reference_shape(source['reference'])

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('kind')
    p.add_argument('locator')
    p.add_argument('snapshot')
    p.add_argument('pointer')
    a = p.parse_args()
    with open(a.snapshot, encoding='utf-8') as f:
        print(json.dumps(cite_json(a.kind, a.locator, json.load(f), a.pointer), ensure_ascii=False))
