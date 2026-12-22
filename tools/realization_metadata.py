"""Validate per-file realization metadata; query documents only through Knowledge Reader.

Neither an unchanged digest nor a textual C# declaration proves semantics,
compilation, or correctness. The caller supplies the realization file scope.
No code, metadata, or canonical documentary content is written.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=True, sort_keys=True,
                                      separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f'duplicate-key: {key}')
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f'invalid-json-constant: {value}')))


def string(value):
    return isinstance(value, str) and bool(value.strip())


def sha256(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def shape(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= set(value) or set(value) - set(required) - set(optional):
        raise ValueError('invalid-object-fields')


def strings(value, fields):
    if not all(string(value.get(k)) for k in fields):
        raise ValueError('nonempty-string-required')


def pointer_tokens(pointer):
    if not isinstance(pointer, str) or (pointer != '' and not pointer.startswith('/')):
        raise ValueError('invalid-json-pointer')
    result = []
    for raw in pointer.split('/')[1:]:
        if re.search(r'~(?![01])', raw):
            raise ValueError('invalid-json-pointer-escape')
        result.append(raw.replace('~1', '/').replace('~0', '~'))
    return result


def resolve_pointer(value, pointer):
    for token in pointer_tokens(pointer):
        if isinstance(value, dict) and token in value:
            value = value[token]
        elif isinstance(value, list) and re.fullmatch(r'0|[1-9][0-9]*', token) and len(token) < 20 and int(token) < len(value):
            value = value[int(token)]
        else:
            raise ValueError('unresolved-json-pointer')
    return value


def validate_source(source):
    if not isinstance(source, dict):
        raise ValueError('invalid-source')
    if source.get('kind') == 'document':
        shape(source, ('kind','artifactId','fragmentId','revision','digest'),
              ('grid','pointer','fragmentSha256'))
        strings(source, ('artifactId','fragmentId'))
        if type(source['revision']) is not int or source['revision'] < 1 or not sha256(source['digest']):
            raise ValueError('invalid-document-observation')
        if 'fragmentSha256' in source and not sha256(source['fragmentSha256']):
            raise ValueError('invalid-fragment-digest')
        if 'pointer' in source:
            pointer_tokens(source['pointer'])
        if 'grid' in source:
            shape(source['grid'], ('contextId','elementId','interpretationId'))
            strings(source['grid'], ('contextId','elementId','interpretationId'))
    elif source.get('kind') == 'direct':
        shape(source, ('kind','locator','text'), ('digest',))
        strings(source, ('locator','text'))
        if 'digest' in source and not sha256(source['digest']):
            raise ValueError('invalid-direct-digest')
    else:
        raise ValueError('unknown-source-kind')


def validate_metadata(obj):
    shape(obj, ('schemaVersion','codeSha256','correspondences'))
    if obj['schemaVersion'] != '1.0.0' or not sha256(obj['codeSha256']):
        raise ValueError('invalid-metadata-header')
    if not isinstance(obj['correspondences'], list) or not obj['correspondences']:
        raise ValueError('correspondences-required')
    for counterpart in obj['correspondences']:
        shape(counterpart, ('target','sources','interpretation'), ('decision',))
        shape(counterpart['target'], ('symbol',), ('member',))
        strings(counterpart['target'], counterpart['target'])
        strings(counterpart, ('interpretation',))
        if 'decision' in counterpart:
            strings(counterpart, ('decision',))
        if not isinstance(counterpart['sources'], list):
            raise ValueError('sources-list-required')
        if not counterpart['sources'] and not string(counterpart.get('decision')):
            raise ValueError('unsourced-correspondence-requires-decision')
        for ref in counterpart['sources']:
            validate_source(ref)
    return obj


def local_path(root, relative):
    path = Path(relative)
    if path.is_absolute() or not path.parts or '..' in path.parts:
        raise ValueError('path-outside-scope')
    path = (root / path).resolve()
    if not path.is_relative_to(root):
        raise ValueError('path-outside-scope')
    return path


class Reader:
    """One observed snapshot per report. Never fall back to reading document files."""
    def __init__(self, script, registry, root, mode, complete):
        self.command = [sys.executable, str(script), '--registry', str(registry), '--root', str(root), '--mode', mode]
        if complete:
            self.command.append('--complete')
        if mode != 'cached':
            self.command.append('--strict')
        self.snapshot = None
        self.observations = {}
        self.scope = None
        self.complete = None
        self.diagnostics = None

    def get(self, operation, artifact, fragment):
        key = (operation, artifact, fragment)
        if key in self.observations:
            return self.observations[key]
        cmd = self.command[:]
        if self.snapshot:
            cmd += ['--expect-snapshot', self.snapshot]
        result = subprocess.run(cmd+[operation, artifact, fragment], text=True,
                                capture_output=True, timeout=60)
        try:
            data = json.loads(result.stdout)
        except ValueError:
            raise ValueError('reader-invalid-response') from None
        if result.returncode:
            raise ValueError('reader-error: '+str(data.get('error', 'unknown')))
        if not sha256(data.get('snapshot')) or not isinstance(data.get('diagnostics'), list):
            raise ValueError('reader-invalid-envelope')
        if self.snapshot and self.snapshot != data['snapshot']:
            raise ValueError('reader-snapshot-changed')
        self.snapshot = data['snapshot']
        self.scope = data.get('scope')
        self.complete = data.get('completeDeclared')
        self.diagnostics = data['diagnostics']
        self.observations[key] = data
        return data


def issue(items, code, detail=None, severity='review'):
    result = {'code': code, 'severity': severity}
    if detail is not None:
        result['detail'] = detail
    items.append(result)


def symbol_observation(path, target, items, raw):
    # A deliberately limited textual check, not a C# parser. Unsupported
    # constructs cannot be classified as missing compiler symbols.
    if path.suffix != '.cs':
        issue(items, 'symbol-not-verifiable', 'Only simple C# file-scoped namespace declarations are examined.')
        return
    text = raw.decode('utf-8-sig')
    # Replace ordinary comments and quoted literals. Refuse raw strings,
    # interpolated strings and preprocessor branches, which need a real lexer.
    if any(token in text for token in ('"""','$"', '$@"', '@$"')) or re.search(r'^\s*#', text, re.M):
        issue(items, 'symbol-not-verifiable', 'Unsupported C# lexical construct.')
        return
    stripped = re.sub(r'/\*.*?\*/|//[^\n]*|@"(?:[^"]|"")*"|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                      lambda match: ' ' * len(match.group()), text, flags=re.S)
    namespaces = re.findall(r'\bnamespace\s+([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)\s*;', stripped)
    symbol = target['symbol']
    if len(namespaces) != 1 or not symbol.startswith(namespaces[0]+'.'):
        issue(items, 'symbol-not-verifiable', 'No matching unique file-scoped namespace.')
        return
    name = symbol[len(namespaces[0])+1:]
    if not re.fullmatch(r'[A-Za-z_]\w*', name):
        issue(items, 'symbol-not-verifiable', 'Nested, generic or non-simple names need a compiler-aware check.')
        return
    # Only declarations at namespace brace depth zero are in this subset.
    candidates = []
    depth = 0
    pattern = re.compile(r'\b(?:record\s+(?:class\s+|struct\s+)?|class\s+|struct\s+|interface\s+|enum\s+)'
                         +re.escape(name)+r'\b|[{}]')
    for match in pattern.finditer(stripped):
        value = match.group()
        if value == '{':
            depth += 1
        elif value == '}':
            depth -= 1
        elif depth == 0:
            candidates.append(match.start())
    if depth != 0:
        issue(items, 'symbol-not-verifiable', 'Unbalanced lexical braces.')
    elif not candidates:
        issue(items, 'symbol-not-located', 'No matching simple textual declaration; compiler not consulted.')
    elif len(candidates) != 1:
        issue(items, 'symbol-ambiguous', 'Multiple matching textual declarations; compiler not consulted.')
    else:
        issue(items, 'symbol-textual-match', 'One simple declaration observed; compiler not consulted.', 'info')
    if 'member' in target:
        issue(items, 'member-not-verifiable', 'Member/signature resolution requires compiler-aware verification.')


def observe_direct(ref, root, items):
    if root is None:
        issue(items, 'direct-source-unverified', 'No explicit direct-source root.')
        return
    # External locators cannot be resolved by this validator.
    if '://' in ref['locator'] or ':' in ref['locator'] or '\\' in ref['locator']:
        issue(items, 'direct-source-unverified', 'Non-local locator.')
        return
    try:
        path = local_path(root, ref['locator'])
        if not path.is_file():
            issue(items, 'direct-source-not-located', ref['locator'])
            return
        raw = path.read_bytes()
        if 'digest' in ref and hashlib.sha256(raw).hexdigest() != ref['digest']:
            issue(items, 'direct-source-changed', ref['locator'])
        elif 'digest' not in ref:
            issue(items, 'direct-source-digest-unrecorded', ref['locator'])
        if ref['text'] not in raw.decode('utf-8'):
            issue(items, 'direct-passage-not-located', ref['locator'])
    except (ValueError, OSError) as e:
        issue(items, 'direct-source-unverified', str(e))


def observe_document(ref, reader, items):
    try:
        observed = reader.get('get-grid' if 'grid' in ref else 'get-fragment', ref['artifactId'], ref['fragmentId'])
        result = observed['result']
        if observed['diagnostics'] or not observed.get('completeDeclared'):
            issue(items, 'document-scope-limited', {'completeDeclared': observed.get('completeDeclared'),
                                                   'diagnostics': observed['diagnostics']})
        status = result.get('status')
        if status != 'found':
            issue(items, 'document-reference-'+str(status or 'unverified'), result.get('locations'))
            return
        if result['artifactId'] != ref['artifactId']:
            raise ValueError('reader-artifact-mismatch')
        fragment = result['fragment'] if 'grid' in ref else result['matches'][0]['fragment']
        if fragment.get('id') != ref['fragmentId']:
            raise ValueError('reader-fragment-mismatch')
        changed = result['revision'] != ref['revision'] or result['digest'] != ref['digest']
        if changed:
            issue(items, 'document-changed', {'revision': result['revision'], 'digest': result['digest']})
        fragment_changed = None
        if 'fragmentSha256' in ref:
            actual = digest(fragment)
            fragment_changed = actual != ref['fragmentSha256']
            if fragment_changed:
                issue(items, 'fragment-changed', actual)
            elif changed:
                issue(items, 'fragment-unchanged-document-changed', severity='info')
        if 'grid' in ref:
            selected = ref['grid']
            info = result['grid']
            if any(selected[k] != info[k] for k in ('contextId','elementId')):
                issue(items, 'grid-identity-mismatch')
            else:
                # The original element is one of the exact exported records.
                elements = [e['value'] for e in fragment['structured']['entries']
                            if isinstance(e.get('value'), dict) and e['value'].get('id') == selected['elementId']
                            and 'interpretations' in e['value']]
                if len(elements) != 1:
                    issue(items, 'grid-element-unverified')
                else:
                    matches = [i for i in elements[0]['interpretations'] if i['id'] == selected['interpretationId']]
                    if len(matches) != 1:
                        issue(items, 'interpretation-not-located' if not matches else 'interpretation-ambiguous')
                    elif selected['interpretationId'] != info.get('currentInterpretationId'):
                        issue(items, 'interpretation-not-current', info.get('currentInterpretationId'))
        if 'pointer' in ref:
            try:
                resolve_pointer(fragment, ref['pointer'])
            except ValueError as e:
                issue(items, 'pointer-unresolved', str(e))
            else:
                if fragment_changed or (changed and fragment_changed is None):
                    issue(items, 'pointer-review-required', 'Pointer resolves in changed data; selection may have moved.')
    except (KeyError, TypeError, ValueError, OSError, subprocess.TimeoutExpired) as e:
        issue(items, 'document-unverified', str(e))


def validate_file(root, relative, reader, direct_root=None):
    result = {'path': relative, 'diagnostics': [], 'correspondences': []}
    items = result['diagnostics']
    try:
        # Keep lexical association; do not silently associate a symlink target
        # with the target's own companion. Both resolved paths must be inside root.
        requested = Path(relative)
        is_companion = requested.name.endswith('.meta.json')
        code_rel = str(requested.with_name(requested.name[:-10])) if is_companion else relative
        code = local_path(root, code_rel)
        meta = local_path(root, code_rel+'.meta.json')
        if (root / code_rel).is_symlink() or (root / (code_rel+'.meta.json')).is_symlink():
            raise ValueError('symlink-association-unsupported')
        result['path'] = code_rel
        if not code.is_file():
            issue(items, 'code-not-located', code_rel, 'invalid')
            return result
        if not meta.is_file():
            issue(items, 'companion-not-located', code_rel+'.meta.json', 'invalid')
            return result
        obj = validate_metadata(read_json(meta))
        code_bytes = code.read_bytes()
        actual = hashlib.sha256(code_bytes).hexdigest()
        if actual != obj['codeSha256']:
            issue(items, 'code-changed', actual)
        for ix, counterpart in enumerate(obj['correspondences']):
            entry = {'index': ix, 'target': counterpart['target'], 'diagnostics': [], 'sources': []}
            result['correspondences'].append(entry)
            symbol_observation(code, counterpart['target'], entry['diagnostics'], code_bytes)
            if not counterpart['sources']:
                issue(entry['diagnostics'], 'local-decision-no-external-source', severity='info')
            for si, ref in enumerate(counterpart['sources']):
                observation = {'index': si, 'kind': ref['kind'], 'diagnostics': []}
                entry['sources'].append(observation)
                if ref['kind'] == 'document':
                    observe_document(ref, reader, observation['diagnostics'])
                else:
                    observe_direct(ref, direct_root, observation['diagnostics'])
    except (ValueError, OSError, TypeError) as e:
        issue(items, 'invalid-metadata-or-association', str(e), 'invalid')
    return result


def all_diagnostics(file):
    yield from file['diagnostics']
    for correspondence in file['correspondences']:
        yield from correspondence['diagnostics']
        for source in correspondence['sources']:
            yield from source['diagnostics']


def validate(root, files, reader, direct_root=None):
    root = Path(root).resolve()
    direct_root = Path(direct_root).resolve() if direct_root is not None else None
    results = [validate_file(root, p, reader, direct_root) for p in files]
    severity = {d['severity'] for file in results for d in all_diagnostics(file)}
    status = 'invalid' if 'invalid' in severity else 'review-required' if 'review' in severity else 'unchanged-observed'
    return {'schemaVersion': '1.0.0', 'status': status, 'snapshot': reader.snapshot,
            'completeDeclared': reader.complete, 'readerDiagnostics': reader.diagnostics,
            'semanticVerification': 'not-performed', 'files': results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--code-root', required=True, type=Path)
    parser.add_argument('--file', action='append', required=True,
                        help='Explicit relative realization source or companion; repeat for each file.')
    parser.add_argument('--reader', required=True, type=Path, help='Actual Knowledge Reader reader.py.')
    parser.add_argument('--registry', required=True, type=Path)
    parser.add_argument('--root', required=True, type=Path, help='Documentary scope, not code root.')
    parser.add_argument('--direct-root', type=Path, help='Explicit local root for direct source locators.')
    parser.add_argument('--complete', action='store_true')
    parser.add_argument('--mode', choices=('native','auto','cached'), default='native')
    args = parser.parse_args(argv)
    reader = Reader(args.reader, args.registry, args.root, args.mode, args.complete)
    report = validate(args.code_root, args.file, reader, args.direct_root)
    print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    return {'unchanged-observed': 0, 'invalid': 1, 'review-required': 2}[report['status']]


if __name__ == '__main__':
    raise SystemExit(main())
