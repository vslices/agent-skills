"""Resolve repository skills independently of their distribution plugin."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def resolve_skill(name):
    matches = [p for p in (ROOT / "plugins").glob("*/skills/*") if p.name == name and (p / "SKILL.md").is_file()]
    if len(matches) != 1:
        raise ValueError(f"Expected one skill {name}, found {len(matches)}")
    return matches[0]

if __name__ == "__main__":
    import sys
    print(resolve_skill(sys.argv[1]))
