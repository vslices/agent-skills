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
