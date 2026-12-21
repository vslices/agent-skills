"""Shared wire contract for a declared SRM grid; not a semantic model."""
import re

PROFILE = 'system-realizations-grid-v1'
KINDS = ('space', 'feature', 'capability')


def identify(fragment):
    block = fragment.get('structured', {})
    if block.get('profile') != PROFILE:
        return None
    def require(condition):
        if not condition:
            raise ValueError('invalid-realization-grid-profile')
    entries = block['entries']
    sources = fragment['sources']
    require(len(entries) == len(sources))
    first = entries[0]
    root = first['value']
    source = sources[first['sourceIndex']]
    require(isinstance(root, dict) and root.get('kind') in KINDS
            and isinstance(root.get('id'), str) and bool(root['id'])
            and 'currentInterpretationId' in root
            and isinstance(root.get('interpretations'), list))
    require(re.fullmatch(r'/elements/(0|[1-9][0-9]*)', source.get('pointer', '')) is not None)
    scope = ('kind', 'locator', 'schemaVersion', 'contextId', 'revision', 'snapshotSha256')
    require(source.get('kind') == 'system-realizations-modeling'
            and all(field in source for field in scope)
            and source['schemaVersion'] == '1.0.0'
            and isinstance(source['contextId'], str) and bool(source['contextId'])
            and type(source['revision']) is int and source['revision'] >= 0
            and isinstance(source['snapshotSha256'], str)
            and re.fullmatch('[0-9a-f]{64}', source['snapshotSha256']) is not None)
    seen = set()
    for entry in entries:
        ref = sources[entry['sourceIndex']]
        record = entry['value']
        pointer = ref.get('pointer', '')
        require(all(ref.get(field) == source[field] for field in scope))
        require(isinstance(pointer, str) and
                re.fullmatch(r'/(elements|openQuestions|pendingConsequences|sources|events)/(0|[1-9][0-9]*)', pointer) is not None
                and pointer not in seen and isinstance(record, dict)
                and isinstance(record.get('id'), str) and bool(record['id'])
                and ref.get('anchors') == [{'pointer': pointer, 'id': record['id']}])
        seen.add(pointer)
    current = root['currentInterpretationId']
    matches = [a for a in root['interpretations'] if isinstance(a, dict) and a.get('id') == current]
    require(current is None or (isinstance(current, str) and len(matches) == 1))
    selected = matches[0] if current is not None else None
    return {'profile': PROFILE, 'kind': root['kind'], 'elementId': root['id'],
            'contextId': source['contextId'], 'sourceRevision': source['revision'],
            'sourceDigest': source['snapshotSha256'], 'locator': source['locator'],
            'currentInterpretationId': current,
            'state': selected.get('state') if selected else None,
            'effect': selected.get('effect') if selected else None}


def identity(info):
    return info['contextId'], info['elementId']
