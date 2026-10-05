# Offline MCP catalog snapshot review

`src/catalog_snapshot.sapp` reviews a caller-supplied, complete sequence of MCP
`tools/list` request/response objects. It detects missing or mismatched pages,
duplicate names, and missing required tools before a caller treats a catalog as
complete. It connects to no server and calls no tool.

This is a strict supported subset of the
[MCP 2025-06-18 schema](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/schema/2025-06-18/schema.ts),
not a universal MCP validator or a connector runtime. The public offline wrapper
is named `mcp_catalog_snapshot_review`; source integration does not establish that
an existing installed process has refreshed its catalog.

## PBLang API

```text
Snapshot.review({
  protocol_version: "2025-06-18",
  pages: [{request: {...}, response: {...}}, ...],
  required_tools: ["search", "read"]  // optional, defaults to []
})
Snapshot.limits()
```

The module has no imports. Inputs are already-decoded PBLang JSON-shaped values;
it does not parse raw JSON, read configuration, discover credentials, generate
commands, authenticate, open URLs, or execute schemas/tools. Raw-wire decoding
and duplicate JSON-key detection belong to the caller's transport boundary.
Calling `review` does not establish a remote session or grant capabilities.

Each request has exactly `jsonrpc: "2.0"`, `id`, `method: "tools/list"`, and
optionally `params`. Each response has exactly `jsonrpc: "2.0"`, its matching
`id`, and a successful `result`. Error responses, notifications, other methods,
and unknown envelope fields are unsupported and rejected.

`params` supports only optional `cursor` and `_meta`; `result` requires a `tools`
array and supports optional `nextCursor` and `_meta`. Metadata values must be
objects and are included in the structural/data budgets but never returned.

- The first request must omit `cursor` entirely.
- Every later request must have a cursor exactly equal to the preceding
  `nextCursor`. Cursors are opaque strings: empty, Unicode, leading zeros,
  whitespace, and escaped controls are not normalized or numerically parsed.
- Continuation tokens cannot repeat within the transcript. A page cannot follow
  a terminal response, and the final response must omit `nextCursor`.
- A present empty-string final cursor means incomplete. A null cursor is invalid.
- Request IDs are unique across the transcript and correlated by value **and
  type**: numeric `1` and string `"1"` are distinct. Numeric IDs are finite safe
  integers; positive and negative zero identify the same numeric ID. String IDs
  may be empty, but C0/DEL controls are unsupported.

Tool descriptors require `name` and `inputSchema`. Supported optional fields are
`title`, `description`, `outputSchema`, `annotations`, and `_meta`. Names are
nonempty strings without C0/DEL controls. Case, Unicode, dots, spaces, and hyphens
are preserved; no lowercase-only naming convention is imposed. Duplicate names
within or across pages fail, even when the two descriptors look identical.

`inputSchema` and optional `outputSchema` must be objects with `type: "object"`.
Their remaining bounded JSON content is **opaque metadata**: the reviewer does
not validate JSON Schema semantics, resolve references, check arguments against
schemas, or fetch any referenced resource. Title and description must be strings.
Annotations support optional string `title` and boolean `readOnlyHint`,
`destructiveHint`, `idempotentHint`, and `openWorldHint` only. Unknown descriptor
or annotation fields are rejected. Hints are never treated as permissions or
verified facts.

## Bounds and failure behavior

| Budget | Fixed maximum |
| --- | ---: |
| Pages | 16, with at least one page |
| Total tools across all pages | 256 |
| Required names | 128, unique |
| Tool/required name | 128 UTF-8 bytes, nonempty |
| String request/response ID | 128 UTF-8 bytes |
| Each opaque cursor | 1,024 UTF-8 bytes |
| Structural depth | 32, root at depth zero |
| Visited values | 16,384 |
| Cumulative array elements plus map properties | 8,192 |
| Cumulative UTF-8 bytes of all strings and map keys | 262,144 |

