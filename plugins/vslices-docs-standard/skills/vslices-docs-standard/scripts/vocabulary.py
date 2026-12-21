"""Inspect the pinned normative manifest inventory without external dependencies."""
import argparse
import json
import re
from pathlib import Path

SNAPSHOT = Path(__file__).resolve().parent.parent / 'references' / 'canonical-inventory.json'

def validate_inventory(data):
    def require(condition):
        if not condition:
            raise ValueError('invalid-vocabulary-inventory')
    def sha(value):
        return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{40}', value) is not None
    require(isinstance(data, dict) and set(data) == {'source', 'families', 'documents'})
    source = data['source']
    require(isinstance(source, dict) and set(source) == {'repository', 'path', 'blob'})
    require(source['repository'] == 'vslices/docs-standard' and source['path'] == 'manifest.yaml' and sha(source['blob']))
    families = data['families']
    require(isinstance(families, dict) and set(families) == {'documents', 'nexus', 'continuity-paths', 'support-notes'})
    for family, paths in families.items():
        require(isinstance(paths, list))
        require(all(isinstance(path, str) and re.fullmatch(re.escape(family) + r'/[a-z0-9-]+[.]yml', path) for path in paths))
        require(len(paths) == len(set(paths)))
    entries = data['documents']
    require(isinstance(entries, list))
    types, paths = set(), set()
    for entry in entries:
        require(isinstance(entry, dict) and set(entry) == {'path', 'blob', 'type', 'question'})
        kind, path, question = entry['type'], entry['path'], entry['question']
        require(isinstance(kind, str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', kind))
        require(isinstance(path, str) and path in families['documents'] and path not in paths and kind not in types and sha(entry['blob']))
        require(isinstance(question, dict) and set(question) == {'id', 'text'})
        require(all(isinstance(question[k], str) and question[k].strip() for k in ('id', 'text')))
        types.add(kind)
        paths.add(path)
    require(paths == set(families['documents']))
    return data

def inventory():
    return validate_inventory(json.loads(SNAPSHOT.read_text(encoding='utf-8')))

def classify(family, definition):
    data = inventory()
    if family not in data['families']:
        raise ValueError('unknown-family')
    return {'family': family, 'definition': definition,
            'registered': definition in data['families'][family],
            'source': data['source']}

def document_type(value):
    matches = [entry for entry in inventory()['documents'] if entry['type'] == value]
    if len(matches) != 1:
        raise ValueError('unknown-or-ambiguous-document-type')
    return matches[0]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family', nargs='?')
    parser.add_argument('definition', nargs='?')
    parser.add_argument('--document-type')
    args = parser.parse_args()
    if args.document_type is not None:
        if args.family is not None or args.definition is not None:
            parser.error('document type and membership queries are mutually exclusive')
        try:
            print(json.dumps(document_type(args.document_type), ensure_ascii=False))
        except ValueError as error:
            print(json.dumps({'error': str(error)}))
            return 1
        return 0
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
