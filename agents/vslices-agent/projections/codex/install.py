"""Opt-in installation of the Codex primary-session projection."""
import argparse
from pathlib import Path

def install(workspace: Path, dry_run: bool = False) -> str:
    if not workspace.is_dir():
        raise ValueError("Workspace must be an existing directory")
    source = Path(__file__).with_name("AGENTS.md")
    target = workspace / "AGENTS.md"
    content = source.read_bytes()
    if target.is_symlink():
        raise ValueError("Refusing symbolic link")
    if target.exists():
        if target.is_file() and target.read_bytes() == content:
            return "unchanged"
        raise ValueError("Existing AGENTS.md differs; integrate manually")
    if dry_run:
        return "would create"
    with target.open("xb") as stream:
        stream.write(content)
    return "created"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        print(install(args.workspace, args.dry_run))
    except (ValueError, OSError) as exc:
        parser.exit(1, str(exc) + "\n")
