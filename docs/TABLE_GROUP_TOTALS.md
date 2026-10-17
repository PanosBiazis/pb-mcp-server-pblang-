# Literal Table Category Count Totals & Cross-Tabulation Margins (`data_table_group_totals`)

`data_table_group_totals` computes a 1D category count Sheet with a collision-free `Total` row (`counts` mode) or a 2D cross-tabulation Sheet with collision-free row, column, and grand total margins (`cross` mode when `column_column` is supplied) over a caller-supplied `pblang.sheet-document.v1` table (`1..32` rows, `1..8` columns) via `stdlib:table_group_totals.sapp`.

## Bounds & Safety Contract
- **Dimensions & Axes**: Source `document` must have `1..32` rows and `1..8` columns; required `column` (`0 .. columns - 1`) selects the 1D count axis (`<= 30` distinct categories) or the 2D cross-tabulation row axis (`<= 30` distinct row categories). Optional `column_column` (`0 .. columns - 1`) selects the 2D cross-tabulation column axis (`<= 6` distinct column categories). Optional `header` defaults to `false` (when `true`, row `0` is excluded).
- **Collision-Free Margin Labels**: Margin rows and columns use `"Total"` or `"Total [1]"`, `"Total [2]"`, ... whenever `"Total"` collides with an existing category label or header (`formulas_evaluated: false`).
- **Pre-Enumeration Guard**: Checks `type(args) == "map"`, `2 <= len(args) <= 4`, and required keys in `O(1)` before `map_keys(args)` enumeration.
- **Privacy & Caps**: Preserves literal category strings in first-appearance order (`contains_cell_text: true`, `contains_headers: false`, `safe_to_log: false`); serialized input and output each `<= 65536` UTF-8 bytes; never echoes rejected caller payloads in error responses.
