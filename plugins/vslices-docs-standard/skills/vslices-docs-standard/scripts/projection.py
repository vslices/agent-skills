"""DS-09: deterministic Markdown projection of explicitly supplied JSON instances."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.parse import quote

import persistence
from provenance import _digest
from validation import read_json, validate_scope

MARKER = re.compile(r'^<!-- ds-projection:v1 owner=([0-9a-f]{64}) content=([0-9a-f]{64}) -->\n', re.M)
PUNCT = set(chr(92) + chr(96) + '*_{}[]<>#!|~&')
STATUS = {'partial': 'Parcial', 'unknown': 'Desconocido',
          'conflicting': 'Posiciones en conflicto', 'not-applicable': 'No aplicable'}
FAMILIES = {'document': 'Document', 'nexus': 'Nexus', 'path': 'Continuity Path'}


class ProjectionError(ValueError):
    def __init__(self, code, report=None):
        super().__init__(code)
        self.report = report


def require(condition, code):
    if not condition:
        raise ProjectionError(code)


def plain(value):
    """Render source text literally: no executable HTML, link or heading injection."""
    text = ''.join(chr(92) + ch if ch in PUNCT else ch for ch in value)
    # List markers and setext/thematic breaks need escaping at line start only.
    if text.startswith(('-', '+', '=')):
        return chr(92) + text
    match = re.match(r'^([0-9]{1,9})([.)])(?=\s|$)', text)
    if match:
        return text[:match.end(1)] + chr(92) + text[match.end(1):]
    return text


def inline(value):
    return plain(' '.join(value.splitlines()))


def paragraphs(value):
    # Escape markup while preserving visible text and paragraph order.
    lines = value.splitlines() or ['']
    def render_line(line):
        # Preserve meaningful indentation visually, without activating Markdown code blocks.
        expanded = line.expandtabs(4)
        leading = len(expanded) - len(expanded.lstrip(' '))
        return '&nbsp;' * leading + plain(expanded[leading:])
    return '  \n'.join(render_line(line) if line.strip() else '' for line in lines).replace('  \n  \n', '\n\n')


def scalar(value):
    return json.dumps(value, ensure_ascii=False)


def anchor(kind, ident):
    return f'ds-{kind}-{ident}'


def anchor_line(kind, ident):
    return f'<a name="{anchor(kind, ident)}"></a>'


def relative(origin, destination):
    return posixpath.relpath(destination, posixpath.dirname(origin) or '.')


def link(label, origin, destination, fragment=None):
    target = '' if origin == destination else quote(relative(origin, destination), safe='/.-_~')
    if fragment is not None:
        target += '#' + fragment
    return f'[{inline(label)}]({target})'


def build_labels(mapped):
    labels_by_artifact = {}
    for ident, (other, _) in mapped.items():
        a = other['artifact']
        target = other['responsibility'].get('target', a['id'])
        labels = {('artifact', ident): target + ' — ' + other['responsibility'].get('type', FAMILIES[a['kind']])}
        if 'rootId' in other:
            labels['question', other['rootId']] = other['responsibility']['question']['text']
        for q in other['questions']:
            labels['question', q['id']] = q['text']
        for p in other.get('points', []):
            labels['point', p['id']] = p['label']
        for e in other.get('connections', []):
            labels['connection', e['id']] = e['relation']
        for answer in ([other['rootAnswer']] if 'rootAnswer' in other else []) + [
                q['answer'] for q in other['questions'] if 'answer' in q]:
            labels['answer', answer['id']] = 'Respuesta ' + answer['id']
            for fragment in answer['fragments']:
                labels['fragment', fragment['id']] = 'Fragmento ' + fragment['id']
        labels_by_artifact[ident] = labels

    return labels_by_artifact


class Renderer:
    def __init__(self, instance, output, mapped, node_labels, target_names, canonical):
        self.instance = instance
        self.art = instance['artifact']
        self.resp = instance['responsibility']
        self.output = output
        self.mapped = mapped
        self.lines = []
        self.sources = {}
        self.children = defaultdict(list)
        self.points = defaultdict(list)
        for q in instance['questions']:
            self.children[q['parent']].append(q)
        for p in instance.get('points', []):
            self.points[p['questionId']].append(p)
        self.node_labels = node_labels
        self.targets = target_names
        self.canonical = canonical

    def target_label(self, ident):
        return self.targets.get(ident, ident) + ' (' + ident + ')' if ident in self.targets else ident

    def line(self, *values):
        self.lines.extend(values)

    def heading(self, level, value):
        self.line('#' * min(level, 6) + ' ' + inline(value), '')

    def evidence(self, sources):
        links = []
        for source in sources:
            digest = _digest(source)
            if digest not in self.sources:
                self.sources[digest] = (len(self.sources) + 1, source)
            number, _ = self.sources[digest]
            links.append(f'[S{number}](#ds-source-{digest})')
        return ' · '.join(links)

    def frontmatter(self):
        if self.art['kind'] != 'document' or 'type' not in self.resp:
            return ''
        lines = ['---', 'artifact:', '  kind: document',
                 '  type: ' + scalar(self.resp['type']), '  target: ' + scalar(self.resp['target'])]
        relations = []
        seen = set()
        for ref in self.instance['references']:
            dest = ref['to']
            other = self.mapped.get(dest['artifactId'])
            if (ref['from']['kind'] == dest['kind'] == 'artifact' and other
                    and other[0]['artifact']['kind'] == 'document'
                    and 'type' in other[0]['responsibility']):
                triple = (relative(self.output, other[1]), ref['relation'], ref['reason'])
                if triple not in seen:
                    relations.append(triple)
                    seen.add(triple)
        tags = self.instance.get('tags', [])
        if tags or relations:
            lines += ['metadata:']
        if tags:
            lines += ['  tags:'] + ['    - ' + scalar(tag) for tag in tags]
        if relations:
            lines += ['  relates:']
            for path, relation, reason in relations:
                lines += ['    - target: ' + scalar(path), '      relation: ' + scalar(relation),
                          '      reason: ' + scalar(reason)]
        return '\n'.join(lines + ['---', ''])

    def endpoint(self, address):
        ident, kind, node = (address[k] for k in ('artifactId', 'kind', 'nodeId'))
        if ident not in self.mapped:
            return inline(f'{ident} / {kind} / {node} (fuera del alcance proyectado)')
        target = self.mapped[ident][1]
        label = self.node_labels[ident][kind, node]
        if ident != self.art['id'] and kind != 'artifact':
            label = ident + ': ' + label
        return link(label, self.output, target, anchor(kind, node))

    def answer(self, answer):
        self.line(anchor_line('answer', answer['id']), '')
        for fragment in answer['fragments']:
            self.line(anchor_line('fragment', fragment['id']), '', paragraphs(fragment['text']),
                      '', 'Fuentes: ' + self.evidence(fragment['sources']), '')
            for entry in fragment.get('structured', {}).get('entries', []):
                raw = json.dumps(entry['value'], ensure_ascii=False, sort_keys=True, indent=2)
                fence = chr(96) * max(3, 1 + max((len(m) for m in re.findall(chr(96) + '+', raw)), default=0))
                self.line('Contenido estructurado — ' + self.evidence([fragment['sources'][entry['sourceIndex']]]), '',
                          fence + 'json', raw, fence, '')

    def limitation(self, lim):
        self.line('**' + STATUS[lim['status']] + ':** ' + paragraphs(lim['reason']), '')
        if lim['sources']:
            self.line('Fuentes: ' + self.evidence(lim['sources']), '')
        for position in lim.get('positions', []):
            self.line('- ' + paragraphs(position['text']) + ' — ' + self.evidence(position['sources']), '')

    def question(self, ident, text, reason, answer, limit, depth, definition_id=None):
        self.line(anchor_line('question', ident), '')
        if depth <= 5:
            self.heading(depth + 1, text)
        else:
            self.line('**' + inline(text) + '**', '')
        if reason is not None:
            self.line('Motivo de organización: ' + paragraphs(reason), '')
        if definition_id is not None:
            self.line('Pregunta de definición: ' + inline(definition_id), '')
        if answer is not None:
            self.answer(answer)
        if limit is not None:
            self.limitation(limit)
        for p in self.points.get(ident, []):
            self.line(anchor_line('point', p['id']), '', '- ' + paragraphs(p['label']) +
                      (' (target: ' + inline(self.target_label(p['targetId'])) + ')' if 'targetId' in p else '') +
                      ' — ' + self.evidence(p['sources']), '')

    def render_questions(self):
        instance = self.instance
        root = instance.get('rootId')
        if root is not None:
            self.question(root, self.resp['question']['text'], None, instance.get('rootAnswer'),
                          instance.get('rootLimitation'), 1, self.resp['question'].get('id'))
        stack = [(q, 2 if root else 1) for q in reversed(self.children[None])]
        while stack:
            q, depth = stack.pop()
            parent = q['parent'] or root
            if parent is not None:
                self.line('Pregunta superior: ' + link(self.node_labels[self.art['id']]['question', parent],
                                                       self.output, self.output, anchor('question', parent)), '')
            self.question(q['id'], q['text'], q['reason'], q.get('answer'), q.get('limitation'),
                          depth, q.get('definitionId'))
            stack.extend((child, depth+1) for child in reversed(self.children[q['id']]))

    def render(self):
        instance, art, resp = self.instance, self.art, self.resp
        self.line(anchor_line('artifact', art['id']), '')
        self.heading(1, resp.get('target', art['id']) + ' — ' + resp.get('type', FAMILIES[art['kind']]))
        self.line('> Proyección generada del JSON canónico. Revisar o editar el JSON, no esta vista.', '',
                  'Familia: ' + FAMILIES[art['kind']] + ' · Revisión: ' + str(instance['revision']), '',
                  'ID de artefacto: ' + inline(art['id']), '',
                  '[JSON canónico](' + quote(self.canonical, safe='/.-_~') + ') · SHA256: ' + _digest(instance), '')
        if art['kind'] == 'path':
            if art['targetIds']:
                self.line('Participantes: ' + ', '.join(inline(self.target_label(t)) for t in art['targetIds']), '')
        else:
            self.line('Target: ' + inline(self.target_label(art['targetId'])), '')
        if 'type' in resp:
            self.line('Definición: ' + inline(resp['definition']['path']) + ' · blob ' +
                      inline(resp['definition']['blob']), '')
        else:
            self.line('Responsabilidad sin tipo registrado: ' + paragraphs(resp['typelessReason']), '')
            if 'purpose' in resp:
                self.line('Propósito: ' + paragraphs(resp['purpose']), '')
        if instance.get('tags'):
            self.line('Tags: ' + ', '.join(inline(t) for t in instance['tags']), '')
        self.line('Continuidad: ' + paragraphs(instance['continuity']), '')
        self.render_questions()
        if instance.get('connections'):
            self.heading(2, 'Conexiones del recorrido')
            for e in instance['connections']:
                origin = {'artifactId': art['id'], 'kind': 'point', 'nodeId': e['from']}
                dest = {'artifactId': art['id'], 'kind': 'point', 'nodeId': e['to']}
                self.line(anchor_line('connection', e['id']), '', '- ' + self.endpoint(origin) +
                          ' → **' + inline(e['relation']) + '** → ' + self.endpoint(dest) +
                          ' — ' + self.evidence(e['sources']), '')
        if instance['references']:
            self.heading(2, 'Perspectivas y referencias' if art['kind'] == 'nexus' else 'Referencias')
            for ref in instance['references']:
                self.line(anchor_line('reference', ref['id']), '', '- ' + self.endpoint(ref['from']) +
                          ' → **' + inline(ref['relation']) + '** → ' + self.endpoint(ref['to']), '',
                          '  Motivo: ' + inline(ref['reason']) + ' — ' + self.evidence(ref['sources']), '')
        if self.sources:
            self.heading(2, 'Fuentes')
            for digest, (number, source) in self.sources.items():
                self.line(f'<a name="ds-source-{digest}"></a>', '',
                          f'**S{number}** · ' + inline(source['kind']) + ' · ' + inline(source['locator']), '')
                raw = json.dumps(source, ensure_ascii=False, sort_keys=True, indent=2)
                fence = chr(96) * max(3, 1 + max((len(m) for m in re.findall(chr(96) + '+', raw)), default=0))
                self.line(fence + 'json', raw, fence, '')
        return self.frontmatter() + '\n'.join(self.lines).rstrip() + '\n'


def sha_text(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def marked(content, owner):
    marker = f'<!-- ds-projection:v1 owner={owner} content={sha_text(content)} -->\n'
    if content.startswith('---\n'):
        idx = content.index('\n---\n', 4) + 5
        return content[:idx] + marker + content[idx:]
    return marker + content


def check_existing(path, owner):
    if not path.exists():
        return None
    raw = path.read_bytes().decode('utf-8')
    matches = list(MARKER.finditer(raw))
    require(len(matches) == 1, 'not-managed-projection: ' + str(path))
    match = matches[0]
    require(match.group(1) == owner, 'projection-owner-mismatch: ' + str(path))
    content = raw[:match.start()] + raw[match.end():]
    require(sha_text(content) == match.group(2), 'projection-manually-modified: ' + str(path))
    return raw


def project_files(registry, root, mappings, *, snapshots=(), complete=False, check=False):
    """Project only explicit input/output pairs. Preflight all outputs before writing."""
    registry, root = Path(registry).resolve(), Path(root).resolve()
    require(bool(mappings), 'projection-mappings-required')
    inputs, outputs = {}, {}
    for source, output in mappings:
        source = Path(source).resolve()
        output = PurePosixPath(output)
        require(not output.is_absolute() and '..' not in output.parts and output.suffix == '.md'
                and '\\' not in str(output), 'invalid-projection-path')
        lexical = root
        for part in output.parts:
            lexical = lexical / part
            require(not lexical.is_symlink(), 'projection-symlink-not-supported')
        dest = lexical.resolve()
        require(dest.is_relative_to(root) and dest.suffix == '.md', 'projection-outside-root')
        rel = dest.relative_to(root).as_posix()
        require(source != registry and source not in inputs and dest not in outputs, 'duplicate-projection-mapping')
        inputs[source] = rel
        outputs[dest] = source
    require(not set(inputs) & set(outputs) and registry not in outputs, 'projection-overwrites-canonical-input')
    registry_data = read_json(registry)
    instances = {str(p): persistence.load(p) for p in inputs}
    validation = validate_scope(registry_data, instances, snapshots=snapshots, complete=complete,
                                registry_label=str(registry))
    if validation['errors']:
        raise ProjectionError('invalid-projection-scope', validation)
    mapped = {i['artifact']['id']: (i, inputs[Path(p)]) for p, i in instances.items()}
    node_labels = build_labels(mapped)
    target_names = {uuid: registry_data.get('names', {}).get(key, {}).get('name', key)
                    for key, uuid in registry_data['ids'].items()}
    planned = []
    registry_identity = os.path.relpath(registry, root).replace(os.sep, '/')
    for dest, source in sorted(outputs.items()):
        instance = instances[str(source)]
        aid = instance['artifact']['id']
        owner = _digest([registry_identity, aid])
        canonical = os.path.relpath(source, dest.parent).replace(os.sep, '/')
        content = Renderer(instance, inputs[source], mapped, node_labels, target_names, canonical).render()
        raw = marked(content, owner)
        old = check_existing(dest, owner)
        planned.append((dest, aid, raw, owner, old, 'current' if old == raw else 'missing' if old is None else 'stale'))
    if not check:
        for dest, _, raw, owner, old, status in planned:
            if status != 'current':
                require(check_existing(dest, owner) == old, 'projection-changed-during-write')
                dest.parent.mkdir(parents=True, exist_ok=True)
                persistence._atomic_write(dest, raw)
    return {'status': ('outdated' if any(s != 'current' for _, _, _, _, _, s in planned) else 'current')
                      if check else 'projected',
            'outputs': [{'file': str(dest), 'artifactId': aid, 'status': status if check else
                         'unchanged' if status == 'current' else 'written'} for dest, aid, _, _, _, status in planned],
            'validation': validation}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', required=True, type=Path)
    parser.add_argument('--output-root', required=True, type=Path)
    parser.add_argument('--artifact', nargs=2, action='append', required=True, metavar=('JSON', 'MARKDOWN'))
    parser.add_argument('--source', nargs=2, action='append', default=[], metavar=('LOCATOR', 'FILE'))
    parser.add_argument('--complete', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        result = project_files(args.registry, args.output_root, args.artifact,
                               snapshots=[(locator, read_json(path)) for locator, path in args.source],
                               complete=args.complete, check=args.check)
        code = 2 if result['status'] == 'outdated' else 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        result = {'status': 'rejected', 'error': str(exc)}
        if isinstance(exc, ProjectionError) and exc.report is not None:
            result['validation'] = exc.report
        code = 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
