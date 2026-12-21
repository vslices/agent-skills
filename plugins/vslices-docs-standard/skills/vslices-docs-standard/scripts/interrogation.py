"""Experimental documentary question plan, not a discovery history or persisted Document."""
from authoring import prepare
from uuid import uuid4
from copy import deepcopy
from provenance import validate_sources

def start(target, perspective):
    return {'responsibility': prepare(target, perspective), 'questions': []}

def add_question(plan, text, reason, parent=None):
    if not all(isinstance(v, str) and v.strip() for v in (text, reason)):
        raise ValueError('question-and-reason-required')
    questions = plan['questions']
    if parent is not None and not any(q['id'] == parent for q in questions):
        raise ValueError('unknown-parent-question')
    normalized = ' '.join(text.casefold().split())
    root = plan['responsibility']['question']['text']
    if normalized == ' '.join(root.casefold().split()) or any(' '.join(q['text'].casefold().split()) == normalized for q in questions):
        raise ValueError('duplicate-question')
    question = {'id': str(uuid4()), 'text': text.strip(), 'reason': reason.strip(), 'parent': parent}
    return {**plan, 'questions': [*questions, question]}

def answer(plan, question_id, text, sources, *, snapshots=None):
    """Convenience for an answer consisting of one semantic fragment."""
    return answer_fragments(plan, question_id, [{'text': text, 'sources': sources}], snapshots=snapshots)

def answer_fragments(plan, question_id, fragments, *, snapshots=None):
    """Record independently attributable fragments; None selects the root."""
    if question_id is not None and not any(q['id'] == question_id for q in plan['questions']):
        raise ValueError('unknown-question')
    if not isinstance(fragments, list) or not fragments:
        raise ValueError('answer-fragments-required')
    for fragment in fragments:
        if not isinstance(fragment, dict) or set(fragment) != {'text', 'sources'}:
            raise ValueError('invalid-fragment')
        if not isinstance(fragment['text'], str) or not fragment['text'].strip():
            raise ValueError('answer-required')
        validate_sources(fragment['sources'], snapshots)
    result = deepcopy(plan)
    entry = {'fragments': [{'text': f['text'].strip(), 'sources': deepcopy(f['sources'])}
                           for f in fragments]}
    if question_id is None:
        result['rootAnswer'] = entry
        result.pop('rootLimitation', None)
    else:
        question = next(q for q in result['questions'] if q['id'] == question_id)
        question['answer'] = entry
        question.pop('limitation', None)
    return result

def limit(plan, question_id, status, reason, sources=None, positions=None, *, snapshots=None):
    """Preserve an explicit source limitation, never infer one from silence."""
    if status not in ('partial', 'unknown', 'conflicting', 'not-applicable'):
        raise ValueError('invalid-limitation-status')
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError('limitation-reason-required')
    result = deepcopy(plan)
    if question_id is None:
        node, answer_key, limit_key = result, 'rootAnswer', 'rootLimitation'
    else:
        node = next((q for q in result['questions'] if q['id'] == question_id), None)
        if node is None:
            raise ValueError('unknown-question')
        answer_key, limit_key = 'answer', 'limitation'
    if status == 'partial' and answer_key not in node:
        raise ValueError('partial-answer-required')
    if sources is None:
        sources = []
    if not isinstance(sources, list):
        raise ValueError('invalid-sources')
    if sources or status != 'conflicting':
        validate_sources(sources, snapshots)
    if status == 'conflicting':
        if not isinstance(positions, list) or len(positions) < 2:
            raise ValueError('conflicting-positions-required')
        for position in positions:
            if not isinstance(position, dict) or set(position) != {'text', 'sources'}:
                raise ValueError('invalid-position')
            answer(plan, question_id, position['text'], position['sources'], snapshots=snapshots)
        if len({' '.join(p['text'].casefold().split()) for p in positions}) < 2:
            raise ValueError('distinct-positions-required')
    elif positions is not None:
        raise ValueError('unexpected-positions')
    if status != 'partial':
        node.pop(answer_key, None)
    node[limit_key] = {'status': status, 'reason': reason.strip(), 'sources': deepcopy(sources)}
    if positions is not None:
        node[limit_key]['positions'] = deepcopy(positions)
    return result
