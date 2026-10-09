# Bounded literal table review (offline 0.20.0)

Two executable PBLang tools reuse `sheet_document`, `table_quality` and
`table_row_selection` unchanged. They assist callers with explicit literal data;
they do not infer types, parse CSV, correct cells or evaluate spreadsheet formulas.

Supply `document: {"format":"pblang.sheet-document.v1","cells":[["Name","Value"],[" Alice ",""],[" Alice ",""]]}`.
Both tools accept optional boolean `header` (default false).

- `data_table_quality`: returns complete counts and zero-based coordinates for
  trimmed-empty cells, cells with surrounding whitespace, and exact duplicate
  rows. `duplicate_of` points to the first matching data row. With `header:true`,
  row0 is excluded; a header-only table yields zero inspected rows. No cell text
  or header labels are returned. Whitespace follows the shared `str_trim` semantics.
- `data_table_select_rows`: additionally requires `indices`, a nonempty, strictly
  increasing array of unique in-range integers. Returns a detached document in
  source order, copied source indices, source row count and selected data count.
  With `header:true`, row0 is copied once and cannot appear in indices. For the
  example, indices `[2]` return the header plus the third source row. Without a
  header, index0 is an ordinary selectable row. No silent clipping or reordering.

The closed document has exactly `format` and `cells`. Bounds:1–32 rows,1–8 columns,
rectangular shape, strings only,256 UTF8 bytes per cell,8192 aggregate cell bytes,
no NUL. Empty strings are legitimate cells; missing/null cells are invalid.
Indices are checked before serializing arguments. Arguments and results have a
65536 serialized UTF8 byte ceiling. This result check occurs after constructing
the bounded result; it is not a physical-memory measurement or guarantee.

Both outputs explicitly declare `safe_to_log:false`, including coordinate-only
quality reports. Selection intentionally contains caller-private literal cells;
formula-looking text remains text. No files, network, models, storage, automatic
collection or deletion are involved. Output flags do not cause deletion.
Unknown fields and invalid types/bounds fail with fixed errors that do not echo
caller fields. Full-MCP schema errors use JSON-RPC -32602; bounded implementation
errors use the existing tool-error path. Offline invalid arguments return
`isError:true` with `Invalid or unsupported tool input`.

The tools are public stateless read operations (`tools.read`). This describes the
existing routing classification, not independent multi-user identity acceptance.
They differ from `data_csv_analyze` (CSV parsing, inferred column statistics,
first-three-row preview) and `summarize_delimited_header` (first-line labels).

Verification sources:
- `tests/semantics/pb_mcp_table_review_test.sapp`: native/direct/full/offline parity,
  source immutability, detached selection, header behavior, policy and rejection.
- `tests/transport/test_table_review_full.sapp`: real full and offline stdio,
  independent Python oracle (test-only), Unicode, formula text, limits, malformed
  input and recovery; source-hidden candidate and previous-profile descriptors equality.
- `examples/table_review.sapp`: directly runnable PBLang usage.

Production implementation is PBLang. Existing Python transport/build boundaries
and test-only oracle remain. Workspace qualification is separate from installation
and open-client refresh. No CPU/RAM/GPU/NPU/TPU/energy improvement is claimed.
