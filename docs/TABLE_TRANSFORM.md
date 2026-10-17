# Bounded Multi-Step Literal Sheet Transform Pipeline (`data_table_transform`)

`data_table_transform` executes a `1..16` step atomic, non-mutating pipeline (`trim`, `deduplicate`, `filter`, `select`, `sort`) over a caller-supplied `pblang.sheet-document.v1` table (`1..32` rows, `1..8` columns) via `stdlib:table_transform.sapp`.

## Bounds & Safety Contract
- **Dimensions & Steps**: Source `document` must have `1..32` rows and `1..8` columns; required `steps` (`1..16` items) supports `trim` (cell whitespace trimming), `deduplicate` (first-appearance row deduplication), `filter` (case-sensitive literal substring match on `column` with `query`), `select` (`1..columns` distinct 0-based `columns`), and `sort` (stable literal byte ordering on `column` with boolean `descending`). Optional `header` defaults to `false` (when `true`, row `0` is preserved as the header row).
- **Pre-Enumeration Guard**: Checks `type(args) == "map"`, `2 <= len(args) <= 3`, and required keys in `O(1)` before `map_keys(args)` enumeration.
- **Privacy & Caps**: Returns a detached transformed `pblang.sheet-document.v1` (`formulas_evaluated: false`, `contains_cell_text: true`, `safe_to_log: false`); serialized input and output each `<= 65536` UTF-8 bytes; never echoes rejected caller payloads in error responses.
