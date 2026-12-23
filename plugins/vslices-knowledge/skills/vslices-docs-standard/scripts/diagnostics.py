"""DS-10: prepare evidence for semantic review; never infer semantic verdicts."""
import argparse
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path

import persistence
from composition import resolve_node
from provenance import MODEL_KINDS, _digest, _resolve, cite_json, resolve_json
from validation import Validator, read_json, validate_scope

VERSION = '1.0.0'
DIMENSIONS = ('fidelity', 'qualification', 'authority', 'temporal', 'responsibility',
              'self-contained', 'relationship', 'limitation')
VERDICTS = ('faithful', 'needs-revision', 'unverified')


class DiagnosticError(ValueError):
    def __init__(self, code, report=None):
        super().__init__(code)
        self.report = report


def require(condition, code):
    if not condition:
        raise DiagnosticError(code)


def pointer_part(value):
    return str(value).replace('~', '~0').replace('/', '~1')


def tokens(pointer):
    return [v.replace('~1', '/').replace('~0', '~') for v in pointer[1:].split('/')]


def at(snapshot, parts):
    node = snapshot
    for part in parts:
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def model_context(source, snapshot):
    """Expose only observed context; do not turn state names into semantic findings."""
    if source['kind'] not in MODEL_KINDS:
        return [], []
    parts = tokens(source['pointer'])
    contexts, signals = [], []
    collection = 'answers' if source['kind'] == 'semantic-pressure' else 'interpretations'
    current_key = 'currentAnswerId' if collection == 'answers' else 'currentInterpretationId'
    accepted = ('Partial', 'Answered') if collection == 'answers' else ('Partial', 'Defined')
    for ix, part in enumerate(parts[:-1]):
        if part != collection or not parts[ix + 1].isdigit():
            continue
        owner = at(snapshot, parts[:ix])
        if not isinstance(owner, dict) or current_key not in owner:
            continue
        record = at(snapshot, parts[:ix+2])
        if not isinstance(record, dict) or 'state' not in record or 'id' not in record:
            continue
        record_pointer = '/' + '/'.join(pointer_part(p) for p in parts[:ix+2])
        owner_pointer = '/' + '/'.join(pointer_part(p) for p in parts[:ix]) if ix else ''
        context = {'recordPointer': record_pointer, 'ownerPointer': owner_pointer,
                   'recordId': record['id'], 'currentId': owner[current_key]}
        for key in ('state', 'effect', 'author', 'provenance', 'absorbedInto'):
            if key in record:
                context[key] = deepcopy(record[key])
        context['isCurrent'] = record['id'] == owner[current_key]
        if not context['isCurrent'] and owner[current_key] is not None:
            members = owner.get(collection, [])
            matches = [(n, item) for n,item in enumerate(members) if isinstance(item,dict)
                       and item.get('id') == owner[current_key]] if isinstance(members,list) else []
            if len(matches) == 1:
                n, selected = matches[0]
                context['selectedRecord'] = {'pointer': owner_pointer + '/' + collection + '/' + str(n),
                                             'id': selected['id'],
                                             **{k:deepcopy(selected[k]) for k in ('state','effect','text','value')
                                                if k in selected}}
        contexts.append(context)
        if record['state'] not in accepted or not context['isCurrent']:
            signals.append('review-source-state')
        if record['state'] == 'Partial':
            signals.append('review-partial-qualification')
        if record.get('effect') in ('invalidatesQuestion', 'invalidatesElement'):
            signals.append('review-invalidation-effect')
    if 'history' in parts:
        signals.append('review-historical-passage')
    if 'pendingConsequences' in parts:
        signals.append('review-consequence-not-realization')
    return contexts, sorted(set(signals))


def index_ids(snapshot):
    result = defaultdict(list)
    stack = [('', snapshot)]
    while stack:
        pointer, node = stack.pop()
        if isinstance(node, dict):
            if isinstance(node.get('id'), str):
                result[node['id']].append((pointer, node))
            for k, v in node.items():
                stack.append((pointer + '/' + pointer_part(k), v))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                stack.append((pointer + '/' + str(i), v))
    return result


