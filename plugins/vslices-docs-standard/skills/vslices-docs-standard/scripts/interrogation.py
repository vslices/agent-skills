"""Incremental documentary authoring on one in-memory instance, not discovery."""
from authoring import prepare
from uuid import uuid4
from copy import deepcopy
from provenance import validate_sources, verify_structured
from persistence import fragment as validate_fragment, tags as validate_tags
from targets import key, load

def start(target, perspective, *, question=None, reason=None):
    return {'responsibility': prepare(target, perspective, question=question, reason=reason), 'rootId': str(uuid4()), 'questions': []}

def read_association(registry, artifact_id, kind, continuity):
    """Resolve a registered association in one read, with no write or registration."""
    if not isinstance(continuity, str) or not continuity.strip():
        raise ValueError('continuity-context-required')
    artifact_id = key(artifact_id)
    keys, _, artifacts, _, ids = load(registry)
    if keys and not ids:
        raise ValueError('migration-required')
    item = artifacts.get(artifact_id)
    if item is None:
        raise ValueError('artifact-not-found')
    if item['kind'] != kind:
        raise ValueError(kind + '-required')
    reverse = {v: k for k, v in ids.items()}
    return artifact_id, item, reverse, continuity.strip()


def start_document(registry, artifact_id, continuity, *, question=None, reason=None):
    """Start one new instance; do not call again to continue existing content."""
    artifact_id, item, reverse, continuity = read_association(
        registry, artifact_id, 'document', continuity)
    instance = start(reverse[item['target']], item['perspective'], question=question, reason=reason)
    instance['artifact'] = {'id': artifact_id, 'kind': 'document',
                            'targetId': item['target']}
    instance['continuity'] = continuity
    instance['references'] = []
    return instance

def _question_id(plan, question_id):
    return None if question_id == plan.get('rootId') else question_id


def add_question(plan, text, reason, parent=None):
    if not all(isinstance(v, str) and v.strip() for v in (text, reason)):
        raise ValueError('question-and-reason-required')
    questions = plan['questions']
    parent = _question_id(plan, parent)
    if parent is not None and not any(q['id'] == parent for q in questions):
        raise ValueError('unknown-parent-question')
    normalized = ' '.join(text.casefold().split())
    root = plan['responsibility'].get('question', {}).get('text', '')
    if normalized == ' '.join(root.casefold().split()) or any(q['parent'] == parent and ' '.join(q['text'].casefold().split()) == normalized for q in questions):
        raise ValueError('duplicate-question')
    question = {'id': str(uuid4()), 'text': text.strip(), 'reason': reason.strip(), 'parent': parent}
    result = deepcopy(plan)
    result['questions'].append(question)
    return result

def answer(plan, question_id, text, sources, *, snapshots=None):
    """Convenience for an answer consisting of one semantic fragment."""
    return answer_fragments(plan, question_id, [{'text': text, 'sources': sources}], snapshots=snapshots)

def answer_fragments(plan, question_id, fragments, *, snapshots=None):
    """Record independently attributable fragments; None selects the root."""
    question_id = _question_id(plan, question_id)
    if plan.get('artifact', {}).get('kind') == 'path':
        raise ValueError('path-answers-use-graph')
    if question_id is None and 'rootId' not in plan:
        raise ValueError('explicit-question-required')
    if question_id is not None and not any(q['id'] == question_id for q in plan['questions']):
        raise ValueError('unknown-question')
    if not isinstance(fragments, list) or not fragments:
        raise ValueError('answer-fragments-required')
    previous = (plan.get('rootAnswer') if question_id is None else
                next(q for q in plan['questions'] if q['id'] == question_id).get('answer'))
    existing_ids = {f['id'] for f in previous['fragments']} if previous else set()
    retained = set()
    for fragment in fragments:
        if (not isinstance(fragment, dict) or not {'text', 'sources'} <= set(fragment)
                or set(fragment) - {'id', 'text', 'sources', 'structured'}):
            raise ValueError('invalid-fragment')
        if not isinstance(fragment['text'], str) or not fragment['text'].strip():
            raise ValueError('answer-required')
        if 'id' in fragment:
            ident = fragment['id']
            if not isinstance(ident, str) or ident not in existing_ids or ident in retained:
                raise ValueError('invalid-or-duplicate-fragment-id')
            retained.add(ident)
        validate_sources(fragment['sources'], snapshots)
        validate_fragment({'id': 'candidate', **fragment})
        verify_structured(fragment, snapshots)
    result = deepcopy(plan)
    entry = {'id': previous['id'] if previous else str(uuid4()),
             'fragments': [{'id': f['id'] if 'id' in f else str(uuid4()),
                            'text': f['text'].strip(), 'sources': deepcopy(f['sources']),
                            **({'structured': deepcopy(f['structured'])} if 'structured' in f else {})}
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
    question_id = _question_id(plan, question_id)
    if question_id is None and 'rootId' not in plan:
        raise ValueError('explicit-question-required')
    is_path = plan.get('artifact', {}).get('kind') == 'path'
    result = deepcopy(plan)
    if question_id is None:
        node, answer_key, limit_key = result, 'rootAnswer', 'rootLimitation'
    else:
        node = next((q for q in result['questions'] if q['id'] == question_id), None)
        if node is None:
            raise ValueError('unknown-question')
        answer_key, limit_key = 'answer', 'limitation'
    if status == 'partial':
        if is_path:
            actual_question = question_id if question_id is not None else plan['rootId']
            if not any(p['questionId'] == actual_question for p in plan['points']):
                raise ValueError('partial-point-required')
        elif answer_key not in node:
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
            if not isinstance(position['text'], str) or not position['text'].strip():
                raise ValueError('answer-required')
            validate_sources(position['sources'], snapshots)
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


def set_tags(plan, tags):
    """Classify the artifact; preserve every documentary identity and node."""
    validate_tags(tags)
    result = deepcopy(plan)
    if tags:
        result['tags'] = deepcopy(tags)
    else:
        result.pop('tags', None)
    return result
