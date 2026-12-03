#!/usr/bin/env python3
"""Conservative, CLI-inspired authoring of directed Docs Standard document links.

The semantic authority remains VSlices Docs Standard. The inverse is explicit,
never inferred. The script is a standalone skill helper, not the VSlices CLI.
"""
from __future__ import annotations

import argparse
import io
import os
import pathlib
import sys
import tempfile
from typing import Any

try:
    from ruamel.yaml import YAML
except ImportError:
    sys.exit("Missing dependency: install ruamel.yaml (python -m pip install ruamel.yaml)")

YAML_RT = YAML(typ="rt")
YAML_RT.preserve_quotes = True
YAML_RT.width = 1000


class RelationError(ValueError):
    pass


def workspace_path(root: pathlib.Path, text: str) -> pathlib.Path:
    if not text.strip():
        raise RelationError("Document path may not be empty")
    path = pathlib.Path(text)
    if path.is_absolute():
        raise RelationError("Use paths relative to --workspace")
    if "\\" in text:
        raise RelationError("Use POSIX-style relative paths")
    base = root.resolve(strict=True)
    resolved = (base / path).resolve(strict=True)
    if not resolved.is_relative_to(base):
        raise RelationError("Document path escapes the workspace")
    if not resolved.is_file() or resolved.suffix.lower() != ".md":
        raise RelationError(f"Not an existing Markdown document: {text}")
    return resolved


def document(path: pathlib.Path) -> tuple[str, dict[str, Any], str]:
    original = path.read_text(encoding="utf-8")
    if not original.startswith("---\n"):
        raise RelationError(f"Missing YAML front-matter: {path}")
    end = original.find("\n---\n", 4)
    if end == -1:
        raise RelationError(f"Unclosed YAML front-matter: {path}")
    header = original[4:end]
    body = original[end + 5 :]
    parsed = YAML_RT.load(header)
    if not isinstance(parsed, dict):
        raise RelationError(f"Front-matter must be a mapping: {path}")
    artifact = parsed.get("artifact")
    if not isinstance(artifact, dict) or artifact.get("kind") != "document":
        raise RelationError(f"Target must be a VSlices Document: {path}")
    return original, parsed, body


def render(header: dict[str, Any], body: str) -> str:
    stream = io.StringIO()
    YAML_RT.dump(header, stream)
    return "---\n" + stream.getvalue().rstrip("\n") + "\n---\n" + body


def links(header: dict[str, Any]) -> list[dict[str, Any]]:
    meta = header.get("metadata")
    if meta is None:
        return []
    if not isinstance(meta, dict):
        raise RelationError("metadata must be a mapping")
    rels = meta.get("relates")
    if rels is None:
        return []
    if not isinstance(rels, list) or any(not isinstance(item, dict) for item in rels):
        raise RelationError("metadata.relates must be a list of mappings")
    return rels


def add_link(header: dict[str, Any], target: str, relation: str, reason: str, *, replace: bool) -> bool:
    if not relation.strip() or not reason.strip():
        raise RelationError("Both relation and reason must be nonempty")
    meta = header.setdefault("metadata", {})
    if not isinstance(meta, dict):
        raise RelationError("metadata must be a mapping")
    rels = meta.setdefault("relates", [])
    if not isinstance(rels, list) or any(not isinstance(item, dict) for item in rels):
        raise RelationError("metadata.relates must be a list of mappings")
    row = {"target": target, "relation": relation.strip(), "reason": reason.strip()}
    matching = [entry for entry in rels if entry.get("target") == target and entry.get("relation") == row["relation"]]
    if matching:
        if len(matching) > 1:
            raise RelationError(f"Duplicate existing edges: {target} ({relation})")
        old = matching[0]
        if dict(old) == row:
            return False
        if not replace:
            raise RelationError(f"Existing relation has different reason: {target} ({relation}); use --replace")
        old.update(row)
        return True
    # A target can have more than one predicate, but conflicting same-target edits
    # must remain explicit; do not erase an unrelated predicate silently.
    rels.append(row)
    return True


def remove_link(header: dict[str, Any], target: str, relation: str) -> bool:
    meta = header.get("metadata")
    if not isinstance(meta, dict):
        return False
    rels = links(header)
    indexes = [i for i, entry in enumerate(rels) if entry.get("target") == target and entry.get("relation") == relation]
    for index in reversed(indexes):
        del rels[index]
    if not rels:
        meta.pop("relates", None)
    if not meta:
        header.pop("metadata", None)
    return bool(indexes)


def relpath(source: pathlib.Path, target: pathlib.Path) -> str:
    return pathlib.Path(os.path.relpath(target, start=source.parent)).as_posix()