class Evidence:
    def __init__(self, snapshots):
        self.snapshots = defaultdict(dict)
        self.indexes = {}
        self.records = {}
        for locator, snapshot in snapshots:
            digest = _digest(snapshot)
            self.snapshots[locator][digest] = snapshot

    def compare_later(self, source, snapshot):
        if source['kind'] not in MODEL_KINDS:
            return []
        comparisons = []
        for digest, candidate in sorted(self.snapshots[source['locator']].items()):
            if digest == source['snapshotSha256'] or not isinstance(candidate, dict):
                continue
            if (candidate.get('contextId') != source['contextId']
                    or candidate.get('schemaVersion') != source['schemaVersion']
                    or candidate.get('kind') != snapshot.get('kind')
                    or type(candidate.get('revision')) is not int
                    or candidate['revision'] < source['revision']):
                continue
            info = {'snapshotSha256': digest, 'revision': candidate['revision']}
            if candidate['revision'] == source['revision']:
                comparisons.append({**info, 'status': 'divergent-same-revision'})
                continue
            if not source['anchors']:
                comparisons.append({**info, 'status': 'later-revision-without-stable-anchor'})
                continue
            anchor = source['anchors'][-1]
            if digest not in self.indexes:
                self.indexes[digest] = index_ids(candidate)
            matches = self.indexes[digest].get(anchor['id'], [])
            if len(matches) != 1:
                comparisons.append({**info, 'status': 'anchor-not-unique' if matches else 'anchor-not-found',
                                    'anchorId': anchor['id']})
                continue
            path, new_record = matches[0]
            old_record, _ = _resolve(snapshot, anchor['pointer'])
            # Never align by array position across revisions; a suffix with an index is only a candidate.
            suffix = source['pointer'][len(anchor['pointer']):]
            if not path.startswith('/'):
                comparisons.append({**info, 'status': 'anchor-not-alignable', 'anchorId': anchor['id']})
                continue
            new_pointer = path + suffix
            try:
                _, _ = _resolve(candidate, new_pointer)
                newer = cite_json(source['kind'], source['locator'], candidate, new_pointer)
                value = resolve_json(newer, candidate)
                contexts, signals = model_context(newer, candidate)
            except (ValueError, TypeError, KeyError, IndexError):
                comparisons.append({**info, 'status': 'passage-not-alignable', 'anchorId': anchor['id']})
                continue
            old_context, _ = model_context(source, snapshot)
            changed = _digest(old_record) != _digest(new_record) or old_context != contexts
            # Only emit a candidate if observed record/context or position changed.
            if changed or path != anchor['pointer']:
                comparisons.append({**info, 'status': 'context-changed' if changed else 'anchor-relocated',
                                    'anchorId': anchor['id'], 'alignment': 'positional-suffix-candidate' if any(t.isdigit() for t in tokens(suffix)) else 'stable-anchor-candidate',
                                    'citation': newer, 'value': value,
                                    'modelContext': contexts, 'signals': signals})
        return comparisons

    def get(self, source):
        ident = _digest(source)
        if ident in self.records:
            return ident
        record = {'id': ident, 'citation': deepcopy(source), 'resolution': 'unverified', 'signals': []}
        if source['kind'] not in {'json', *MODEL_KINDS}:
            record['signals'] = ['manual-source-review']
        else:
            snapshots = self.snapshots.get(source['locator'], {})
            if source['snapshotSha256'] not in snapshots:
                record['signals'] = ['exact-source-unavailable']
                record['availableDigests'] = sorted(snapshots)
            else:
                snapshot = snapshots[source['snapshotSha256']]
                record['value'] = resolve_json(source, snapshot)
                record['resolution'] = 'exact'
                parts = tokens(source['pointer'])
                parent_parts = parts[:-1]
                parent = at(snapshot, parent_parts)
                parent_pointer = '/' + '/'.join(pointer_part(p) for p in parent_parts) if parent_parts else ''
                # Review context, not an additional citation or assertion. Bounded to avoid copying a whole model.
                if isinstance(parent, (dict, list)):
                    window = {'pointer': parent_pointer, 'sha256': _digest(parent)}
                    if len(json.dumps(parent, ensure_ascii=False)) <= 3000:
                        window['value'] = deepcopy(parent)
                    else:
                        window['omitted'] = True
                        window['keys' if isinstance(parent, dict) else 'length'] = sorted(parent) if isinstance(parent, dict) else len(parent)
                    record['parentContext'] = window
                contexts, signals = model_context(source, snapshot)
                record['modelContext'] = contexts
                record['signals'] = signals
                later = self.compare_later(source, snapshot)
                if later:
                    record['laterCandidates'] = later
                    record['signals'] = sorted(set(signals + ['review-source-revision']))
        self.records[ident] = record
        return ident


