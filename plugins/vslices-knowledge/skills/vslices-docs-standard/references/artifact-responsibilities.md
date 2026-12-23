# Artifact responsibilities — preview.2 design agreement

Status: agreed design direction for the skill experiment; not a migration of the normative Docs Standard or an executable instance schema.

## Responsibilities
- Document: explain a concrete target from a specific documentary perspective. Refine organizing questions using the existing source material within that responsibility.
- Nexus: group documentary perspectives and questions about the same target, referencing independent Documents. No root question or document type is required for the Nexus itself; the registered Nexus types have no mandatory questions. Composition questions must not duplicate Document responsibilities. Existing named Nexus definitions may guide composition without restricting it. Grouping all available relevant knowledge does not claim exhaustive knowledge.
- Continuity Path: organize the existing knowledge about the contexts in which a target participates, according to an externally provided continuity objective. Select and refine organizing questions, targets and supported connections progressively. Represent the response through evidence-backed graph points, connections and references to Documents or Nexus, not a Document-style free-text answer. The objective guides documentary organization; historical question trees are guidance, not a closed universe.

## Independence
A Path is an orienter, not an owner or possessor of referenced artifacts. A Nexus groups without acquiring lifecycle authority. A Document explains its target independently of any Path or Nexus. No mandatory hierarchy or one-to-one cardinality.
- Different Paths may reference the same target with different Documents, or reuse the same Document or Nexus.
- A question may reference multiple relevant artifacts; reuse existing knowledge before creating new artifacts.
- Removing a Path or Nexus must not cascade deletion to referenced artifacts. Removing an independently managed artifact requires explicit handling of incoming references; do not leave silent dangling references.
- Changes to a Document may identify multiple review candidates but do not imply automatic changes to all referencing artifacts.
- Do not duplicate documentary knowledge merely to place it in a different traversal. Distinguish semantic target, artifact identity, locator, reference and ownership.

## Example
A domain-context Path asks where payment authorization exists and references its Context Document. A different Path asks how the same authorization is realized and references its Realization Document. Both may also reference a shared Behavior Document. A Nexus for payment authorization groups these perspectives. Removing either Path leaves all referenced knowledge intact.

## Planned coverage and compatibility
Historical canonical manifest observed at tree 30da05850b51a99cbfc27ebc2ff428ba8edb0638 registered 16 Documents, 13 Paths and 2 named Nexus definitions. Preview.2 now pins upstream draft PR #5 (27 Documents, 19 Paths and 15 Nexus), without claiming promotion to main. Preserve historical question graphs and composition guidance. Autonomously managed questions and explicitly typeless instances of all three families are experimental changes requiring reconciliation with canonical vocabulary and Tooling before normative promotion. See composition.md for authoring and persistence.md for the experimental JSON instance contract; no lowering, migration or normative conformance is asserted.

Use modeling outputs and other sources to reorganize existing knowledge for all three artifact families; see model-inputs.md. Preserve provenance and source independence.

Prefer a relevant named type; an explicit typeless instance preserves its family and establishes a concrete instance-specific responsibility and reason, not a general-purpose container. See [type selection](type-selection.md).
