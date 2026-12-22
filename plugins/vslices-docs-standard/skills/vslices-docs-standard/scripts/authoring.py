"""Prepare a documentary authoring responsibility; never fabricate an answer."""
import argparse
import json
from vocabulary import document_type
from targets import key

def _required_text(value, error):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(error)
    return value.strip()


def custom_responsibility(reason, *, question=None, purpose=None):
    """An explicit instance-specific responsibility, never a normative definition."""
    result = {'typelessReason': _required_text(reason, 'typeless-reason-required')}
    if purpose is not None:
        if question is not None:
            raise ValueError('ambiguous-custom-responsibility')
        result['purpose'] = _required_text(purpose, 'custom-purpose-required')
    else:
        result['question'] = {'text': _required_text(question, 'custom-question-required')}
    return result


def prepare(target, perspective, *, question=None, reason=None):
    target = key(target)
    if perspective is None:
        return {'target': target, **custom_responsibility(reason, question=question)}
    if question is not None or reason is not None:
        raise ValueError('unexpected-typeless-options')
    definition = document_type(perspective)
    return {'target': target, 'type': definition['type'],
            'question': definition['question'],
            'definition': {'path': definition['path'], 'blob': definition['blob']}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target')
    parser.add_argument('perspective', nargs='?')
    parser.add_argument('--typeless', action='store_true')
    parser.add_argument('--question')
    parser.add_argument('--reason')
    args = parser.parse_args()
    if args.typeless == (args.perspective is not None):
        parser.error('select a registered perspective or --typeless explicitly')
    try:
        print(json.dumps(prepare(args.target, args.perspective, question=args.question,
                                 reason=args.reason), ensure_ascii=False))
    except ValueError as error:
        print(json.dumps({'error': str(error)}))
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