def review_units(instances, evidence, focus=()):
    """One review unit per actual statement/limitation/edge, and per responsibility."""
    by_artifact = {i['artifact']['id']: i for i in instances.values()}
    units = []
    for file, instance in sorted(instances.items()):
        artifact, resp = instance['artifact'], instance['responsibility']
        aid = artifact['id']
        if focus and aid not in focus:
            continue
        root = instance.get('rootId')
        questions = {q['id']: q for q in instance['questions']}

        def lineage(qid):
            chain = []
            while qid in questions:
                q = questions[qid]
                chain.append({'id': qid, 'text': q['text']})
                qid = q['parent']
            if root is not None:
                chain.append({'id': root, 'text': resp['question']['text']})
            return list(reversed(chain))

        def add(kind, node_id, pointer, content, sources, context=None):
            ids = list(dict.fromkeys(evidence.get(s) for s in sources))
            signals = sorted({s for ident in ids for s in evidence.records[ident]['signals']})
            units.append({'id': _digest([aid, kind, node_id]), 'file': file,
                          'artifactId': aid, 'kind': kind, 'nodeId': node_id, 'pointer': pointer,
                          'content': deepcopy(content), 'context': context or {},
                          'evidenceIds': ids, 'signals': signals})

        add('responsibility', aid, '/responsibility', resp, [],
            {'artifact': artifact, 'continuity': instance['continuity'], **({'tags': instance['tags']} if 'tags' in instance else {})})

        def question_content(owner, pointer, qid, answer_key, limit_key):
            context = {'questionPath': lineage(qid)}
            if answer_key in owner:
                answer = owner[answer_key]
                for index, fragment in enumerate(answer['fragments']):
                    add('fragment', fragment['id'], f'{pointer}/{answer_key}/fragments/{index}',
                        {k: fragment[k] for k in ('text', 'structured', 'sources') if k in fragment} if 'structured' in fragment else {'text': fragment['text']}, fragment['sources'],
                        {**context, 'answerId': answer['id']})
            if limit_key in owner:
                lim = owner[limit_key]
                p = f'{pointer}/{limit_key}'
                all_sources = lim['sources'] + [s for pos in lim.get('positions', []) for s in pos['sources']]
                add('limitation', qid, p, {k: v for k,v in lim.items() if k != 'sources' and k != 'positions'},
                    all_sources, {**context, 'positions': [pos['text'] for pos in lim.get('positions', [])]})
                for index, pos in enumerate(lim.get('positions', [])):
                    # Positions have no stable ID in DS-06; scope-bound pointer and digest, not invented persistent identity.
                    add('position', qid + ':' + str(index), f'{p}/positions/{index}',
                        {'text': pos['text']}, pos['sources'], context)

        if root is not None:
            question_content(instance, '', root, 'rootAnswer', 'rootLimitation')
        for index, q in enumerate(instance['questions']):
            question_content(q, f'/questions/{index}', q['id'], 'answer', 'limitation')
        points = {p['id']: p for p in instance.get('points', [])}
        for index, p in enumerate(instance.get('points', [])):
            add('point', p['id'], f'/points/{index}', {k:v for k,v in p.items() if k!='sources'},
                p['sources'], {'questionPath': lineage(p['questionId'])})
        for index, edge in enumerate(instance.get('connections', [])):
            add('connection', edge['id'], f'/connections/{index}', {k:v for k,v in edge.items() if k!='sources'},
                edge['sources'], {'fromLabel': points[edge['from']]['label'], 'toLabel': points[edge['to']]['label']})
        for index, ref in enumerate(instance['references']):
            endpoints = {}
            for side in ('from', 'to'):
                target = by_artifact.get(ref[side]['artifactId'])
                endpoints[side] = resolve_node(target, ref[side]) if target is not None else None
            add('reference', ref['id'], f'/references/{index}', {k:v for k,v in ref.items() if k!='sources'},
                ref['sources'], {'endpoints': endpoints})
    return units


def prepare_review(registry, instances, *, snapshots=(), complete=False, extra_citations=(), focus=()):
    """Return an evidence packet, not a semantic validation result."""
    snapshots = list(snapshots)
    structural = validate_scope(registry, instances, snapshots=snapshots, complete=complete)
    if structural['errors']:
        raise DiagnosticError('invalid-structural-scope', structural)
    evidence = Evidence(snapshots)
    focus = sorted(set(focus))
    require(set(focus) <= {i['artifact']['id'] for i in instances.values()}, 'unknown-review-focus')
    units = review_units(instances, evidence, focus)
    extra_ids = []
    if extra_citations:
        persistence.sources(extra_citations)
        verifier = Validator(snapshots, complete)
        verifier.check_sources('@extra-evidence', '', extra_citations)
        if any(d['severity'] == 'error' for d in verifier.diagnostics):
            raise DiagnosticError('invalid-extra-evidence', verifier.report(0))
        extra_ids = sorted(set(evidence.get(s) for s in extra_citations))
    result = {'schemaVersion': VERSION, 'status': 'review-required',
              'structuralValidation': structural,
              'scope': [{'file': f, 'artifactId': i['artifact']['id'], 'revision': i['revision'],
                         'sha256': _digest(i)} for f,i in sorted(instances.items())],
              'registrySha256': _digest(registry), 'focus': focus, 'units': units, 'extraEvidenceIds': extra_ids,
              'sourceSnapshots': [{'locator': locator, 'sha256': digest} for locator, values in sorted(evidence.snapshots.items())
                                  for digest in sorted(values)],
              'evidence': [evidence.records[k] for k in sorted(evidence.records)]}
    result['reviewDigest'] = _digest(result)
    return result


