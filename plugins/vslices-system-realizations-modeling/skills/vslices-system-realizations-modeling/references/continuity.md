# Cross-model continuity — iteration zero

Use scripts/continuity.py WORK.json SYSTEM.json LINKS.json after validating each context with its own context.py validate command.

LINKS.json contains workContextId, systemContextId and links. Each link has id, featureId, workFlowId, optional profileIds and justification. IDs refer to elements in the respective context, not interpretations. Example:

```json
{"workContextId":"work","systemContextId":"system","links":[{"id":"link-1","featureId":"register","workFlowId":"evaluate","profileIds":["evaluator"],"justification":"Records the result of technical evaluation"}]}
```

An empty links array is valid. Do not infer correspondence from names. The experimental predicate executes is recognized from profile to workFlow; other predicates are not declared invalid. Missing execution evidence is a warning, not proof of contradiction.

The report includes context revisions and findings with code, severity, linkId and detail. Errors indicate explicit broken references or absent rationale. Warnings indicate unsettled knowledge. Review findings request semantic evaluation of coverage, responsibilities and rationale against evidence. No finding certifies semantic truth. Exit 1 for errors, 0 otherwise; malformed inputs fail separately.

This read-only prototype does not persist or revise links, validate complete context schemas, infer coverage, authenticate evidence or require all features to have organizational counterparts. Treat the link format and predicate as experimental CLI contracts, not canonical domain definitions.
