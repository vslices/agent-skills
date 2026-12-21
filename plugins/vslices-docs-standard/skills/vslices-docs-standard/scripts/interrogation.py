"""Experimental documentary question plan, not a discovery history or persisted Document."""
from authoring import prepare
from uuid import uuid4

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

def answer(plan, question_id, text, sources):
    """Record current explanatory content with explicit provenance; None selects root."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError('answer-required')
    if question_id is not None and not any(q['id'] == question_id for q in plan['questions']):
        raise ValueError('unknown-question')
    if not isinstance(sources, list) or not sources:
        raise ValueError('sources-required')
    from copy import deepcopy
    for source in sources:
        if not isinstance(source, dict) or not all(isinstance(source.get(k), str) and source[k].strip() for k in ('kind', 'locator')):
            raise ValueError('invalid-source')
        if source['kind'] in ('semantic-pressure', 'work-semantics-modeling', 'system-realizations-modeling'):
            if not all(isinstance(source.get(k), str) and source[k].strip() for k in ('contextId', 'elementId', 'interpretationId')) or type(source.get('revision')) not in (str, int) or not str(source['revision']).strip() or type(source.get('schemaVersion')) not in (str, int) or not str(source['schemaVersion']).strip():
                raise ValueError('incomplete-model-provenance')
    result = deepcopy(plan)
    entry = {'text': text.strip(), 'sources': deepcopy(sources)}
    if question_id is None:
        result['rootAnswer'] = entry
    else:
        next(q for q in result['questions'] if q['id'] == question_id)['answer'] = entry
    return result
