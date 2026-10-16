# Literal Table Column Profiling & Row-Index Filtering (`data_table_profile`)

`data_table_profile` profiles every column of a caller-supplied `pblang.sheet-document.v1` table (`1..32` rows, `1..8` columns) and optionally selects zero-based row indices matching a case-sensitive literal substring query via `stdlib:table_profile.sapp`.

## Bounds & Safety Contract
- **Dimensions & Optional Filter**: Source `document` must have `1..32` rows and `1..8` columns; optional `header` defaults to `false` (when `true`, row `0` is excluded from profiling and filtering). Optional `filter_column` (`0 .. columns - 1`) and `filter_query` (`0..256` UTF-8 bytes, no NUL) must be supplied together or omitted together.
- **Single-Pass Literal Categorization**: Each cell in data rows is classified as `empty` (`cell == ""`), `numeric` (optional `+`/`-`, ASCII digits, at most one `.`, length `<= 32`, finite value in `[-10^12, 10^12]`), or `text`, with `distinct_nonempty`, `sum`, `mean`, `min`, `max`, and `population_variance` per column plus `duplicate_rows` across data rows (`formulas_evaluated: false`).
- **Pre-Enumeration Guard**: Checks `type(args) == "map"`, `1 <= len(args) <= 4`, and required/paired keys in `O(1)` before `map_keys(args)` enumeration.
- **Privacy & Caps**: Returns only column statistics and optional zero-based row indices (`matching_indices`) with `contains_cell_text: false`, `contains_headers: false`, and `safe_to_log: false`; serialized input and output each `<= 65536` UTF-8 bytes; never echoes rejected caller payloads in error responses.
