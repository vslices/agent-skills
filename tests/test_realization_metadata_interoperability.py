"""DI-M01/M02: real SRM -> DS -> KR, then per-file metadata and feedback.

The fixture constructs explicit, synthetic correspondences, not an automated
semantic verdict. No production code or source documentation is mutated.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

def scripts(name):
    return ROOT / 'plugins' / name / 'skills' / name / 'scripts'

sys.path.insert(0, str(scripts('vslices-docs-standard')))
from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, answer_fragments
from realization_grids import document_grid
from persistence import save
from editing import edit_file
from provenance import cite_json, _digest

SRM = scripts('vslices-system-realizations-modeling')
KR = scripts('vslices-knowledge-reader')
META = {'actor': 'fixture', 'reason': 'explicit synthetic specification',
        'approval': {'by': 'fixture', 'reference': 'test only'}}

def run(script, *args):
    p = subprocess.run([sys.executable, str(script), *map(str, args)],
                       capture_output=True, text=True)
    if p.returncode:
        raise AssertionError(p.stdout + p.stderr)
    return json.loads(p.stdout)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

def pointer(value, path):
    # Fixture pointers are fixed, not a general-purpose resolver.
    for token in path.split('/')[1:]:
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value

def documentary_source(result, selector=None):
    ref = {k: result[k] for k in ('artifactId', 'revision', 'digest')}
    ref.update(kind='document', fragmentId=result['fragment']['id'],
               fragmentSha256=_digest(result['fragment']))
    if 'grid' in result:
        g = result['grid']
        ref['grid'] = {'contextId': g['contextId'], 'elementId': g['elementId'],
                       'interpretationId': g['currentInterpretationId']}
    if selector:
        ref['pointer'] = selector
    return ref

class MetadataContinuity(unittest.TestCase):
    def test_real_references_and_feedback(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            docs = base / 'docs'
            docs.mkdir()
            source = base / 'model.json'
            initial = run(SRM / 'context.py', 'init', source, '--orientation', 'Metadata evidence fixture')
            # These are the actual synthetic obligations of the checked-in C# fixtures.
            specs = [
                ('units', 'space', {'name': 'RequestedUnits', 'meaning': 'Requested quantity; equality by integer value',
                                     'parts': ['integer value'], 'limits': ['Integer from 1 through 100 inclusive']}),
                ('assess', 'feature', {'name': 'AssessRequest', 'intention': 'Assess, not reserve',
                                        'inputs': ['RequestedUnits'], 'outputs': ['Accepted boolean'],
                                        'behavior': 'Read availability once and compare; no mutation',
                                        'conditions': ['Accept exactly when requested units do not exceed observed availability']}),
                ('entry-ids', 'capability', {'name': 'EntryIdSource', 'need': 'Generate an entry identifier',
                                             'operations': ['Generate a Guid on execution'], 'guarantees': []}),
                ('store-entry', 'capability', {'name': 'Store entry', 'need': 'Store entries by identity',
                                               'operations': ['Read zero or one Entry by Guid', 'Write replaces the entry for that identity'],
                                               'guarantees': ['Preserve successful writes after normal process exit/restart in the same directory']}),
            ]
            ops = []
            for ident, kind, value in specs:
                ops.extend([
                    {'op': 'add', 'parent': initial['id'], 'metadata': META,
                     'value': {'type': 'element', 'id': ident, 'kind': kind}},
                    {'op': 'add', 'parent': ident, 'metadata': META, 'value': {
                        'type': 'interpretation', 'id': ident+'-i', 'author': 'fixture', 'value': value}},
                    {'op': 'transition', 'id': ident+'-i', 'to': 'Defined', 'metadata': META},
                ])
            operation_file = base / 'operations.json'
            write_json(operation_file, {'operations': ops})
            run(SRM / 'context.py', 'apply', source, '--input', operation_file, '--expected-revision', 0)
            model = json.loads(source.read_text())
            registry = docs / 'registry.json'
            target(registry, 'create', 'metadata')
            for ident, kind, _ in specs:
                export = run(SRM / 'grids.py', source, ident, '--locator', 'model.json')
                register(registry, 'register', ident, 'document', 'metadata', 'behavior')
                save(docs / (ident+'.json'), document_grid(start_document(registry, ident, 'Realization requirements'),
                                                            None, export, snapshots=[('model.json', model)]))
            source.unlink()

            def read(*args, mode='native', snapshot=None):
                flags = ['--registry', registry, '--root', docs, '--mode', mode, '--complete']
                if snapshot:
                    flags += ['--expect-snapshot', snapshot]
                result = run(KR / 'reader.py', *flags, *args)
                self.assertEqual(result['diagnostics'], [])
                return result

            snapshot = read('list-tags')['snapshot']
            recovered = {}
            for ident, kind, _ in specs:
                found = read('find-grids', '--tag', kind, '--element-id', ident,
                             snapshot=snapshot)['result']['matches']
                self.assertEqual(len(found), 1)
                result = read('get-grid', found[0]['artifactId'], found[0]['fragmentId'],
                              snapshot=snapshot)['result']
                self.assertEqual(result['grid']['currentInterpretationId'], ident+'-i')
                recovered[ident] = result

            # Resolve exact host-file and symbol roles against the actual C# files.
            # Symbol existence is not a compiler proof at this stage (DI-M03).
            value_path = '/structured/entries/0/value/interpretations/0/value/'
            samples = [
                ('realization-development/RequestedUnits.cs',
                 'DocumentaryDevelopment.Spaces.Definitions.RequestedUnits', 'units',
                 'limits/0', 'Integer from 1 through 100 inclusive',
                 'Reject out-of-range input in the Space transform.'),
                ('realization-development/AssessRequest.cs',
                 'DocumentaryDevelopment.Work.Features.AssessRequest', 'assess',
                 'behavior', 'Read availability once and compare; no mutation',
                 'Perform one deferred read in Work, no reservation.'),
                ('capability-development/Work.cs', 'CapabilityDevelopment.Work.EntryIdSource', 'entry-ids',
                 'operations/0', 'Generate a Guid on execution',
                 'Specify an IO<Guid> operation consumable by Work.'),
                ('capability-development/Grounding.cs', 'CapabilityDevelopment.Grounding.FileEntries', 'store-entry',
                 'guarantees/0', 'Preserve successful writes after normal process exit/restart in the same directory',
                 'Use the fixture file provider; no crash, transaction or concurrent-writer claim.'),
            ]
            code_root = base / 'code'
            code_root.mkdir()
            pairs = []
            for relative, symbol, ident, suffix, meaning, decision in samples:
                code = code_root / Path(relative).name
                shutil.copyfile(ROOT / 'tests' / relative, code)
                ref = documentary_source(recovered[ident], value_path+suffix)
                record = {'schemaVersion': '1.0.0', 'codeSha256': sha(code), 'correspondences': [
                    {'target': {'symbol': symbol}, 'sources': [ref], 'interpretation': meaning, 'decision': decision}]}
                companion = code.with_name(code.name+'.meta.json')
                write_json(companion, record)
                pairs.append((code, companion))
                self.assertEqual(json.loads(companion.read_text())['codeSha256'], sha(code))
                for mode in ('native', 'auto', 'cached'):
                    result = read('get-grid', ref['artifactId'], ref['fragmentId'],
                                  mode=mode, snapshot=snapshot)['result']
                    self.assertEqual(documentary_source(result, ref['pointer']), ref)
                    self.assertEqual(pointer(result['fragment'], ref['pointer']), meaning)
                    self.assertEqual(result['grid']['state'], 'Defined')
                    fragment = read('get-fragment', ref['artifactId'], ref['fragmentId'],
                                    mode=mode, snapshot=snapshot)['result']
                    self.assertEqual(fragment['status'], 'found')
                    self.assertEqual(fragment['matches'][0]['fragment'], result['fragment'])
                    self.assertEqual(fragment['digest'], ref['digest'])
            # The capability provider also realizes a distinct operation whose
            # supporting direct specification has not been located in this scope.
            code, companion = pairs[-1]
            before = json.loads(companion.read_text())
            spec = ROOT / 'tests/capability-development/README.md'
            passage = 'Missing is None, invalid stored content and other IO errors fail.'
            self.assertIn(passage, spec.read_text())
            direct = {'kind': 'direct', 'locator': 'tests/capability-development/README.md',
                      'text': passage, 'digest': sha(spec)}
            finding = {'id': 'invalid-entry', 'kind': 'knowledge-not-located',
                       'target': {'path': code.name, 'symbol': 'CapabilityDevelopment.Grounding.FileEntries'},
                       'claim': passage, 'sources': [direct],
                       'interpretation': 'Corrupt data is a failure, not absence.',
                       'disposition': 'document'}
            lookup = read('search', 'corruption', '--kind', 'fragment', snapshot=snapshot)
            self.assertEqual(lookup['result']['total'], 0)
            finding['search'] = {'status': 'not-located', 'scope': 'docs', 'query': 'corruption',
                                 'method': lookup['result']['method'], 'snapshot': lookup['snapshot'],
                                 'completeDeclared': lookup['completeDeclared'],
                                 'diagnostics': lookup['diagnostics'], 'total': lookup['result']['total']}
            report = {'schemaVersion': '1.0.0', 'findings': [finding]}
            write_json(base/'development-feedback.json', report)
            # Development explicitly reports evidence; a separate DS authoring
            # action records knowledge, using the report as exact source.
            self.assertEqual(read('search', 'corruption', '--kind', 'fragment',
                                  snapshot=snapshot)['result']['total'], 0)
            citation = cite_json('json', 'development-feedback.json', report, '/findings/0')
            register(registry, 'register', 'entry-errors', 'document', 'metadata', 'behavior')
            plan = answer_fragments(start_document(registry, 'entry-errors', 'Entry errors'), None,
                                    [{'text': passage, 'sources': [citation]}],
                                    snapshots=[('development-feedback.json', report)])
            doc = save(docs/'entry-errors.json', plan)
            fid = doc['rootAnswer']['fragments'][0]['id']
            observed = read('get-fragment', 'entry-errors', fid)
            self.assertNotEqual(observed['snapshot'], snapshot)
            response = observed['result']
            self.assertEqual(response['status'], 'found')
            fragment = response['matches'][0]['fragment']
            self.assertEqual(fragment['text'], passage)
            self.assertEqual(fragment['sources'], [citation])
            additional = documentary_source({**response, 'fragment': fragment}, '/text')
            updated = deepcopy(before)
            updated['correspondences'].append({'target': {'symbol': finding['target']['symbol'],
                                                          'member': 'ReadOrDefault(Guid)'},
                                               'sources': [direct, additional],
                                               'interpretation': finding['interpretation']})
            write_json(companion, updated)
            self.assertEqual(updated['correspondences'][0], before['correspondences'][0])
            self.assertEqual(updated['correspondences'][1]['sources'][0], direct)
            self.assertEqual(sha(code), updated['codeSha256'])
            # Re-read the new citation under the new snapshot; prior source
            # provenance remains unchanged and its document is still available.
            old = updated['correspondences'][0]['sources'][0]
            self.assertEqual(documentary_source(read('get-grid',old['artifactId'],old['fragmentId'],
                                                    snapshot=observed['snapshot'])['result'],
                                                old['pointer']), old)
            p = read('get-fragment',additional['artifactId'],additional['fragmentId'],
                     snapshot=observed['snapshot'])['result']
            self.assertEqual(p['digest'], additional['digest'])
            self.assertEqual(p['matches'][0]['fragment']['text'], passage)

            # DI-M03 real validator: all four original records resolve.
            tool = ROOT/'plugins/vslices-development-guide/skills/vslices-development-guide/scripts/realization_metadata.py'
            def validate(*paths, mode='native', complete=True, with_feedback=False):
                files = [part for path in paths for part in ('--file', str(path))]
                flags = ['--code-root', str(code_root), '--reader', str(KR/'reader.py'),
                         '--registry', str(registry), '--root', str(docs), '--mode', mode,
                         '--direct-root', str(ROOT)]
                if complete:
                    flags.append('--complete')
                if with_feedback:
                    flags += ['--feedback',str(base/'development-feedback.json')]
                before_bytes = {p.name:p.read_bytes() for p in code_root.iterdir() if p.is_file()}
                proc = subprocess.run([sys.executable, str(tool), *flags, *files],
                                      capture_output=True, text=True)
                data = json.loads(proc.stdout)
                self.assertEqual(proc.returncode, {'unchanged-observed':0,'invalid':1,'review-required':2}[data['status']],
                                 proc.stdout+proc.stderr)
                self.assertEqual(data['semanticVerification'], 'not-performed')
                self.assertEqual(before_bytes, {p.name:p.read_bytes() for p in code_root.iterdir() if p.is_file()})
                return data
            def codes(data):
                found = set()
                for f in data['files']:
                    found.update(d['code'] for d in f['diagnostics'])
                    for c in f['correspondences']:
                        found.update(d['code'] for d in c['diagnostics'])
                        for ref in c['sources']:
                            found.update(d['code'] for d in ref['diagnostics'])
                return found

            # Member selector explicitly not verified; the other three
            # top-level C# symbols and exact references are observed unchanged.
            for mode in ('native','auto','cached'):
                clean = validate(*(p.name for p,_ in pairs[:3]), mode=mode)
                self.assertEqual(clean['status'], 'unchanged-observed', clean)
                self.assertEqual(codes(clean), {'symbol-textual-match'})
                final = validate(code.name, mode=mode, with_feedback=True)
                self.assertEqual(final['feedback'][0]['findings'][0]['id'],'invalid-entry')
                self.assertEqual(final['feedback'][0]['diagnostics'],[])
                self.assertEqual(final['feedback'][0]['findings'][0]['sources'][0]['diagnostics'],[])
                self.assertEqual(codes(final), {'symbol-textual-match','member-not-verifiable'}, final)
            self.assertIn('document-scope-limited', codes(validate(pairs[0][0].name, complete=False)))

            # A move of both files changes no documentary identity. Moving
            # only the code or querying the old companion reports invalid association.
            first, first_meta = pairs[0]
            moved = code_root/'Renamed.cs'
            moved_meta = code_root/'Renamed.cs.meta.json'
            first.rename(moved)
            first_meta.rename(moved_meta)
            self.assertEqual(validate(moved.name)['status'], 'unchanged-observed')
            self.assertIn('code-not-located', codes(validate(first.name+'.meta.json')))
            moved_meta.rename(first_meta)
            self.assertIn('companion-not-located', codes(validate(moved.name)))
            moved.rename(first)
            # A code change alone is detected without "refreshing" the hash.
            first_bytes = first.read_bytes()
            first.write_bytes(first_bytes+b'\n// code changed\n')
            self.assertIn('code-changed', codes(validate(first.name)))
            first.write_bytes(first_bytes)
            initial_meta = first_meta.read_bytes()
            wrong = json.loads(initial_meta)
            wrong['correspondences'][0]['target']['symbol'] = 'DocumentaryDevelopment.Spaces.Definitions.Missing'
            wrong['correspondences'][0]['sources'][0]['fragmentId'] = 'negative-test-missing-fragment'
            write_json(first_meta, wrong)
            self.assertTrue({'document-reference-not-found','symbol-not-located'} <= codes(validate(first.name)))
            wrong['codeSha256'] = 'bad'
            write_json(first_meta, wrong)
            self.assertEqual(validate(first.name)['status'], 'invalid')
            first_meta.write_bytes(initial_meta)
            self.assertEqual(validate('../outside.cs')['status'], 'invalid')
            wrong = json.loads(initial_meta)
            wrong['correspondences'][0]['sources'][0]['pointer'] = '/not-a-field'
            write_json(first_meta, wrong)
            self.assertIn('pointer-unresolved', codes(validate(first.name)))
            wrong['correspondences'][0]['sources'][0]['pointer'] = '/bad~4'
            write_json(first_meta, wrong)
            self.assertEqual(validate(first.name)['status'], 'invalid')
            wrong = json.loads(initial_meta)
            wrong['correspondences'][0]['sources'][0]['grid']['interpretationId'] = 'negative-test'
            write_json(first_meta, wrong)
            self.assertIn('interpretation-not-located', codes(validate(first.name)))
            first_meta.write_bytes(initial_meta)
            code_metadata = companion.read_bytes()
            unavailable = json.loads(code_metadata)
            unavailable['correspondences'][1]['sources'][0]['locator'] = 'tests/nonexistent-source.md'
            write_json(companion, unavailable)
            self.assertIn('direct-source-not-located', codes(validate(code.name)))
            unavailable['correspondences'][1]['sources'][0]['locator'] = 'tests/capability-development/README.md'
            unavailable['correspondences'][1]['sources'][0]['digest'] = '0'*64
            write_json(companion, unavailable)
            self.assertIn('direct-source-changed', codes(validate(code.name)))
            companion.write_bytes(code_metadata)
            # A duplicated canonical instance is not silently selected.
            dup = docs/'duplicate-units.json'
            shutil.copyfile(docs/'units.json', dup)
            self.assertIn('document-reference-ambiguous', codes(validate(first.name)))
            dup.unlink()

            # Revise documents with the actual DS editor, not a fabricated
            # revision number. First change tags only; then the fragment.
            def edit(operations):
                path = docs/'entry-errors.json'
                scope = sorted(p for p in docs.glob('*.json') if p != registry)
                sources = [('model.json',model),('development-feedback.json',report)]
                preview = edit_file(registry,path,scope,operations,snapshots=sources,complete=True)
                edit_file(registry,path,scope,operations,snapshots=sources,complete=True,
                          apply=True,expected=preview['baseSha256'])
            edit([{'op':'set-tags','tags':['error'],'reason':'classify fixture'}])
            changed_doc = codes(validate(code.name))
            self.assertTrue({'document-changed','fragment-unchanged-document-changed'} <= changed_doc)
            self.assertNotIn('fragment-changed', changed_doc)
            edit([{'op':'update','kind':'fragment','id':fid,
                   'data':{'text': finding['interpretation'],'sources':[citation]}}])
            changed_fragment = codes(validate(code.name))
            self.assertTrue({'document-changed','fragment-changed','pointer-review-required'} <= changed_fragment)
            self.assertEqual(json.loads(companion.read_text()), updated)

if __name__ == '__main__':
    unittest.main()
