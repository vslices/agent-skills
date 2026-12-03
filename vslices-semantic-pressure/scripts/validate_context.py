#!/usr/bin/env python3
"""Validate local shape, cross-references, derived states and optional revision lineage."""
import argparse
import json
import sys
from context_model import ContextError, validate

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file')
    p.add_argument('--previous',help='previous complete context revision')
    args=p.parse_args()
    try:
        with open(args.file,encoding='utf-8') as f: current=json.load(f)
        previous=None
        if args.previous:
            with open(args.previous,encoding='utf-8') as f: previous=json.load(f)
        index=validate(current,previous)
        print(json.dumps({'ok':True,'revision':current['revision'],
                          'elementCount':len(index),'validatedAgainstPrevious':bool(previous)}))
        return 0
    except (ContextError, ValueError, KeyError, OSError) as ex:
        print(json.dumps({'ok':False,'error':str(ex)},ensure_ascii=False))
        return 1

if __name__=='__main__':sys.exit(main())