def record_review(packet, review):
    """Bind explicit reviewer-authored findings to the exact packet. No inference."""
    require(isinstance(packet, dict) and packet.get('schemaVersion') == VERSION, 'invalid-review-packet')
    require(packet.get('reviewDigest') == _digest({k:v for k,v in packet.items() if k!='reviewDigest'}),
            'review-packet-digest-mismatch')
    require(isinstance(review, dict) and set(review) == {'reviewDigest','reviewer','findings'}, 'invalid-review-shape')
    require(review['reviewDigest'] == packet['reviewDigest'], 'stale-review')
    persistence.text(review['reviewer'])
    require(isinstance(review['findings'], list), 'invalid-findings')
    units = {u['id']:u for u in packet['units']}
    evidence = {e['id']:e for e in packet['evidence']}
    seen = set()
    for finding in review['findings']:
        required = {'unitId','dimension','verdict','reason','evidenceIds','relatedUnitIds'}
        require(isinstance(finding, dict) and required <= finding.keys()
                and finding.keys() <= required | {'manualEvidence'}, 'invalid-finding')
        require(finding['unitId'] in units and finding['dimension'] in DIMENSIONS
                and finding['verdict'] in VERDICTS, 'unknown-finding-subject-or-verdict')
        key = (finding['unitId'], finding['dimension'])
        require(key not in seen, 'duplicate-finding')
        seen.add(key)
        persistence.text(finding['reason'])
        for name, allowed in (('evidenceIds', evidence), ('relatedUnitIds', units)):
            vals = finding[name]
            require(isinstance(vals,list) and all(isinstance(v,str) and v in allowed for v in vals)
                    and len(set(vals))==len(vals), 'unknown-or-duplicate-review-evidence')
        manual = finding.get('manualEvidence', [])
        require(isinstance(manual, list), 'invalid-manual-evidence')
        manual_ids = set()
        for entry in manual:
            require(isinstance(entry, dict) and set(entry) == {'evidenceId','passage'}
                    and isinstance(entry['evidenceId'], str) and entry['evidenceId'] in finding['evidenceIds']
                    and 'manual-source-review' in evidence[entry['evidenceId']]['signals']
                    and entry['evidenceId'] not in manual_ids, 'invalid-manual-evidence')
            persistence.text(entry['passage'])
            manual_ids.add(entry['evidenceId'])
        if finding['verdict'] != 'unverified':
            require(bool(finding['evidenceIds'] or finding['relatedUnitIds']), 'review-evidence-required')
            if finding['dimension'] in ('fidelity','qualification','authority','temporal','limitation'):
                require(bool(manual_ids) or any(evidence[e]['resolution']=='exact' for e in finding['evidenceIds']),
                        'exact-or-manual-evidence-required-for-source-verdict')
    reviewed = {f['unitId'] for f in review['findings']}
    return {'schemaVersion': VERSION, 'status': 'review-recorded', 'reviewDigest': packet['reviewDigest'],
            'reviewer': review['reviewer'], 'findings': deepcopy(review['findings']),
            'reviewedUnits': len(reviewed), 'unreviewedUnits': len(units)-len(reviewed),
            'verdictCounts': {v:sum(f['verdict']==v for f in review['findings']) for v in VERDICTS}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation',required=True)
    prepare = sub.add_parser('prepare')
    prepare.add_argument('--registry',required=True,type=Path)
    prepare.add_argument('--source',nargs=2,action='append',default=[],metavar=('LOCATOR','FILE'))
    prepare.add_argument('--complete',action='store_true')
    prepare.add_argument('--focus',action='append',default=[],help='Review only this artifact ID; repeat as needed')
    prepare.add_argument('--extra-evidence',type=Path,help='JSON list of additional explicit source citations for review')
    prepare.add_argument('instances',nargs='+',type=Path)
    record = sub.add_parser('record')
    record.add_argument('packet',type=Path)
    record.add_argument('review',type=Path)
    args = parser.parse_args()
    try:
        if args.operation == 'prepare':
            result = prepare_review(read_json(args.registry),
                                    {str(p.resolve()):persistence.load(p) for p in args.instances},
                                    snapshots=[(locator,read_json(p)) for locator,p in args.source],
                                    complete=args.complete, focus=args.focus,
                                    extra_citations=read_json(args.extra_evidence) if args.extra_evidence else ())
        else:
            result = record_review(read_json(args.packet),read_json(args.review))
        code=0
    except (ValueError,OSError,TypeError,KeyError,IndexError) as exc:
        result={'status':'rejected','error':str(exc)}
        if isinstance(exc,DiagnosticError) and exc.report is not None:
            result['validation']=exc.report
        code=1
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
