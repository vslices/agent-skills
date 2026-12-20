# DS-03.1 — Target identity experiment

Develop each semantic increment together with a minimal executable mechanism, tests and review. Later validation and operations milestones integrate rather than defer these guarantees.

A target identifies a semantic subject independently of artifacts that reference it. For this experiment one explicitly selected registry file defines the uniqueness scope. A stable, exact semantic key is registered once; reuse it rather than create it again. This is key uniqueness, not proof that differently named keys denote different subjects.

Run from the skill directory:
```sh
python scripts/targets.py --registry targets.json find payments.authorization
python scripts/targets.py --registry targets.json create payments.authorization
python -m unittest discover -s scripts -p 'test_targets.py' -v
```

The experimental JSON registry stores strictly ascending unique keys, using ASCII lowercase alphanumeric segments separated by dots or hyphens. This syntax and JSON format are provisional, not normative. Lookup uses bisect after loading and validating the registry (O(n) loading/validation, O(log n) lookup); insertion and persistence are O(n). No persistent binary tree or fuzzy name search yet. The registry is the source of target keys, not a duplicate index of Documents.

Creation checks uniqueness inside a POSIX advisory file lock and atomically replaces the registry. Cooperating processes must use the same resolved registry and lock; no Windows support or crash-durability guarantee. Parent directory must exist. Do not edit the registry concurrently outside the mechanism.

Local Linux execution: seven unittest cases passed (12.944 seconds): empty lookup, persistence, duplicate unchanged bytes, sorted insertion/lookup, eight competing processes with one success, malformed/unsorted/duplicate registry rejection, invalid key. GitHub CI and artifact creation integration remain unverified. Names, aliases, rename, artifact references, cross-space identity and semantic duplicate detection remain future increments.

## DS-03.2 and DS-03.3 — scope and lexical discovery

The explicitly selected registry is the provisional identity scope. Independent registries may reuse keys. Search with `python scripts/targets.py --registry targets.json search "payment authorization"`. Normalize Unicode NFKC, case and whitespace; derive lexical names from key segments by replacing dots and hyphens with spaces. Return all exact normalized matches with found, ambiguous or not-found status; never choose an ambiguous candidate. This is a linear lexical projection, not a persisted human name or alias index. Keep exact find and create unchanged. Do not interpret not-found as proof of semantic novelty. Persisted human names, aliases and stable renaming remain pending. Add tests for independent scopes, ambiguous search, empty query and boolean schema version rejection. Docs Standard now participates in regression CI; verify run results before claiming success.
