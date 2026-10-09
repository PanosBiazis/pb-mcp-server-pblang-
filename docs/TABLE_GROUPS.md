# Exact composite-key table groups (offline 0.21.0)

Both PBLang tools accept a literal `pblang.sheet-document.v1` document, required
`key_columns`, and optional boolean `header` (default false). Columns are unique,
zero-based, in range, and kept in the caller's order. No sorting is implicit.

For cells `[["City","Category"],["Athens","A"],["Athens","B"],["Athens","A"]]`,
use `key_columns:[0,1],header:true`:

- `data_table_duplicate_groups` returns `groups:[{rows:[1,3],count:2}]`. Only groups
  with at least two members are returned, including the first occurrence. No key
  values or headers are returned. Source row coordinates can still be private.
- `data_table_group_counts` returns all groups as literal keys and integer counts:
  `[{key:["Athens","A"],count:2},{key:["Athens","B"],count:1}]`.
  The returned keys intentionally contain caller data; unrelated cells are omitted.

Group order is first appearance; duplicate member rows are in source order.
`rows_checked`, `distinct_key_count`, `returned_group_count`,
`duplicate_group_count`, `duplicate_rows` (occurrences after the first), and
`rows_in_duplicate_groups` (all repeated-group members) are complete. There is no
silent clipping. A header-only table yields no groups. Counts support all32 distinct
rows because their structured output consumes no extra table row for a heading.

Matching is exact string-tuple equality: empty strings, spaces, case, composed and
decomposed Unicode, numeric-looking strings, and formula text remain distinct.
Keys are encoded as JSON arrays internally; delimiter-containing components do not
collide. This adapter reuses `Sheet.validate`. Existing single-column grouping
and whole-row quality APIs do not provide this composite contract. The retained
`dataframe.group_by` delimiter representation is not used or changed here.

Bounds inherit the literal Sheet contract:1–32 rows,1–8 columns, rectangular
strings only,256 UTF8 bytes per cell,8192 total cell bytes, no NUL. Empty cells are
valid; missing/null cells are not. `key_columns` contains1–8 distinct integer
indices and cannot exceed the actual column count. Closed arguments and results
are capped at65536 serialized UTF8 bytes after admission/construction; the result
ceiling is not a physical RAM measurement. Repeated or out-of-range columns,
booleans, fractions, unknown fields and invalid documents fail with fixed errors.

Full-MCP schema refusals use -32602 with `Invalid table grouping arguments` in the
message; implementation refusals use the existing tool-error path. Offline tool
errors return `isError:true` and `Invalid or unsupported tool input`. Errors do
not echo private argument names or values. Success declares `safe_to_log:false`,
`contains_headers:false`, and `contains_cell_text:false` for duplicate reports or
`true` for counts. No I/O, model, storage, normalization, automatic collection,
formula execution or deletion is performed. Flags do not cause physical deletion.
Both tools follow existing stateless public `tools.read` routing.

Native tests verify direct/full/offline parity, exact identity, detached metadata,
header behavior and policy. Real-protocol tests use an independent Python tuple
oracle solely for testing, plus source-hidden package and prior76-descriptor
parity checks. The production implementation is PBLang; existing Python guard and
build/test boundaries remain. Source delivery, candidate qualification, installed
acceptance and already-open client refresh are separate claims.