def staged_write(changes: list[tuple[pathlib.Path, str, str]]) -> None:
    """Prestage every candidate; attempt rollback on write error, not crash-atomic."""
    temporary: list[tuple[pathlib.Path, pathlib.Path]] = []
    committed: list[tuple[pathlib.Path, str]] = []
    try:
        for path, old, new in changes:
            if path.read_text(encoding="utf-8") != old:
                raise RelationError(f"Concurrent modification detected: {path}")
            fd, name = tempfile.mkstemp(dir=path.parent, prefix=".vslices-relations-", suffix=".tmp")
            target = pathlib.Path(name)
            temporary.append((path, target))
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as writer:
                writer.write(new)
                writer.flush()
                os.fsync(writer.fileno())
            target.chmod(path.stat().st_mode)
        for path, temp in temporary:
            original = next(old for current, old, _ in changes if current == path)
            os.replace(temp, path)
            committed.append((path, original))
    except Exception:
        # Rollback is best effort; simultaneous edits and process crashes need
        # full Tooling transaction support for stronger guarantees.
        for path, original in reversed(committed):
            path.write_text(original, encoding="utf-8")
        raise
    finally:
        for _, temp in temporary:
            temp.unlink(missing_ok=True)


def execute(args: argparse.Namespace) -> int:
    root = pathlib.Path(args.workspace)
    if not root.is_dir():
        raise RelationError(f"Workspace not found: {root}")
    left = workspace_path(root, args.left)
    right = workspace_path(root, args.right)
    if left == right:
        raise RelationError("Self-links require a separately justified workflow; refusing")
    left_old, left_head, left_body = document(left)
    right_old, right_head, right_body = document(right)
    left_target, right_target = relpath(left, right), relpath(right, left)

    if args.action == "discovery":
        for name, head in [(args.left, left_head), (args.right, right_head)]:
            print(f"{name}:")
            for link in links(head):
                print(f"  -> {link.get('target')} [{link.get('relation')}] {link.get('reason')}")
        return 0

    if not args.forward_relation:
        raise RelationError("--forward-relation is required")
    if args.action == "link":
        if not args.forward_reason:
            raise RelationError("--forward-reason is required")
        if bool(args.reverse_relation) != bool(args.reverse_reason):
            raise RelationError("--reverse-relation and --reverse-reason must be supplied together")
        forward_changed = add_link(left_head, left_target, args.forward_relation, args.forward_reason, replace=args.replace)
        reverse_changed = (
            add_link(right_head, right_target, args.reverse_relation, args.reverse_reason, replace=args.replace)
            if args.reverse_relation else False
        )
    else:
        if bool(args.reverse_relation) != bool(args.reverse_reason):
            raise RelationError("--reverse-relation and --reverse-reason must be supplied together")
        forward_changed = remove_link(left_head, left_target, args.forward_relation)
        reverse_changed = remove_link(right_head, right_target, args.reverse_relation) if args.reverse_relation else False

    changes = []
    if forward_changed:
        changes.append((left, left_old, render(left_head, left_body)))
    if reverse_changed:
        changes.append((right, right_old, render(right_head, right_body)))
    summary = [f"{args.left} --{args.forward_relation}--> {args.right}"]
    if args.reverse_relation:
        summary.append(f"{args.right} --{args.reverse_relation}--> {args.left}")
    for line in summary:
        print(line)
    if not changes:
        print("No change (idempotent)")
        return 0
    print(f"{len(changes)} Document(s) would change" if not args.apply else f"Updating {len(changes)} Document(s)")
    if args.apply:
        staged_write(changes)
        print("Updated. Re-run discovery to inspect persisted relations.")
    else:
        print("Dry-run; pass --apply to persist")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CLI-inspired directed links between VSlices Documents")
    parser.add_argument("action", choices=["discovery", "link", "unlink"])
    parser.add_argument("--workspace", required=True, help="Directory containing both Documents")
    parser.add_argument("--left", required=True, help="Emitter Document relative to workspace")
    parser.add_argument("--right", required=True, help="Receiver Document relative to workspace")
    parser.add_argument("--forward-relation", help="Predicate left -> right")
    parser.add_argument("--forward-reason", help="Justification left -> right")
    parser.add_argument("--reverse-relation", help="Optional independently justified predicate right -> left")
    parser.add_argument("--reverse-reason", help="Justification right -> left, required if reverse predicate supplied")
    parser.add_argument("--replace", action="store_true", help="Explicitly replace reason for exact existing edge")
    parser.add_argument("--apply", action="store_true", help="Write after full preflight; default is dry-run")
    args = parser.parse_args()
    try:
        return execute(args)
    except (RelationError, OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
