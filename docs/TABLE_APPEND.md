# Exact-header row append

`data_table_append_rows` appends two caller-supplied `pblang.sheet-document.v1`
documents. It returns one header, all left data rows, then all right data rows.
Duplicates, empty cells, whitespace, Unicode and formula-looking strings remain
literal. It performs no file, network, model, persistence or deletion operation.

```json
{
  "left": {"format":"pblang.sheet-document.v1","cells":[["Product","Units"],["Tea","02"]]},
  "right": {"format":"pblang.sheet-document.v1","cells":[["Product","Units"],["Coffee","4"]]}
}
```

The returned `document.cells` is
`[["Product","Units"],["Tea","02"],["Coffee","4"]]`. The `02` stays text.
Either or both inputs may contain only the header. Every output row is a new
container, including the header and when both operands refer to the same input.

## Admission contract

Arguments have exactly two fields, `left` and `right`. Each document has exactly
`format` and `cells`, uses the format above, and has rectangular string cells.

| Constraint | Bound or behavior |
| --- | --- |
| Input rows | 1–32 per document, including header |
| Output rows | At most 32, including the single retained header |
| Columns | 1–8; both inputs must have the same width |
| Header names | Nonempty and unique; exact equality in the same order |
| Header matching | Case, whitespace and Unicode sequences are significant |
| Whitespace-only name | Valid, as in the existing column projection contract |
| Cell size | At most 256 UTF-8 bytes; NUL is forbidden |
| Combined input cells | At most 8,192 UTF-8 bytes, counting **both** headers |
| Output cells | At most 8,192 UTF-8 bytes |
| Serialized arguments/result | Defensive 65,536 UTF-8 byte cap each |

Combined row and cell-byte limits are checked before allocating output rows.
Both documents are individually validated first. No automatic column alignment,
trimming, normalization, type inference or formula evaluation occurs. Under the
cell budget, valid inputs already fit below the serialized cap even with JSON
control-character escaping; that cap is additional defensive validation, not an
independent reachable valid-input boundary. The full router performs its existing
argument accounting before dispatch; this module does not bound raw-frame parsing.

## Result and privacy

The result format is `pb_mcp.data_table_append_rows.v1`. It contains `document`,
`left_data_rows`, `right_data_rows`, `data_rows`, `column_count`,
`input_text_bytes` and `output_text_bytes`. Input bytes count both headers;
output bytes count one. Policy fields are `header:true`,
`row_order:"left_then_right"`, `matching:"exact_ordered_headers"` and
`normalization:"none"`.

Results contain caller cells and headers and declare `contains_cell_text:true`,
`contains_headers:true`, `safe_to_log:false`, `native_pblang:true` and
`data_source:"caller_supplied"`. Flags `effects_performed`, `network_used`,
`model_loaded`, `automatic_deletion` and `formulas_evaluated` are false. Do not log
arguments or successful results by default. Direct validation throws the fixed
`Invalid table append arguments` message; full MCP schema refusals use that fixed
message without caller field names; offline refusals use the existing fixed generic
error. Existing full-router permissions and protected-resource checks still apply.

## Integration and checks

The implementation is `src/table_append.sapp`. It is public, read-only and
stateless in the full catalog/registry/router and part of the fixed offline
0.24.0 source closure. Full-protocol plumbing is reused unchanged.

`tests/semantics/pb_mcp_table_append_test.sapp` checks direct/full/offline parity,
mutation independence, byte and row boundaries, literal behavior and private
refusals. `tests/transport/test_table_append_full.sapp` contains a test-only Python
oracle for actual full and offline wire calls, seeded examples, malformed
arguments, source-hidden offline execution, process cleanup and equality of all
81 earlier offline descriptors. Its offline invocation accepts the current base
inventory JSON with `tools/list.result.tools`, allowing a frozen, independently
captured installed inventory to be compared without modifying that installation.
Export its Python block through `maintenance/export.sapp` before execution:

```text
test_table_append_full.py ROOT RETAINED_PBLANG full
test_table_append_full.py ROOT RETAINED_PBLANG offline HELPERS CANDIDATE BASELINE_JSON
```

`HELPERS` contains exported `verify_source_graph.py`, `build_offline_release.py`
and `build_browser_release.py`. Tests run under the shared heavy-test lock. The
full source checkout requires locally resolved dependencies; do not commit that
machine-specific temporary lock. Candidate acceptance is distinct from installation
and an already-open client's reload. Other operating systems are not qualified by
Linux tests.
