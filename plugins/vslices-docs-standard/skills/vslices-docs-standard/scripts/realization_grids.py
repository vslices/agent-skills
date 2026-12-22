"""DI-07: integrate a supplied SRM grid without running or changing SRM."""
from copy import deepcopy
from interrogation import answer_fragments, set_tags
from persistence import fragment as validate_fragment
from provenance import validate_sources, verify_structured
from grid_profile import identify, identity


def prepare_grid(export, snapshots):
    candidate = deepcopy(export)
    if set(candidate) != {'text', 'sources', 'structured'}:
        raise ValueError('grid-export-required')
    validate_fragment({'id': 'candidate', **candidate})
    info = identify(candidate)
    if info is None:
        raise ValueError('declared-realization-grid-required')
    validate_sources(candidate['sources'], snapshots)
    verify_structured(candidate, snapshots)
    return candidate, info


def slots(plan):
    if 'rootAnswer' in plan:
        yield plan['rootId'], plan['rootAnswer']
    for q in plan['questions']:
        if 'answer' in q:
            yield q['id'], q['answer']


def require_document(plan, question_id):
    if plan['artifact']['kind'] != 'document':
        raise ValueError('grid-document-required')
    qid = plan['rootId'] if question_id is None else question_id
    if qid != plan['rootId'] and not any(q['id'] == qid for q in plan['questions']):
        raise ValueError('unknown-question')
    return qid


def document_grid(plan, question_id, export, *, snapshots, annex=()):
    """Initial authoring only; do not replace an answer or clear a limitation."""
    qid = require_document(plan, question_id)
    if 'revision' in plan:
        raise ValueError('persisted-grid-use-operations')
    if any(owner == qid for owner, _ in slots(plan)):
        raise ValueError('answer-already-exists')
    owner = plan if qid == plan['rootId'] else next(q for q in plan['questions'] if q['id'] == qid)
    if 'rootLimitation' in owner or 'limitation' in owner:
        raise ValueError('clear-limitation-explicitly')
    candidate, info = prepare_grid(export, snapshots)
    if any(identify(f) and identity(identify(f)) == identity(info)
           for _, answer in slots(plan) for f in answer['fragments']):
        raise ValueError('grid-already-documented')
    if any(identify(f) for f in annex):
        raise ValueError('grid-annex-use-separate-authoring')
    result = answer_fragments(plan, qid, [candidate, *annex], snapshots=snapshots)
    return set_tags(result, list(dict.fromkeys([*result.get('tags', []), info['kind']])))


def grid_operations(instance, question_id, export, *, snapshots):
    """Return explicit edit operations; apply using editing.edit_file with digest."""
    qid = require_document(instance, question_id)
    candidate, info = prepare_grid(export, snapshots)
    found = [(owner, f, previous) for owner, answer in slots(instance)
             for f in answer['fragments'] if (previous := identify(f)) is not None
             and identity(previous) == identity(info)]
    if len(found) > 1:
        raise ValueError('ambiguous-documentary-grid')
    if found:
        owner, existing, previous = found[0]
        if owner != qid:
            raise ValueError('grid-belongs-to-different-question')
        if previous['kind'] != info['kind']:
            raise ValueError('grid-kind-changed')
        operations = [{'op':'update','kind':'fragment','id':existing['id'],'data':candidate}]
    else:
        existing_answer = next((a for owner, a in slots(instance) if owner == qid), None)
        if existing_answer:
            operations = [{'op':'add','kind':'fragment','parent':existing_answer['id'],'data':candidate}]
        else:
            operations = [{'op':'add','kind':'answer','parent':qid,'data':{'fragments':[candidate]}}]
    if info['kind'] not in instance.get('tags', []):
        operations.append({'op':'set-tags','tags':[*instance.get('tags', []),info['kind']],
                           'reason':'Classify documented realization grid'})
    return operations
