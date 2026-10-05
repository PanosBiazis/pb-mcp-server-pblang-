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
