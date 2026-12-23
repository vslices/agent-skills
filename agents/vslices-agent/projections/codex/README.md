# Codex primary-session projection

AGENTS.md is a generated copy of the common definition. Codex loads applicable AGENTS.md instructions at session start (https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide). For an opt-in test, copy it to a disposable workspace root that has no existing AGENTS.md; otherwise review and integrate with existing instructions manually. Install desired VSlices plugins separately through the existing marketplace. Start Codex in that workspace and give a normal work intention. Do not overwrite existing instructions or alter permissions. This is a primary-session instruction projection, not a selectable custom agent or subagent. Runtime loading and behavior remain untested.

## Optional installer

Run `python agents/vslices-agent/projections/codex/install.py /path/to/workspace --dry-run` from the repository root, then omit `--dry-run` to install. Existing differing instructions are preserved. This is a provisional opt-in mechanism, not marketplace integration. Behavioral evaluation is follow-up work, not a preview publication gate.
