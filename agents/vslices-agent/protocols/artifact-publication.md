# Integral artifact publication

Apply when publishing artifacts generated or validated by executable mechanisms. Preserve the exact validated bytes. Distinguish generation, validation, transfer, staging, commit and remote verification. Publication requires established authority over the destination.

Freeze the intended files and destination paths; record byte lengths, SHA-256 and any destination-specific object identifiers computed from original bytes. Prefer native byte-preserving transfer. If unavailable, use a deterministic bridge with reversible encoding; inference may author transfer instructions but must not reproduce payloads. Treat intermediate storage as a separate permission and confidentiality boundary. Do not transfer secrets or restricted data to unauthorized surfaces.

Verify transferred objects against the original manifest before attaching them to a destination tree or publishing a commit. Reject mismatches, truncation, ambiguous paths and missing files. Preserve unrelated destination content and detect concurrent changes. After publication, verify destination paths and object identities against the manifest; where possible retrieve original bytes and compare SHA-256. Do not claim publication from staging alone. If verification fails, report the actual state and avoid destructive rollback without authority.

Use isolated temporary resources, bounded retries and cleanup of only resources created for this operation. Report mechanism, destination, evidence, remaining limitations and cleanup status. If no deterministic bridge is available, report the blocker rather than silently reconstructing validated artifacts. This protocol does not require changing model or effort.
