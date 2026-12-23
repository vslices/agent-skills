# Resource recovery protocol

Availability, activation, materialization and operability are distinct. At contextual activation, read the contract and attempt to materialize the complete skill resource tree (not necessarily into inference context). Check expected files and required runtime dependencies. Discovery alone must not activate skills.

If native materialization is insufficient, report the observed limitation and recover original resources through an authorized deterministic mechanism. Resolve the installed skill identity, version and source revision using trusted metadata. Prefer an exact revision; a version alone is insufficient when multiple revisions share it. Never silently substitute a different revision or version. If equivalence cannot be established, report the uncertainty and do not execute the candidate as the installed skill.

Reuse a verified compatible local package if present. Otherwise retrieve a trusted distribution, verify provenance and checksums, safely extract into an isolated writable directory, and verify completeness against the distribution inventory and skill contract. Do not overwrite native installation, reconstruct scripts through inference, execute untrusted resources, or bypass permissions. Check required dependencies and perform a minimal relevant execution when applicable. A successful download is not proof of operability.

Resume authorized work only after the required checks succeed. Report native failure, recovery mechanism, source revision, observed checks and remaining limitations. If recovery fails, delimit affected work and continue independent contributions where possible. Do not require a model or reasoning effort change. Recovery does not grant authority or imply native installation.
