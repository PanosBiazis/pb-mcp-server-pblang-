# Single-Column Table Key Quality (`data_table_key_quality`)

`data_table_key_quality` inspects one zero-based key column of a caller-supplied `pblang.sheet-document.v1` table (`1..32` rows, `1..8` columns) for blank keys (`str_trim(cell) == ""`) and exact literal duplicate keys via `stdlib:table_key_quality.sapp`.

## Bounds & Safety Contract
- **Dimensions & Key Column**: Source `document` must have `1..32` rows and `1..8` columns; `key_column` must be an integer in `0 .. columns - 1`; optional `header` defaults to `false` (when `true`, row `0` is excluded from inspection).
- **Exact Literal Semantics**: Non-blank keys are compared by exact UTF-8 codepoint sequence without trimming non-empty values, case folding, numeric coercion, or formula evaluation (`blank_rule: "str_trim_empty"`, `comparison: "exact_utf8_codepoint"`, `types_inferred: false`, `formulas_evaluated: false`).
- **Pre-Enumeration Guard**: Checks `type(args) == "map"`, `2 <= len(args) <= 3`, and required keys in `O(1)` before `map_keys(args)` enumeration.
- **Privacy & Caps**: Returns only zero-based coordinates (`rows`, `review_indices`) with `contains_cell_text: false`, `contains_headers: false`, and `safe_to_log: false`; serialized input and output each `<= 65536` UTF-8 bytes; never echoes rejected caller payloads in error responses.
