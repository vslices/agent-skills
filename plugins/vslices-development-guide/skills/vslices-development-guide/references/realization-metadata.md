# Realization metadata 1.0.0 (preview)

Shared development contract for Spaces, Features and Capabilities. Work with the available specification, recovered document or direct sources. The companion records actual correspondences; it is not a second knowledge model or a semantic proof.

## Files and identities

- For each affected realization file, create or update its sibling `<filename>.meta.json` (e.g. `RequestedUnits.cs.meta.json`), UTF-8 JSON. One Space per file except inseparable variants; one Feature per file including nested Request/Response/Algebra. A capability contract and provider may live in different files; one provider may realize multiple capabilities. Do not split a file merely to create one correspondence per symbol.
- Each companion is a closed object: `schemaVersion: "1.0.0"`, `codeSha256` (lower-case SHA-256 of the exact file bytes), `correspondences` (nonempty array). Each correspondence has `target` with fully qualified `symbol` and optional `member` (signature when overloaded), `sources` array, nonempty `interpretation`; optional `decision`. Cover semantically relevant obligations and choices, not one entry per line.
- Use the actual code names. Move/rename companion together with the source and review symbol selectors. Do not infer identity from a hash. Do not overwrite unrelated correspondences, and do not merely refresh digests to make the validator green. Review meaning and behavior first.
- Documentary scope is configured externally (registry/root supplied to Knowledge Reader). Bind each reference to the actual scope; never select between multiple scopes by equal IDs. Do not put absolute machine paths into the companion.

## Sources

**Document:** object with `kind: "document"`, `artifactId`, `fragmentId`, integer `revision`, `digest` (artifact bytes returned by KR), optional `grid` with `contextId`, `elementId`, `interpretationId`, optional `pointer` (RFC 6901 relative to recovered fragment) and `fragmentSha256` (canonical JSON digest of the fragment). Obtain the IDs/digests from actual KR results or the supplied recovered package. Do not assign new IDs to existing documents. Identity is scope + artifactId + fragmentId; revision/digest are observations.

Use `get-grid ARTIFACT FRAGMENT` for declared grids and `get-fragment ARTIFACT FRAGMENT` for other fragments. Preserve interpretation and state/effect; cite additional annexes independently. Use the exact recovered record when choosing a pointer, not a guessed array index. The grid contains source SRM revision/digest; do not require access to original model. Use the observed snapshot guard for related queries and record limitations. A new document revision may leave the selected fragment unchanged while changing context.

**Direct:** `kind: "direct"`, `locator` (actual relative source path or other available reference), exact `text` passage, optional `digest` of source bytes. Preserve direct provenance when later adding a documentary citation. A local technical decision without an external source may have `sources: []` only with an explicit `decision`; do not disguise an unknown domain rule as a technical choice. If the evidence is unavailable, record a limitation/feedback finding rather than inventing a citation.

Calculate hashes with Python's standard library, not guessed strings. Byte digest: `hashlib.sha256(Path(path).read_bytes()).hexdigest()`. Fragment digest: `hashlib.sha256(json.dumps(fragment, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest()`. No semantic equivalence follows from equal or unequal digests.

## Feedback report

Produce a separate `development-feedback.json` per realization increment (or an explicitly supplied path). Root: `schemaVersion: "1.0.0"`, `findings` array; empty when no findings. Every finding contains:

- `id` unique within the report (not a documentary artifact ID), `kind`, `target` (relative code `path`, qualified `symbol`, optional `member`), `claim` (available observation or precise question), `sources` array using the source objects above, `interpretation`, `disposition`, optional `decision` and `search`.
- Kinds: `knowledge-not-located` (available evidence outside the documentation recovered), `vacancy` (unresolved question/obligation), `inconsistency` (preserve conflicting evidence), `realization-decision` (implementation decision, not a statement that the model prescribed it).
- Disposition: `document` only for available, sourced knowledge; `investigate` for unknowns and unresolved contradictions; `review` when authority must reconcile evidence. Vacancy/conflict are not established facts. A source-free realization decision requires an explicit decision. A vacancy may have no sources if its question/observation and limits are explicit.
- Search object: `status` one of `not-searched`, `not-located`, `located`, `incomplete`, `unavailable`. Include the actual `scope` (configured relative label/path), `query`, `method`, `snapshot`, `completeDeclared`, `diagnostics`, `total` when observed; optional `filters`, `reason`. For located/not-located provide the actual scope, query/method, snapshot, completeDeclared and diagnostics. Preserve total if observed; not-located with candidates (or an exact lookup with no total) requires a reason explaining the observed result or rejection. Where diagnostics limit coverage, mark incomplete. When no search ran, record not-searched rather than a fake result. A knowledge-not-located finding requires direct/documentary evidence and one of not-located, incomplete, unavailable, not-searched. A lexical miss is not proof of global absence, nor is a declared complete scope a guarantee of semantic search coverage.

Deliver report to consumer/authority. Do not automatically write or modify Docs Standard from development. A separate authorized documentary action can cite the exact report object and original evidence; if more knowledge is required, route to discovery/modeling. After documentary materialization, retrieve via KR and add the new reference while retaining relevant previous sources. Preserve the original report revision where it has been cited.

## Validate observations

Locate the installed resource in `vslices-development-guide/scripts/realization_metadata.py` and the actual Knowledge Reader `scripts/reader.py` using their available skill locations, or the equivalent paths in an agent-skills checkout. This guide is the resource owner, not a required workflow stage. Both the guide resources and Knowledge Reader are explicit distribution dependencies; actual installation is separate from invocation. Python standard library only.

Supply real, explicit roots and relative affected files. For example (replace shell placeholders with observed paths):

```sh
python "$METADATA_VALIDATOR" --code-root "$CODE_ROOT" \
  --file 'Module.Spaces/RequestedUnits.cs' \
  --feedback "$FEEDBACK" --direct-root "$SOURCE_ROOT" \
  --reader "$KR_READER" --registry "$REGISTRY" --root "$DOC_ROOT" --complete
```

Repeat --file/--feedback as needed. Use --complete only for the scope actually declared complete. For direct-source-only work omit the reader/registry/root arguments together; no artificial registry is necessary. If documented references cannot be rechecked, the result reports unverified rather than pretending they are missing. Default native mode reads canonical bytes strictly; auto/cached follow KR cache rules. The validator does not author documents or companions.

Run before and after a change when resources exist. Exit 0 `unchanged-observed`, exit 1 `invalid` (association/shape), exit 2 `review-required` (changes, incomplete, references unverified, unsupported selectors). Interpret diagnostics as evidence, not an unconditional blocking policy. Textual C# declaration matching has a limited file-scoped namespace subset; member/overload resolution and compilation require additional checks. Search observation shape is verified, not historical replay or semantic exhaustiveness. Compile, execute the relevant Modeling Laws/behavior/provider tests and record their separate results. No diagnostic automatically proves semantic consistency, completeness or guarantee compliance.

If a resource or scope cannot be located, report the limitation with any directly supported correspondences and feedback. Do not recreate another document reader or validator, nor invent IDs or add metadata to unrelated files.
