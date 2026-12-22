# Documentary source contract (experimental)

Accept Semantic Pressure, Work Semantics Modeling and System Realizations Modeling context JSON outputs independently or together, alongside existing Documents, code and other evidence. No skill execution is a prerequisite. Do not mutate source models.

Cite each independently verifiable semantic fragment against the exact source passages. Do not require a source to be an accepted answer or interpretation: summaries, explicit open questions, events, conditions and alternatives can also support properly qualified claims. Recover actual identifiers; never invent them. Inspect history, citations and provenance where relevant. Validate with the owning skill's validator when available; disclose unavailable validation or unsupported versions. Do not treat structural validity as factual authority.

Semantic Pressure: distinguish current accepted answers, partial answers, alternatives, historical answers, summaries and consequences. Approval of a consequence is not implementation.
Work Semantics: recover actors, profiles, work chains, processes, flows and relations; distinguish Defined, Partial and other interpretations.
System Realizations: recover scope, spaces, points, features, capabilities, contracts, conditions, groups, solution units and relations; distinguish proposed realization from observed implementation.

## Generation and update

Identify the concrete documentary subject and applicable root question. Inspect existing Documents before creating new ones. Select relevant knowledge by meaning, not by one-to-one mapping of model kinds to document types. Preserve explicit unknowns, conflicts and source authority; silence is not proof of unknown knowledge. A model revision does not automatically supersede a documentary claim.

For updates compare source revisions when available, recover changed elements and their old/new references, and inspect documentary provenance and justified relationships. Treat these as review candidates, not proof of impact. If prior source is unavailable, compare current knowledge with existing content and disclose the limitation. Preserve unrelated content and explain material revisions. Do not silently resolve conflicting sources.

The resulting Document must be understandable independently of source JSON. Provenance enables verification, not a substitute for explanation. No automatic cross-model invariants or mandatory orchestration are introduced.

## Exact JSON provenance (DS-05.R)
The three upstream context schemas at commit 666b880c67f2a9ad04a11a7a1e751c3ec5629f21 use schemaVersion 1.0.0, contextId and integer revision. Semantic Pressure has no root kind field; its topics nest questions, answers, summaries and subtopics. The modeling contexts have kind work-semantics or system-realizations and elements with interpretation arrays, plus openQuestions. Each source may reference other areas of the context as well.

Use Python's built-in json and scripts/provenance.py:
```python
import json
from provenance import cite_json, resolve_json
from interrogation import start, answer_fragments

with open("context.json", encoding="utf-8") as f:
    snapshot = json.load(f)
source = cite_json("semantic-pressure", "context.json", snapshot,
                  "/topics/0/questions/0/answers/0/text")
value = resolve_json(source, snapshot)
plan = answer_fragments(start("registration", "behavior"), None,
    [{"text": value, "sources": [source]}],
    snapshots={"context.json": snapshot})
```
The example copies a passage; in real authoring preserve its qualification and cite relevant state, conditions or exceptions too. Choose pointers at the most precise useful granularity. Each reference stores locator, JSON Pointer, SHA-256 of the parsed canonical JSON (sorted object keys, compact serialization), and identifiers of containing objects where present. Model references additionally store contextId, revision and schemaVersion. Generic JSON uses kind json. Pass the actual snapshots as (locator, snapshot) pairs when citing multiple revisions of one locator; a legacy map keyed by locator remains supported for single revisions. Resolution selects the exact digest, never the latest revision implicitly. Resolve checks pointer syntax/existence, anchors, model header and snapshot identity, not full owning schema validation or entailment. A changed snapshot, even at the same revision, invalidates the reference; recover the cited version or explicitly review and recite. Keep the cited revision accessible in Git or another source store; the hash is not an archive. For non-JSON sources use precise locators such as document sections or line spans and manually verify the passages.

A source-backed fragment may cite multiple passages. A collection of citations attached to the entire Document is not a substitute. Check semantics separately: original qualifiers, referents, exceptions, authority, accepted vs proposed, and historical vs current. Do not infer knowledge from silence.

## Canonical constraints

Observed canonical tree: vslices/docs-standard 30da05850b51a99cbfc27ebc2ff428ba8edb0638; front-matter blob 656c5eaa5ac29604d38d33b123a7e994a1d5134e. Preserve artifact.kind/type/target, stable question IDs, justified metadata.relates and progressive question materialization. Question wording and type vocabulary belong to the standard. Do not promote deferred fields or require exhaustive question coverage.

Experimental JSON instances (DS-06) and deterministic Markdown lowering (DS-09) are implemented in preview.2, not normative replacements for current Markdown authoring. Keep existing Documents readable. Verify actual Tooling compatibility before migration.

DS-10 [semantic diagnostics](diagnostics.md) prepares exact evidence and model-state/context signals across explicit revisions; these are review candidates, not assertions of semantic correctness. Record reviewer-attributed findings with evidence and preserve source independence.

## DI-05/06

Consultar [contenido estructurado y tags](structured-content.md) para la extensión experimental. Los datos estructurados son valores copiados exactamente y las etiquetas no son relaciones ni nuevos tipos.
