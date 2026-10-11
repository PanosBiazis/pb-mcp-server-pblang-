# Literal CSV import

Offline source package 0.25.0 adds `data_table_from_csv`. This is one stateless operation, available through the full public/authenticated router and the restricted offline dispatcher. Source/candidate delivery does not activate an installed client.

Call with `{"text":"id,value\r\n001,=SUM(A1)\n"}`. The result's `document.cells` is `[["id","value"],["001","=SUM(A1)"]]`: all values remain strings. Optional `delimiter` is comma (default), semicolon, or a tab character. No additional arguments are accepted.

The parser is the unchanged PBLang `stdlib:sheet_csv.sapp::decode`, validated through `sheet_document.sapp`. It supports quoted separators, escaped double quotes and embedded line endings in quoted cells. Outside quotes LF and CRLF are accepted; bare CR is rejected. Only one initial BOM is removed. Empty input, BOM-only input, NUL, malformed quotes, text after a closing quote and nonrectangular rows are rejected.

All rows are data: there is no header or type inference. Empty/duplicate headers, whitespace, leading zeros, Unicode forms and formula-shaped strings are preserved. A terminal record separator adds no phantom row; blank records represent one empty cell and still must match the table width. No formulas are evaluated. Other table tools apply their own header requirements.

Bounds:

- Raw input: 65,536 UTF-8 bytes.
- Serialized arguments and result: each 65,536 UTF-8 bytes, independently.
- Sheet: 1–32 rows, 1–8 columns, 256 UTF-8 bytes per cell, 8,192 aggregate cell bytes.
- Inside the adapter, type/raw-byte admission precedes its own argument serialization and shared parser invocation. The parser bounds field/row allocations as it reads.
- Inside the adapter, argument map cardinality is checked with len(args) before map_keys enumerates at most two admitted keys; direct adapter calls do not rely on an outer wire-size limit.

These admission-order guarantees are local to the adapter. The full route performs schema validation (including its own map-key enumeration) and router argument serialization before adapter dispatch. The offline protocol also inspects its envelope before dispatch. This change does not redesign shared validation or promise transport-wide preallocation bounds.

Result format is `pb_mcp.data_table_from_csv.v1`, containing a detached `pblang.sheet-document.v1` document, `row_count`, `column_count`, `output_text_bytes`, and `delimiter`. It explicitly reports `header_inferred:false`, `types_inferred:false`, `formulas_evaluated:false` and `normalization:"none"`.

The result contains caller-private cells (`contains_cell_text:true`, `safe_to_log:false`). There is no file, network, model, storage, automatic collection or deletion operation. These metadata fields do not control downstream clients' logging.

Direct adapter refusal uses "Invalid literal CSV import arguments". Full MCP schema validation returns code -32602 with "tools/call refused: Invalid literal CSV import arguments". If schema validation passes but the CSV parser or Sheet bounds reject the text, the existing full router returns isError with its generic tool-handling error instead. The offline dispatcher preserves "Invalid or unsupported tool input". These refusals do not echo caller text or unknown property names. Existing protocol error envelopes remain unchanged.

Malformed protocol envelopes can be refused before the adapter. In particular, the existing offline application-access gate returns code -32001 with "Application access denied" for non-object arguments; this tool does not bypass or change that gate.

See `examples/table_csv.sapp`, `tests/semantics/pb_mcp_table_csv_test.sapp`, and `tests/transport/test_table_csv_full.sapp` (full/offline modes). Tests cover exact fixtures, seeded writer-generated inputs, malformed cases, byte limits, descriptor preservation, detached results, error privacy and recovery. `tests/transport/test_table_csv_guard.sapp` instruments a temporary module copy to prove oversized/non-map direct arguments reject before key enumeration, with valid controls and a negative control restoring the previous enumeration-first expression.
