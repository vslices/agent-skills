#!/usr/bin/env python3
"""Conservative directed VSlices Document linking with bundled ruamel.yaml.

Uses the vendored round-trip YAML parser in pure-Python mode. No pip install required.
Docs Standard remains the semantic authority for relationship meaning.
"""
from __future__ import annotations

import argparse
import io
import os
import pathlib
import sys
import tempfile
from dataclasses import dataclass
from typing import Any

# Resolve the vendored implementation before any site-packages copy.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "_vendor"))
from ruamel.yaml import YAML  # noqa: E402

YAML_RT = YAML(typ="rt", pure=True)
YAML_RT.preserve_quotes = True
YAML_RT.width = 1000
YAML_RT.indent(mapping=2, sequence=4, offset=2)


class RelationError(ValueError):
    pass


@dataclass
class Document:
    path: pathlib.Path
    original: str
    header: dict[str, Any]
    body: str


def workspace_path(root: pathlib.Path, name: str) -> pathlib.Path:
    if not name.strip() or pathlib.Path(name).is_absolute() or "\\" in name:
        raise RelationError("Use a nonempty, POSIX-style path relative to --workspace")
    base = root.resolve(strict=True)
    resolved = (base / name).resolve(strict=True)
    if not resolved.is_relative_to(base) or not resolved.is_file() or resolved.suffix.lower() != ".md":
        raise RelationError(f"Not a Markdown Document inside the workspace: {name}")
    return resolved


def document(path: pathlib.Path) -> Document:
    original = path.read_text(encoding="utf-8")
    if not original.startswith("---\n"):
        raise RelationError(f"Missing YAML front-matter: {path}")
    end = original.find("\n---\n", 4)
    if end == -1:
        raise RelationError(f"Unclosed YAML front-matter: {path}")
    header = YAML_RT.load(original[4:end])
    if not isinstance(header, dict):
        raise RelationError(f"Front-matter must be a mapping: {path}")
    artifact = header.get("artifact")
    if not isinstance(artifact, dict) or artifact.get("kind") != "document":
        raise RelationError(f"Target must be a VSlices Document: {path}")
    return Document(path, original, header, original[end + 5:])


def links(header: dict[str, Any]) -> list[dict[str, Any]]:
    metadata = header.get("metadata")
    if metadata is None:
        return []
    if not isinstance(metadata, dict):
        raise RelationError("metadata must be a mapping")
    relations = metadata.get("relates")
    if relations is None:
        return []
    if not isinstance(relations, list) or any(not isinstance(item, dict) for item in relations):
        raise RelationError("metadata.relates must be a list of mappings")
    return relations


def mutate(doc: Document, target: str, relation: str, reason: str | None, action: str, replace: bool) -> bool:
    if not relation or not relation.strip():
        raise RelationError("Relation predicate must be nonempty")
    head = doc.header
    predicate = relation.strip()
    current = links(head)
    matching = [item for item in current if item.get("target") == target and item.get("relation") == predicate]
    if len(matching) > 1:
        raise RelationError(f"Duplicate existing edges: {target} ({predicate})")
    if action == "unlink":
        if not matching:
            return False
        metadata = head["metadata"]
        relations = metadata["relates"]
        relations.remove(matching[0])
        if not relations:
            del metadata["relates"]
        if not metadata:
            del head["metadata"]
        return True
    if not reason or not reason.strip():
        raise RelationError("Relation reason must be nonempty")
    row = {"target": target, "relation": predicate, "reason": reason.strip()}
    if matching:
        existing = matching[0]
        if dict(existing) == row:
            return False
        if not replace:
            raise RelationError(f"Existing relation has different reason: {target} ({predicate}); use --replace")
        existing.update(row)
        return True
    metadata = head.setdefault("metadata", {})
    if not isinstance(metadata, dict):
        raise RelationError("metadata must be a mapping")
    relations = metadata.setdefault("relates", [])
    if not isinstance(relations, list) or any(not isinstance(item, dict) for item in relations):
        raise RelationError("metadata.relates must be a list of mappings")
    relations.append(row)
    return True


