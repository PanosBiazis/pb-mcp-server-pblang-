# Literal Table Lookup

Offline source package 0.27.0 adds `data_table_lookup`. It enriches a caller-supplied left `pblang.sheet-document.v1` with selected reference columns from a right `pblang.sheet-document.v1` using exact literal string key matching.

- Calls `stdlib:table_lookup.sapp::join(left, right, left_key, right_key, columns, mode)` (`sha256: 737cd236f351bef828bd5ea5d0842aecd309ab23162533daa057139579ff2cd4` in the retained stdlib snapshot locked by `pblang.lock`, compatible with canonical `sha256: 74b4a5c9f425295d2a78c47f4a410ae5da96ebcb868eb19c7f677f8fb0198d34`) and validates with `stdlib:sheet_document.sapp`.
- Closed arguments object: `left` (`pblang.sheet-document.v1`), `right` (`pblang.sheet-document.v1`), `left_key` (`0..7`), `right_key` (`0..7`), `columns` (`1..7` distinct zero-based reference column indices), and optional `mode` (`"left"` default or `"inner"`).
- Row 0 headers in both tables must be nonblank after trimming and unique; selected reference headers cannot collide with left headers.
- Right-hand data keys must be unique and nonblank after trimming; left-hand data keys must be nonblank after trimming.
- Combined column count (`<=8`) and repeated-left-key output UTF-8 bytes (`<=8,192` bytes) are checked before materializing joined rows.
- Result format is `pb_mcp.data_table_lookup.v1` with `row_matches`, `source_rows`, `reference_rows`, `unmatched_source_rows`, `safe_to_log:false`, `types_inferred:false`, `formulas_evaluated:false`, and `normalization:"none"`.
- Fixed error message: `"Invalid table lookup arguments"`.