These are reviewer budgets, not MCP-wide protocol limits. The public schema's
`maxLength` cannot express UTF-8 byte limits; non-ASCII strings therefore face
the stricter runtime byte budget. All strings/keys and nested schema/metadata
content count, including content omitted from output. Repeated aliases count
on every traversal. Cycles terminate through depth/node budgets. The entry
budget normally binds before the more generous node budget.

The complete graph is bounded and validated before names are projected. Array
and map sizes are checked before traversal/key enumeration. Before UTF-8
conversion, scalar length bounds the input string against the remaining budget;
the subsequent exact byte check admits or rejects it. The temporary conversion
may contain up to four bytes per admitted scalar. These are logical data and
work bounds, not exact RSS, secure erasure, transport allocation, or wall-clock
guarantees. A transport must independently bound frames before JSON decoding.

Malformed, incomplete, over-budget, or unsupported input throws only
`catalog snapshot: invalid or unsupported transcript`. There is no partial
result. Missing required tools is a normal result with `compatible: false`;
it does not turn an incomplete transcript into an accepted one. Required names
are exact case-sensitive matches, not fuzzy ranking or capability negotiation.

## Output and privacy

The fixed result format is `pb_mcp.catalog_snapshot.v1`. It contains:

- `complete`, `compatible`, `protocol_version`, `page_count`, and `tool_count`;
- `tool_names` in page/discovery order;
- `required_count`, `present_required`, and `missing_required` in requested order;
- `provenance: "caller-supplied-unverified"`, `safe_to_log: false`, and
  `metadata_only: true`;
- `external_calls`, `authentication_performed`, `tools_executed`, and
  `schemas_evaluated`, all false.

Output contains no IDs, cursors, descriptions, schemas, annotations, or metadata
payloads. It is detached from caller containers. Tool/required names themselves
may identify private integrations, so callers must not infer that the result is
safe to log or send elsewhere. Successful review proves only consistency of
the supplied bounded transcript, not its authenticity, freshness, provenance,
remote completeness, tool safety, account access, or actual availability.

At most 256 tool names and 128 required-name results are returned (up to 49,152
UTF-8 bytes of name content plus fixed fields and JSON overhead). Descriptions
and returned names remain untrusted data, never instructions.

## Example and focused checks

`examples/catalog_snapshot.sapp` uses two synthetic pages and prints a small
summary. `tests/semantics/pb_mcp_catalog_snapshot_test.sapp` covers correlation,
opaque and empty cursors, completion, duplicates, required coverage, Unicode
byte limits, safe integers/non-finite rejection, aliases/cycles, depth/aggregate
limits, optional metadata/schema shapes, and absence of payload projection.

The separate wrapper contract test exercises actual local `tools/list` output,
including this tool's nested descriptor, without opening a remote connection.
Tests use synthetic metadata only. No corporate files, provider accounts, or
credentials are fixtures. Local checks and installed-profile acceptance must be
reported separately; this document makes no hosted-CI or performance claim.

## Comparing two complete snapshots

`src/catalog_changes.sapp` composes the snapshot reviewer for an offline before/after
comparison. Its API is:

```text
Changes.review({before: snapshot_review_args, after: snapshot_review_args})
Changes.limits()
```

Both keys are required and no other outer keys are accepted. Each side uses the
existing `Snapshot.review` input contract, including its own optional
`required_tools`. Both complete graphs must pass validation before descriptors
are compared; a projected `tool_names` result is not a substitute for a transcript.
A malformed second snapshot never produces a partial comparison of the first.
Failure throws `catalog changes: invalid or unsupported snapshots` without payloads.

Tools are matched by exact names. Added, changed and unchanged tools follow the
`after` discovery order; removed tools follow the `before` discovery order.
Changing pagination, request IDs, cursors, tool order or request/response metadata
alone does not change a tool descriptor. A rename is reported as removal plus
addition, without guessing identity.

