"""Prepare a documentary authoring responsibility; never fabricate an answer."""
import argparse
import json
from vocabulary import document_type
from targets import key

def prepare(target, perspective):
    target = key(target)
    definition = document_type(perspective)
    return {'target': target, 'type': definition['type'],
            'question': definition['question'],
            'definition': {'path': definition['path'], 'blob': definition['blob']}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target')
    parser.add_argument('perspective')
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.target, args.perspective), ensure_ascii=False))
    except ValueError as error:
        print(json.dumps({'error': str(error)}))
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
