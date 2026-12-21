# DS-04 — Vocabulary boundaries (experimental)

Distinguish the semantic subject (target), persistent target identity (UUID), current semantic key, human denominations, artifact identity, locator and reference. None implies ownership. A documentary perspective describes the question responsibility of a Document; it is not a target or a file format. Document, Nexus and Continuity Path are artifact families, not interchangeable perspectives. A Path objective guides exploration; participation is contextual, not ownership. A Nexus groups perspectives without owning Documents.

Use canonical definitions for named types and question responsibilities. Experimental registration accepts syntactically valid perspective keys; it does not establish canonical membership. Do not invent normative types from observed model elements. A question, answer, claim, source and provenance reference have different responsibilities: a question guides authoring, an answer supplies knowledge, a claim expresses documentary knowledge, a source supplies evidence, and provenance identifies its origin. Unknown is not equivalent to not applicable.

JSON is the agreed direction for experimental canonical instance persistence; Markdown is a planned projection. Existing normative Markdown remains supported. SQLite and derived indexes belong to the independent future reader, not the authoring contract.

This vocabulary is a review baseline, not a new normative manifest or executable schema. Next increment must reconcile named types with the canonical manifest and introduce validation only where the owning definitions support it.

## DS-04.2 — Manifest inventory
The pinned JSON inventory projects the canonical manifest blob 2976a3c488b638656a5cf1ab5293832fb7cb25f4: 16 Documents, 13 Paths, 2 Nexus definitions and 4 Support Notes. Support Notes are recognized but outside the current three-family association experiment. Proposed definitions absent from the manifest are not registered. Run `python scripts/vocabulary.py` to inspect the inventory or supply family and exact definition path to check membership. Membership is not authoring coverage, perspective-key mapping or validation of question semantics. The snapshot does not claim automatic freshness; refresh explicitly against the owning repository. No external Python dependency.

## DS-04 — Support Notes retirement direction
Agreed direction: remove Support Notes from the active authoring vocabulary. Their discovery-stage responsibilities are absorbed by the independent outputs of Semantic Pressure, Work Semantics Modeling and System Realizations Modeling. Those outputs remain optional documentary sources, not Docs Standard artifacts. Do not generate new Support Notes. Preserve the pinned manifest inventory as evidence of the current upstream standard until the owning repository explicitly retires the family; do not silently alter the historical snapshot or delete existing notes. Review upstream retirement separately, including references and migration implications.

## DS-04.4 — Deterministic inventory validation
Validate the snapshot on every load: family membership, unique definition paths and document types, complete document coverage, nonempty root question identifiers/text and syntactically valid source hashes. Reject malformed snapshots before authoring. This checks internal integrity, not authenticity of hashes or semantic adequacy. Historical association registration remains permissive; authoring preparation requires a registered document type. No external dependency.
