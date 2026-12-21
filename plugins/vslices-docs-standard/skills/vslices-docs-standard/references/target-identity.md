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

## Persistent denominations and binary lookup

Optional names map extends the experimental v1 registry without rewriting legacy registries on read. Each entry is keyed by an existing target and contains a nonempty name and aliases array. Normalized duplicates within an entry are rejected; collisions across targets are allowed. Create with `--name "Autorización de pago" --alias "Payment approval"`. Update with `name payments.authorization --name "Aprobación de pago" --alias "Autorización de pago"`; this replaces the denomination set, so retain old names explicitly as aliases when desired. Identity remains unchanged. All mutations share the creation lock and atomic replacement. Exact find remains compatible. Search includes key, derived lexical name, explicit name and aliases, deduplicates pairs and builds a sorted (normalized denomination, key) index; bisect selects the matching range. Index construction is O(m log m), lookup O(log m + matches); loading and validation still incur costs. No persistent index, fuzzy matching or semantic uniqueness claim. Four additional regression cases cover persistence, collision, rejection and legacy compatibility. CI results must be checked separately.

## DS-03.5 — Association metadata

Register independent artifact identities using `python scripts/artifacts.py --registry targets.json register payment-context --kind document --target payment --perspective context`. Nexus uses kind nexus and target without perspective; path uses kind path and repeatable --participates target keys. Targets must already exist. Query `python scripts/artifacts.py --registry targets.json for-target payment` returns direct Documents/Nexus separately from contextual Paths. Unknown target is an error, existing target with no associations returns empty arrays. Artifact identity is unique within the registry; multiple Documents of the same perspective are allowed provisionally. No ownership, content creation, question-level references, locator or deletion semantics yet. Perspective syntax is checked, not canonical vocabulary membership. Path participation is explicit, not inferred from references. The optional artifacts map is experimental association metadata, not a normative artifact instance or duplicate index of existing files. All writes share the same lock and atomic save; target mutations preserve associations. Query scans associations; optimize only after measuring. Six regression cases cover recovery, missing targets, duplicate identities, preservation, unknown queries and multi-target paths. Verify CI separately.

## DS-03.6 — Key evolution

Use `python scripts/targets.py --registry targets.json rekey payment --new-key approval --reason "clarify meaning"`. Only a current key can be changed; destination must be neither current nor historical. Atomically move denominations and update direct artifact targets and Path participation, append from/to/reason history, validate and save. Exact find resolves historical keys to current keys and returns redirectedFrom; search includes historical exact keys. Historical keys remain reserved. Artifact registration and for-target require current keys (resolve first). No automatic equivalence, retirement, actor/time audit or external file reference migration. History is a reconstructible redirect chain, not an immutable independent identity identifier. Four additional tests cover successive changes, associations, rejected mutations, reasons and malformed history. Verify CI before asserting success.


## DS-03.7 — Stable referential identity

This increment supersedes the association rewriting behavior of DS-03.6 and the v1 write compatibility described above. Registry schema v2 separates current semantic keys, persistent UUID identities (ids map), and denominations. New targets receive UUIDv4 identifiers using Python's standard library. Document and Nexus target references and Path participation persist UUIDs; rekey changes the key-to-ID mapping, denominations and redirect history, not the associations. Query results project current semantic keys; for-target also resolves historical keys. Registration accepts current keys or existing UUID references.

Read legacy v1 registries without rewriting their canonical bytes. Before writing a nonempty legacy registry, explicitly run:
```sh
python scripts/targets.py --registry targets.json migrate
```
Migration assigns identities and translates existing associations under the same lock and atomic replacement. Repeating migration of a nonempty v2 registry preserves its bytes. Empty registries are a boundary case not covered by this guarantee. Independently migrating divergent copies of the same legacy registry may assign different UUIDs; coordinate migration before branching or merging. UUID uniqueness is not semantic uniqueness. No SQLite or external runtime dependencies are introduced. POSIX locking remains a portability limitation.

Verification: commit e5ab0f72a07e8c84ada849649e3af74c08a626cb, GitHub Actions run 50705093217, Docs Standard job 156462664725: 28 tests passed in 1.459 seconds, including four DS-03.7 tests and the revised legacy denomination regression. All four matrix jobs succeeded. This establishes the tested experimental behavior, not cross-repository identity, distributed merge correctness or Windows support. DS-03's tested scope is complete; remaining persistence and portability boundaries belong to subsequent increments.
