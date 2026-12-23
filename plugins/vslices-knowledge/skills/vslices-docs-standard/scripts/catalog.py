"""List concise authoring perspectives, without loading whole definitions into agent context."""
import argparse
import json

from vocabulary import inventory
from composition import composition_inventory

FAMILIES = ('document', 'nexus', 'path')
SELECTION = {
    'document': 'Explain one target through a specific question and evidence-backed answers.',
    'nexus': 'Compose independent perspectives about one target without owning their content.',
    'path': 'Navigate a continuity objective across relevant points and connections.',
}
TYPELESS = ('Prefer a relevant registered type. If none fits the intended responsibility, '
            'choose an explicit typeless instance with a concrete responsibility and reason. '
            'An unknown named type is an error, not a typeless fallback.')


def catalog(family=None, typ=None):
    if family is not None and family not in FAMILIES:
        raise ValueError('unknown-authoring-family')
    if typ is not None and family is None:
        raise ValueError('family-required-for-type')
    canonical = inventory()
    composition = composition_inventory()
    entries = {
        'document': [{'type': d['type'], 'question': d['question']['text']}
                     for d in canonical['documents']],
        'nexus': [{'type': n['type'], 'scopes': n.get('scopes', []),
                   'perspectives': [
                       {k: v for k, v in r.items() if k != 'role'}
                       for r in n.get('recommendations', [])],
                   **({'questions': [q['text'] for q in n['questions']]}
                      if n.get('questions') else {})}
                  for n in composition['nexus']],
        'path': [{'type': p['type'], 'question': p['question']['text'],
                  'purpose': p['purpose'].strip()}
                 for p in composition['continuity-paths']],
    }
    result = {}
    for name in FAMILIES if family is None else (family,):
        options = [e for e in entries[name] if typ is None or e['type'] == typ]
        if typ is not None and len(options) != 1:
            raise ValueError('unknown-authoring-type')
        result[name] = {'responsibility': SELECTION[name], 'types': options}
    return {'source': canonical['source'], 'selection': TYPELESS, 'families': result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--family', choices=FAMILIES)
    parser.add_argument('--type')
    args = parser.parse_args()
    try:
        print(json.dumps(catalog(args.family, args.type), ensure_ascii=False))
    except ValueError as error:
        print(json.dumps({'error': str(error)}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
