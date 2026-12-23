"""Shared authoring of Nexus and Continuity Path instances, without persistence."""
from copy import deepcopy
import json
from pathlib import Path
import re
from uuid import uuid4

from interrogation import read_association, add_question
from authoring import custom_responsibility, _required_text
from provenance import validate_sources
from vocabulary import inventory

SNAPSHOT = Path(__file__).resolve().parent.parent / 'references' / 'composition-inventory.json'


def _require(condition):
    if not condition:
        raise ValueError('invalid-composition-inventory')


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def composition_inventory():
    """Validate the JSON projection of all registered composition definitions."""
    data = json.loads(SNAPSHOT.read_text(encoding='utf-8'))
    canonical = inventory()
    _require(isinstance(data, dict) and set(data) == {'source', 'nexus', 'continuity-paths'})
    _require(data['source'] == canonical['source'])
    types = {'document': {d['type'] for d in canonical['documents']}, 'nexus': set()}
    for family in ('nexus', 'continuity-paths'):
        entries = data[family]
        _require(isinstance(entries, list))
        seen_types, seen_paths = set(), set()
        for entry in entries:
            _require(isinstance(entry, dict))
            typ, path, blob = (entry.get(k) for k in ('type', 'path', 'blob'))
            _require(isinstance(typ, str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', typ))
            _require(isinstance(path, str) and path in canonical['families'][family])
            _require(isinstance(blob, str) and re.fullmatch(r'[0-9a-f]{40}', blob))
            _require(typ not in seen_types and path not in seen_paths)
            seen_types.add(typ)
            seen_paths.add(path)
        _require(seen_paths == set(canonical['families'][family]))
        if family == 'nexus':
            types['nexus'] = seen_types

    def recommendations(entries):
        _require(isinstance(entries, list))
        for entry in entries:
            _require(isinstance(entry, dict) and len(entry) == 2 and _text(entry.get('role')))
            family = next(k for k in entry if k != 'role')
            _require(family in types and _text(entry[family]) and entry[family] in types[family])

    def question(node, ids, root=False, path=True):
        _require(isinstance(node, dict) and _text(node.get('id')) and _text(node.get('text')))
        _require(node['id'] not in ids)
        ids.add(node['id'])
        allowed = {'id', 'text', 'default'}
        if path:
            allowed |= {'children', 'recommendations', 'connection'}
        _require(set(node) <= allowed)
        if 'connection' in node:
            _require(not root and isinstance(node['connection'], dict) and
                     set(node['connection']) == {'text'} and _text(node['connection']['text']))
        recommendations(node.get('recommendations', []))
        children = node.get('children', [])
        _require(isinstance(children, list))
        for child in children:
            question(child, ids)

    for entry in data['nexus']:
        _require(set(entry) <= {'path', 'blob', 'type', 'scopes', 'recommendations', 'questions'})
        scopes, questions = entry.get('scopes', []), entry.get('questions', [])
        _require(isinstance(scopes, list) and all(_text(s) for s in scopes))
        _require(isinstance(questions, list))
        ids = set()
        for q in questions:
            question(q, ids, path=False)
        recommendations(entry.get('recommendations', []))
    for entry in data['continuity-paths']:
        _require(set(entry) == {'path', 'blob', 'type', 'purpose', 'recommended-traversal', 'question'})
        _require(_text(entry['purpose']) and _text(entry['recommended-traversal']))
        question(entry['question'], set(), root=True)
    return data


def definition(family, typ):
    if family not in ('nexus', 'continuity-paths'):
        raise ValueError('unknown-composition-family')
    matches = [d for d in composition_inventory()[family] if d['type'] == typ]
    if len(matches) != 1:
        raise ValueError('unknown-composition-type')
    return matches[0]


def _origin(entry):
    return {k: entry[k] for k in ('path', 'blob')}


def start_nexus(registry, artifact_id, continuity, nexus_type=None, *, purpose=None, reason=None):
    """A Nexus composes perspectives about one target; no mandatory root."""
    artifact_id, item, reverse, continuity = read_association(
        registry, artifact_id, 'nexus', continuity)
    responsibility = {'target': reverse[item['target']]}
    if nexus_type is None:
        responsibility.update(custom_responsibility(
            reason, purpose=_required_text(purpose, 'custom-purpose-required')))
    else:
        if purpose is not None or reason is not None:
            raise ValueError('unexpected-typeless-options')
        entry = definition('nexus', nexus_type)
        responsibility.update(type=nexus_type, definition=_origin(entry))
    return {'artifact': {'id': artifact_id, 'kind': 'nexus', 'targetId': item['target']},
            'responsibility': responsibility, 'continuity': continuity,
            'questions': [], 'references': []}


def start_path(registry, artifact_id, continuity, path_type, *, question=None, reason=None):
    """A Path navigates points and relations; participants are not ownership."""
    artifact_id, item, _, continuity = read_association(
        registry, artifact_id, 'path', continuity)
    if path_type is None:
        responsibility = custom_responsibility(reason, question=question)
    else:
        if question is not None or reason is not None:
            raise ValueError('unexpected-typeless-options')
        entry = definition('continuity-paths', path_type)
        responsibility = {'type': path_type, 'definition': _origin(entry),
                          'question': {k: entry['question'][k] for k in ('id', 'text')}}
    return {'artifact': {'id': artifact_id, 'kind': 'path', 'targetIds': item['targets']},
            'responsibility': responsibility,
            'continuity': continuity, 'rootId': str(uuid4()), 'questions': [],
            'points': [], 'connections': [], 'references': []}


def _kind(instance, kind):
    if instance.get('artifact', {}).get('kind') != kind:
        raise ValueError(kind + '-required')


def _question(instance, ident):
    if ident is None and 'rootId' in instance:
        ident = instance['rootId']
    if ident == instance.get('rootId') and 'rootId' in instance:
        question = instance['responsibility']['question']
        return {'id': ident, **({'definitionId': question['id']} if 'id' in question else {})}
    matches = [q for q in instance['questions'] if q['id'] == ident]
    if len(matches) != 1:
        raise ValueError('unknown-or-ambiguous-question')
    return matches[0]


def add_defined_path_question(instance, definition_id, reason, parent=None):
    """Select one normative child in context; never expand unused branches."""
    _kind(instance, 'path')
    if 'type' not in instance['responsibility']:
        raise ValueError('normative-definition-required')
    parent_q = _question(instance, parent)
    parent_definition = parent_q.get('definitionId')
    entry = definition('continuity-paths', instance['responsibility']['type'])
    if _origin(entry) != instance['responsibility']['definition']:
        raise ValueError('definition-revision-mismatch')

    def find(node):
        if node['id'] == parent_definition:
            return node
        for child in node.get('children', []):
            match = find(child)
            if match is not None:
                return match
        return None

    node = find(entry['question'])
    match = [q for q in node.get('children', []) if q['id'] == definition_id] if node else []
    if len(match) != 1:
        raise ValueError('unknown-defined-child')
    result = add_question(instance, match[0]['text'], reason, parent_q['id'])
    result['questions'][-1]['definitionId'] = definition_id
    return result


def add_point(instance, question_id, label, sources, *, target_id=None, snapshots=None):
    """Add an evidence-backed graph point instead of a Document-style answer."""
    _kind(instance, 'path')
    q = _question(instance, question_id)
    if not _text(label):
        raise ValueError('point-label-required')
    if target_id is not None and target_id not in instance['artifact']['targetIds']:
        raise ValueError('unknown-path-participant')
    validate_sources(sources, snapshots)
    item = {'id': str(uuid4()), 'questionId': q['id'], 'label': label.strip(),
            'sources': deepcopy(sources)}
    if target_id is not None:
        item['targetId'] = target_id
    result = deepcopy(instance)
    result['points'].append(item)
    return result


def connect_points(instance, origin, destination, relation, sources, *, snapshots=None):
    """Record a directed semantic connection with evidence, not template inference."""
    _kind(instance, 'path')
    ids = {p['id'] for p in instance['points']}
    if origin not in ids or destination not in ids or origin == destination:
        raise ValueError('invalid-connection-endpoints')
    if not _text(relation):
        raise ValueError('connection-relation-required')
    relation = relation.strip()
    if any((e['from'], e['to'], e['relation']) == (origin, destination, relation)
           for e in instance['connections']):
        raise ValueError('duplicate-connection')
    validate_sources(sources, snapshots)
    result = deepcopy(instance)
    result['connections'].append({'id': str(uuid4()), 'from': origin, 'to': destination,
                                  'relation': relation, 'sources': deepcopy(sources)})
    return result


def resolve_node(instance, reference):
    """Check a typed node reference against a supplied instance during authoring."""
    if (not isinstance(reference, dict) or set(reference) != {'artifactId', 'kind', 'nodeId'}
            or not all(_text(reference[k]) for k in reference)):
        raise ValueError('invalid-node-reference')
    artifact = instance.get('artifact', {})
    if reference['artifactId'] != artifact.get('id'):
        raise ValueError('reference-artifact-mismatch')
    kind, ident = reference['kind'], reference['nodeId']
    if kind == 'artifact':
        nodes = [artifact]
    elif kind == 'question':
        nodes = list(instance['questions'])
        if 'rootId' in instance:
            question = instance['responsibility']['question']
            nodes.append({'id': instance['rootId'], **(
                {'definition': question} if 'id' in question else {'text': question['text']})})
    elif kind in ('answer', 'fragment'):
        answers = [q['answer'] for q in instance['questions'] if 'answer' in q]
        if 'rootAnswer' in instance:
            answers.append(instance['rootAnswer'])
        nodes = answers if kind == 'answer' else [f for a in answers for f in a['fragments']]
    elif kind in ('point', 'connection'):
        nodes = instance.get('points' if kind == 'point' else 'connections', [])
    else:
        raise ValueError('unknown-reference-kind')
    matches = [n for n in nodes if n.get('id') == ident]
    if len(matches) != 1:
        raise ValueError('unknown-or-ambiguous-reference-node')
    return deepcopy(matches[0])


def node_reference(instance, kind='artifact', node_id=None):
    """Construct a typed reference; never use a label or list position as identity."""
    artifact_id = instance.get('artifact', {}).get('id')
    if kind == 'artifact' and node_id is None:
        node_id = artifact_id
    ref = {'artifactId': artifact_id, 'kind': kind, 'nodeId': node_id}
    resolve_node(instance, ref)
    return ref


def add_reference(instance, source, destination, target, relation, reason, sources, *, snapshots=None):
    """Link independent instances in the same registry scope, without copying content."""
    resolve_node(instance, source)
    resolve_node(destination, target)
    if source['artifactId'] == target['artifactId']:
        raise ValueError('cross-artifact-reference-required')
    if not _text(relation) or not _text(reason):
        raise ValueError('reference-relation-and-reason-required')
    relation = relation.strip()
    if any((r['from'], r['to'], r['relation']) == (source, target, relation)
           for r in instance.get('references', [])):
        raise ValueError('duplicate-reference')
    validate_sources(sources, snapshots)
    result = deepcopy(instance)
    result.setdefault('references', []).append({
        'id': str(uuid4()), 'from': deepcopy(source), 'to': deepcopy(target),
        'relation': relation, 'reason': reason.strip(), 'sources': deepcopy(sources)})
    return result


def validate_reference(reference, instances):
    """Resolve both endpoints against the explicitly supplied authoring scope."""
    for endpoint in ('from', 'to'):
        address = reference[endpoint]
        matches = [i for i in instances if i.get('artifact', {}).get('id') == address['artifactId']]
        if len(matches) != 1:
            raise ValueError('unknown-or-ambiguous-reference-artifact')
        resolve_node(matches[0], address)