Matched descriptors are compared only at these fixed top-level fields, in order:
`inputSchema`, `outputSchema`, `title`, `description`, `annotations`, `_meta`.
A change reports the field label, never its old/new values or nested property
paths. Missing fields differ from present fields, including explicit nested JSON
null. Map insertion order is irrelevant; array order is significant; scalar JSON
kinds are distinct. PBLang has one numeric kind, so `1` and `1.0` are the same
number and positive/negative zero compare equal.

This is **structural comparison**, not JSON Schema semantic compatibility.
Reordering a schema `required` or `enum` array is reported as a structural change
without claiming that accepted arguments changed. A description-only change is
reported without calling it breaking. Annotation changes remain unverified hints,
never permission grants. No references, commands, URLs or schemas are executed.

The `pb_mcp.catalog_changes.v1` result contains:

- `before` and `after`: `page_count`, `tool_count`, `required_count`,
  `present_required`, `missing_required`;
- `added` and `removed` name arrays, `unchanged` names, and
  `changed: [{name, fields: [fixed_field_labels]}]`;
- `changes_detected`, true only for descriptor additions, removals or changes;
- `compatibility: "not_evaluated"`, `provenance: "caller-supplied-unverified"`,
  `safe_to_log: false`, `metadata_only: true`;
- `external_calls`, `authentication_performed`, `tools_executed`,
  `schemas_evaluated`, `authorization_granted`, all false.

Required coverage is reported separately for each side's declared requirements.
It does not imply the two requirement lists were identical or that either catalog
is operationally compatible, trusted, fresh or authorized. Changing only those
requirements can change coverage while `changes_detected` remains false.
Names may be private even though schemas, descriptions, cursors, IDs and metadata
values are excluded. Results are detached and input containers are not mutated.

Each side has the existing full reviewer budget, independently. Across two sides
this allows at most 32 pages, 512 tools, 256 required names, 32,768 visited values,
16,384 entries and 524,288 UTF-8 string/key bytes, with depth 32 per side. Aliases
count on every validation traversal. The comparison has an explicit depth-32
guard and only visits fields of admitted descriptors. Output has at most 512
classification names and 256 required-coverage names (98,304 UTF-8 name bytes),
plus bounded fixed fields, labels and JSON overhead. The existing offline final
response cap still applies. These are logical bounds, not peak RSS or latency
measurements; the caller's transport must bound input before decoding.

The local structural comparator checks kinds before values and compares maps by
keys, arrays by positions and primitives directly. JSON keys such as `__eq__` and
`__ne__` remain data. It deliberately avoids the general JSON equality helper's
mixed-kind composite operator fallback. Callable/native non-JSON metadata is
rejected by snapshot admission rather than invoked. Such callbacks can appear in
direct PBLang values; raw JSON cannot carry a function. The wire case still
treats operator-looking JSON keys as ordinary metadata.

`examples/catalog_changes.sapp` prints synthetic summary counts. The focused
`tests/semantics/pb_mcp_catalog_changes_test.sapp` checks field classification,
per-side coverage, reorder/pagination invariance, nested kind distinctions,
operator-looking metadata, callbacks remaining inert, cycles, aliasing,
independent budgets, Unicode, privacy and input/output ownership. Public wrapper
and installed-profile verification are separate integration evidence.

### Decoded numeric values

Comparison operates on admitted runtime values, not the original JSON number
spelling or arbitrary-precision decimals. The guarded offline transport now uses
the corrected PBLang JSON facade, preserving the distinction between
`9007199254740991.0` and `9007199254740990.0`. Direct callers of the unchanged
retained `json_parse` builtin can still lose that distinction before this module
runs. Values already collapsed by a different decoder cannot be recovered by
catalog review. Ordinary binary64 rounding remains part of the numeric contract.
Use strings for exact identifiers/decimal metadata when the producer's schema
permits them. This module does not repair or certify the general JSON decoder.
