"""Inspect the pinned normative manifest inventory without external dependencies."""
import argparse
import json
from pathlib import Path

SNAPSHOT = Path(__file__).resolve().parent.parent / 'references' / 'canonical-inventory.json'

def inventory():
    return json.loads(SNAPSHOT.read_text(encoding='utf-8'))

def classify(family, definition):
    data = inventory()
    if family not in data['families']:
        raise ValueError('unknown-family')
    return {'family': family, 'definition': definition,
            'registered': definition in data['families'][family],
            'source': data['source']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family', nargs='?')
    parser.add_argument('definition', nargs='?')
    args = parser.parse_args()
    if (args.family is None) != (args.definition is None):
        parser.error('family and definition must be supplied together')
    try:
        print(json.dumps(inventory() if args.family is None else classify(args.family, args.definition)))
    except ValueError as error:
        print(json.dumps({'error': str(error)}))
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
