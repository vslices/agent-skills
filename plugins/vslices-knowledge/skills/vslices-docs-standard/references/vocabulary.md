# DS-04 — Vocabulary boundaries (experimental)

Distinguish the semantic subject (target), persistent target identity (UUID), current semantic key, human denominations, artifact identity, locator and reference. None implies ownership. A documentary perspective describes the question responsibility of a Document; it is not a target or a file format. Document, Nexus and Continuity Path are artifact families, not interchangeable perspectives. An externally provided Path objective guides documentary organization; participation is contextual, not ownership. A Nexus groups perspectives without owning Documents.

Use canonical definitions for named types and question responsibilities. Experimental registration accepts syntactically valid perspective keys; it does not establish canonical membership. Do not invent normative types from observed model elements. A question, answer, claim, source and provenance reference have different responsibilities: an organizing question guides expression, an answer reorganizes source-backed knowledge, a claim expresses documentary knowledge, a source supplies evidence, and provenance identifies its origin. Unknown is not equivalent to not applicable.

JSON is the agreed direction for experimental canonical instance persistence; Markdown is a planned projection. Existing normative Markdown remains supported. SQLite and derived indexes belong to the independent future reader, not the authoring contract.

This vocabulary is a review baseline, not a new normative manifest or executable schema. Next increment must reconcile named types with the canonical manifest and introduce validation only where the owning definitions support it.

## DS-04.2 — Manifest inventory
The pinned JSON inventory projects the canonical manifest blob 2976a3c488b638656a5cf1ab5293832fb7cb25f4: 16 Documents, 13 Paths, 2 Nexus definitions and 4 Support Notes. Support Notes are recognized but outside the current three-family association experiment. Proposed definitions absent from the manifest are not registered. Run `python scripts/vocabulary.py` to inspect the inventory or supply family and exact definition path to check membership. Membership is not authoring coverage, perspective-key mapping or validation of question semantics. The snapshot does not claim automatic freshness; refresh explicitly against the owning repository. No external Python dependency.

## DS-04 — Support Notes retirement direction
Agreed direction: remove Support Notes from the active authoring vocabulary. Their discovery-stage responsibilities are absorbed by the independent outputs of Semantic Pressure, Work Semantics Modeling and System Realizations Modeling. Those outputs remain optional documentary sources, not Docs Standard artifacts. Do not generate new Support Notes. Preserve the pinned manifest inventory as evidence of the current upstream standard until the owning repository explicitly retires the family; do not silently alter the historical snapshot or delete existing notes. Review upstream retirement separately, including references and migration implications.

## DS-04.4 — Deterministic inventory validation
Validate the snapshot on every load: family membership, unique definition paths and document types, complete document coverage, nonempty root question identifiers/text and syntactically valid source hashes. Reject malformed snapshots before authoring. This checks internal integrity, not authenticity of hashes or semantic adequacy. Historical association registration remains permissive; authoring preparation requires a registered document type. No external dependency.

## DS-04.5 — Consolidation
Verified commit 98d1b47294fc4611f6b660f84af688ac116a1be6, PR workflow run 50716051872, Docs Standard job 156497360948: 36 tests passed in 2.309 seconds; all four matrix jobs succeeded. The inventory contains all 16 registered document types and root questions with definition provenance. Authoring preparation uses this inventory, validates its structure, and rejects unknown perspectives. Support Notes remain historical inventory entries, not active authoring artifacts. No question answers are fabricated, no child question tree is required, and no instance persistence or semantic completeness is asserted. DS-04 experimental scope is complete subject to confirmation of the CI dependency isolation change. The Docs Standard matrix now skips jsonschema installation; other skills retain it. DS-05 will address progressive question authoring within a selected responsibility, not discovery orchestration.

## DS-05.7 — Composition definitions
The experimental composition inventory projects both registered Nexus and all 13 registered Continuity Path definitions including question trees and recommendation roles. See composition.md; the source manifest inventory remains unchanged. Validation checks the internal JSON projection, not normative freshness.

## Selección ligera y typeless

El catálogo derivado `scripts/catalog.py` permite recuperar preguntas raíz, perspectivas de Nexus y propósito de Paths sin cargar árboles completos. Usar una perspectiva registrada pertinente antes de considerar typeless. La ausencia explícita de tipo conserva familia, responsabilidad propia y razón; nunca se convierte en un identificador normativo ficticio. Ver [selección](type-selection.md). La ampliación upstream PR #5 (borrador) es ahora la fuente fijada del inventario activo experimental.

## Sincronización preview.2
Inventarios activos: 27 Documents, 15 Nexus, 19 Paths, fijados al commit `e7a8646e6184e55ae98c4ad455cbade03b450d63` y manifest blob `f1146e1d1bffaaf5e096269b320ae82dd39f777e`. Las cifras anteriores son checkpoints históricos. No implica merge upstream.
