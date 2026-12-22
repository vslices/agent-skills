#!/usr/bin/env python3
"""Validate local shape, cross-references, derived states and optional revision lineage."""
import argparse
import json
import sys
from pathlib import Path
from context_model import ContextError, validate

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file')
    p.add_argument('--previous',help='previous complete context revision')
    p.add_argument('--schema', action='store_true', help='also validate complete JSON Schema (requires jsonschema)')
    args=p.parse_args()
    try:
        with open(args.file,encoding='utf-8') as f: current=json.load(f)
        previous=None
        if args.previous:
            with open(args.previous,encoding='utf-8') as f: previous=json.load(f)
        if args.schema:
            try:
                from jsonschema import Draft202012Validator
            except ImportError:
                raise ContextError('schema validation requires jsonschema')
            schema=json.loads((Path(__file__).resolve().parent.parent/'assets/context.schema.json').read_text(encoding='utf-8'))
            validator=Draft202012Validator(schema)
            for document in [current] + ([previous] if previous is not None else []):
                error=next(validator.iter_errors(document),None)
                if error:
                    raise ContextError(f'schema: {error.json_path}: {error.message}')
        index=validate(current,previous)
        print(json.dumps({'ok':True,'revision':current['revision'],
                          'elementCount':len(index),'validatedAgainstPrevious':bool(previous),'schemaValidated':args.schema}))
        return 0
    except (ContextError, ValueError, KeyError, OSError) as ex:
        print(json.dumps({'ok':False,'error':str(ex)},ensure_ascii=False))
        return 1

if __name__=='__main__':sys.exit(main())
