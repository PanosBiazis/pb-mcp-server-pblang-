# Literal Table Transpose (`data_table_transpose`)

`data_table_transpose` transposes a caller-supplied `pblang.sheet-document.v1` table (`cell[r][c]` becomes output `cell[c][r]`) via `stdlib:table_reshape.sapp`.

## Bounds & Safety Contract
- **Dimensions**: Source `document` must have `1..8` rows and `1..8` columns so that the transposed table remains within the `pblang.sheet-document.v1` `8`-column ceiling.
- **Literal Preservation**: Preserves exact UTF-8 strings, leading zeros, surrounding whitespace, and formula strings without evaluation or type inference (`types_inferred: false`, `formulas_evaluated: false`, `normalization: "none"`).
- **Pre-Enumeration Guard**: Checks `type(args) == "map" and len(args) == 1 and map_has(args, "document")` in `O(1)` before `map_keys(args)` enumeration.
- **Privacy & Caps**: Serialized input and output each `<= 65536` UTF-8 bytes; marks `safe_to_log: false` and never echoes rejected caller payloads in error responses.
