# Literal Table Unpivot

Offline source package 0.26.0 adds `data_table_unpivot`. It reshapes selected zero-based measure columns of a caller-supplied `pblang.sheet-document.v1` into `Variable` and `Value` rows while retaining unselected columns as identifiers in source order.

- Calls `stdlib:table_reshape.sapp::unpivot(document, columns)` (`sha256: db642c86bdba0878f867abeacc1fbab24d721ecc10fcbfc13f3b141be168cf82`) and validates with `stdlib:sheet_document.sapp`.
- Closed arguments object: `document` (`pblang.sheet-document.v1`, 1..32 rows, 2..8 columns) and `columns` (`1..7` distinct zero-based integer measure indices, leaving at least one unselected identifier column).
- Row 0 headers must be nonblank after trimming and unique; unselected identifier headers cannot equal `Variable` or `Value`.
- Output dimensions (`<=32` rows, `<=8` columns) and repeated identifier/measure UTF-8 bytes (`<=8,192` bytes) are checked before materializing expanded rows.
- Result format is `pb_mcp.data_table_unpivot.v1` with `safe_to_log:false`, `types_inferred:false`, `formulas_evaluated:false`, and `normalization:"none"`.
- Fixed error message: `"Invalid table unpivot arguments"`.