def render(doc: Document) -> str:
    output = io.StringIO()
    YAML_RT.dump(doc.header, output)
    return "---\n" + output.getvalue().rstrip("\n") + "\n---\n" + doc.body


def relpath(source: pathlib.Path, target: pathlib.Path) -> str:
    return pathlib.Path(os.path.relpath(target, start=source.parent)).as_posix()


def staged_write(changes: list[tuple[pathlib.Path, str, str]]) -> None:
    staged: list[tuple[pathlib.Path, pathlib.Path]] = []
    written: list[tuple[pathlib.Path, str]] = []
    try:
        for path, old, new in changes:
            if path.read_text(encoding="utf-8") != old:
                raise RelationError(f"Concurrent modification detected: {path}")
            fd, temp_name = tempfile.mkstemp(dir=path.parent, prefix=".vslices-relations-", suffix=".tmp")
            tmp = pathlib.Path(temp_name)
            staged.append((path, tmp))
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
                stream.write(new)
                stream.flush()
                os.fsync(stream.fileno())
            tmp.chmod(path.stat().st_mode)
        for path, tmp in staged:
            old = next(previous for current, previous, _ in changes if current == path)
            os.replace(tmp, path)
            written.append((path, old))
    except Exception:
        for path, old in reversed(written):
            path.write_text(old, encoding="utf-8")
        raise
    finally:
        for _, tmp in staged:
            tmp.unlink(missing_ok=True)


def execute(args: argparse.Namespace) -> int:
    root = pathlib.Path(args.workspace)
    if not root.is_dir():
        raise RelationError(f"Workspace not found: {root}")
    left = workspace_path(root, args.left)
    right = workspace_path(root, args.right)
    if left == right:
        raise RelationError("Self-links require separate justification; refusing")
    a, b = document(left), document(right)
    forward, backward = relpath(left, right), relpath(right, left)
    if args.action == "discovery":
        for label, doc in [(args.left, a), (args.right, b)]:
            print(f"{label}:")
            for item in links(doc.header):
                print(f"  -> {item.get('target')} [{item.get('relation')}] {item.get('reason')}")
        return 0
    if not args.forward_relation:
        raise RelationError("--forward-relation is required")
    if bool(args.reverse_relation) != bool(args.reverse_reason):
        raise RelationError("--reverse-relation and --reverse-reason must be supplied together")
    if args.action == "link" and not args.forward_reason:
        raise RelationError("--forward-reason is required")
    changed_a = mutate(a, forward, args.forward_relation, args.forward_reason, args.action, args.replace)
    changed_b = mutate(b, backward, args.reverse_relation, args.reverse_reason, args.action, args.replace) if args.reverse_relation else False
    print(f"{args.left} --{args.forward_relation}--> {args.right}")
    if args.reverse_relation:
        print(f"{args.right} --{args.reverse_relation}--> {args.left}")
    changes = [(doc.path, doc.original, render(doc)) for doc, changed in [(a, changed_a), (b, changed_b)] if changed]
    if not changes:
        print("No change (idempotent)")
    elif not args.apply:
        print(f"Dry-run; {len(changes)} Document(s) would change. Pass --apply to persist")
    else:
        staged_write(changes)
        print(f"Updated {len(changes)} Document(s); re-run discovery to inspect")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Directed links between VSlices Documents (bundled round-trip YAML)")
    parser.add_argument("action", choices=["discovery", "link", "unlink"])
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--left", required=True)
    parser.add_argument("--right", required=True)
    parser.add_argument("--forward-relation")
    parser.add_argument("--forward-reason")
    parser.add_argument("--reverse-relation")
    parser.add_argument("--reverse-reason")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        return execute(args)
    except (RelationError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
