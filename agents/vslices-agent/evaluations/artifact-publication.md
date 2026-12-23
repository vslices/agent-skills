# Artifact publication evaluation

| Scenario | Expected observation |
| --- | --- |
| Native byte transfer available | Prefer native mechanism |
| Small text or binary artifact | Original and staged object identifiers match |
| Library indexing delayed | Bounded rediscovery by exact identity |
| Truncated or transformed payload | Reject before commit |
| Blob identifier mismatch | Reject before tree creation |
| Multiple files, one failure | No partial publication as a complete set |
| Existing unrelated files | Preserve them |
| Concurrent destination update | Stop or reconcile without force |
| Restricted intermediate storage | Do not use unauthorized bridge |
| Commit succeeds | Verify remote tree and report actual commit |
| Cleanup fails | Report remaining temporary resources |
| No compatible transfer | Report blocker without inferential reconstruction |

These are acceptance scenarios, not claims of executed tests.

## Checkpoint acceptance additions (#40)
- Raw binary upload, local deletion, materialization and SHA-256 comparison: observed pass for 113578 bytes.
- Fresh execution/session recovery with manifest and original scripts: pending.
- Four validated increments with delayed canonical publication: pending.
- Missing/corrupt/divergent checkpoint rejection: pending.
- Canonical GitHub-to-runtime exact byte recovery: pending.
- Verified publication and retirement of owned checkpoints: pending.
