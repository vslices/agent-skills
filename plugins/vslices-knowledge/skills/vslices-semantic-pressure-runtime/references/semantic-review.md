# Semantic review

Use the diagnostic as a read-only projection of the same context, not a second source of truth. Review requests are candidates, not findings.

## Procedure

1. Bind the review to contextId, revision, request ID and subject IDs. Retrieve original evidence and history when projections are insufficient.
2. Examine each requested dimension independently. Record verdict (supported, contradicted, insufficient-evidence, not-applicable), rationale, evidence IDs and unresolved limits. Never infer supported from absence of detected errors.
3. Distinguish an actual contradiction from missing evidence, different scopes, historical changes or alternative proposals.
4. Propose changes through existing question, answer, summary and consequence operations. Do not change answer state or declare sufficiency merely because a review suggests it. Preserve existing approval rules.
5. Revalidate after authorized changes. Reconsider findings bound to older revisions before reuse.

## Coherence

- Compare question intention with answer content and declared sufficiency.
- Compare accepted claims under equivalent scope and conditions, including cross-topic claims. Pending or rejected alternatives are not accepted facts.
- Check summary claims against current answers, citations and history; identify unsupported additions and obsolete claims.
- Check consequence proposal against origin answers, affected topics and dependencies. Approval alone is not proof of semantic justification.

## Cohesion

- Examine whether a topic contributes to the confirmed orientation and whether its questions and subtopics have a meaningful reason to belong together.
- Distinguish missing grouping justification from contradiction. Lateral exploration can be relevant; do not enforce a rigid taxonomy.
- Examine whether the scope of a consequence is justified, not merely referenced.

## Continuity

- Revisit unanswered, partial and historically deferred questions using later and distributed accepted knowledge. Search beyond literal references and wording.
- Classify candidates as sufficiently resolved, partially resolved, deliberately deferred, potentially contradicted or insufficient evidence. Propose consolidation with citations and seek the required approval.
- Examine obsolete accepted positions, empty or stale summaries and preserved reasons for revisions.
- Do not require every question to be answered for closure. Pending alternatives are not necessarily pending work.

## Scope and timing

After material changes use `python scripts/diagnose_context.py CURRENT.json --previous PRIOR.json --scope incremental --projection operational`. The report includes changed/affected/candidate IDs, structural selection reasons, pending dimensions and executable `get` arguments for selective evidence retrieval. Its explicit reference and containment edges are not exhaustive semantic dependencies. If no reliable prior snapshot is available, evidence is insufficient or orientation changed, the report declares the limitation and uses full scope. Before closure use `--scope full` and reconcile accessible original interactions; disclose missing evidence. Compact reports omit evidence retrieval commands; operational and full reports include them. Full projection expands candidate subjects but does not change the selected diagnostic scope.

Incremental comparison cannot encounter a deleted prior entity through the supported mutation contract: `validate(current, previous)` requires every prior ID to remain in the current index. Relationship changes remain visible through the union of old and new edges.

Use `validate_context.py FILE --schema` when jsonschema is available to verify complete structural conformance. Without it report only runtime invariants verified. Do not treat a successful structural check as semantic truth.

## Example

A deferred tenant-transfer question may become answerable from later accepted answers about consent and governance. Retrieve those answers, examine whether together they cover the original question, and propose a cited consolidation. Do not silently accept it or treat unrelated pending alternatives as blockers.
