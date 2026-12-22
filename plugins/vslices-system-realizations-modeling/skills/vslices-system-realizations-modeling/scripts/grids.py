"""Read-only projection of exact records from an existing realization context."""
import argparse
from copy import deepcopy
import json
from context_model import validate, refs, visit, require
from external_provenance import cite_json

KINDS = ('space', 'feature', 'capability')


def grid(snapshot, element_id, locator):
    index = validate(snapshot)
    require(element_id in index and index[element_id][0] == 'element',
            'grid-element-not-found')
    root = index[element_id][1]
    require(root['kind'] in KINDS, 'unsupported-grid-kind')
    # Include all explicit incident relation records (also proposals and prior
    # endpoint interpretations). Do not infer edges from free-text fields.
    selected = {element_id}
    for element in snapshot['elements']:
        if element['kind'] != 'relation':
            continue
        endpoints = set()
        for interpretation in element['interpretations']:
            values = [interpretation['value']] + [
                h['before'] for h in interpretation['history']
                if h['field'] == 'value' and isinstance(h['before'], dict)]
            for value in values:
                endpoints.update(value[k] for k in ('from', 'to')
                                 if isinstance(value.get(k), str))
        if element_id in endpoints:
            selected.add(element['id'])
            selected.update(e for e in endpoints if e in index and index[e][0] == 'element')
    # Preserve the entire element record, not just its selected value.
    interpretations = {a['id'] for e in snapshot['elements'] if e['id'] in selected
                       for a in e['interpretations']}
    relevant = selected | interpretations
    questions = {q['id'] for q in snapshot['openQuestions']
                 if selected.intersection(q['elementIds'])}
    consequences = {c['id'] for c in snapshot['pendingConsequences']
                    if selected.intersection(c['affectedElementIds'])
                    or interpretations.intersection(c['originInterpretationIds'])}
    relevant |= questions | consequences
    source_ids = set()
    for ident in interpretations:
        source_ids.update(r for r in refs('interpretation', index[ident][1])
                          if index[r][0] == 'source')
    relevant |= source_ids
    pointers = []
    # Root first; subsequent records in original collection order.
    root_pointer = '/elements/' + str(snapshot['elements'].index(root))
    pointers.append(root_pointer)
    for bucket, ids in [('elements', selected), ('openQuestions', questions),
                        ('pendingConsequences', consequences), ('sources', source_ids)]:
        for n, record in enumerate(snapshot[bucket]):
            pointer = f'/{bucket}/{n}'
            if record['id'] in ids and pointer != root_pointer:
                pointers.append(pointer)
    for n, event in enumerate(snapshot['events']):
        if relevant.intersection(event['targetIds']):
            pointers.append(f'/events/{n}')
    sources, entries = [], []
    for pointer in pointers:
        bucket, n = pointer[1:].split('/')
        sources.append(cite_json('system-realizations-modeling', locator, snapshot, pointer))
        entries.append({'sourceIndex': len(sources)-1,
                        'value': deepcopy(snapshot[bucket][int(n)])})
    return {'text': 'Realization grid: ' + root['kind'] + ' / ' + element_id,
            'sources': sources,
            'structured': {'format': 'json-excerpts-v1',
                           'profile': 'system-realizations-grid-v1', 'entries': entries}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('context')
    p.add_argument('element_id')
    p.add_argument('--locator', required=True)
    a = p.parse_args()
    from context_model import load
    print(json.dumps(grid(load(a.context), a.element_id, a.locator),
                     ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == '__main__':
    main()
