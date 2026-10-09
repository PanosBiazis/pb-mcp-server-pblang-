# Named table projection and simultaneous rename (offline 0.23.0)

`data_table_project_columns` accepts closed `{document,columns}` arguments and
returns a detached Sheet document. Row0 is always the header. Each of the1–8
selection entries is closed `{name,rename?}`; selection order is output order.
Names resolve against the original header, never an earlier renamed column.
All source headers must be literal nonempty and exactly unique, including those
not selected. Unknown names, repeated selections and duplicate final output
names reject the whole request. Explicit null or empty rename also rejects.

For cells `[["Product","Units"],["Tea","02"]]`, use
`columns:[{name:"Units",rename:"Quantity"},{name:"Product"}]`.
The output is `[["Quantity","Product"],["02","Tea"]]`, with
`source_column_indices:[1,0]` and `renamed_columns:1`.
Simultaneous swaps (`A→B,B→A`), identity renames and renaming to an unselected
source name are valid. Identity renames do not increment `renamed_columns`.

Matching is exact: no trimming, case folding or Unicode normalization.
Whitespace-only names are nonempty and valid; composed/decomposed Unicode,
padded names, numeric-looking names, formulas and control separators stay
literal. No formulas execute. All data rows remain, including empty cells;
header-only input is valid and returns zero data rows. Fresh output rows and
index arrays do not alias the caller's arrays.

The unchanged Sheet-v1 admission requires exactly `format` and `cells`,
1–32 rectangular rows ×1–8 columns, strings up to256 UTF-8 bytes each,
8192 aggregate cell bytes and no NUL. Selection count cannot exceed source width.
Names and renames obey the same256-byte/no-NUL bound. Output aggregate bytes are
preflighted using selected data and final headers: a longer rename can reject an
otherwise valid input. The completed Sheet is validated again. Arguments and
result are each limited to65536 serialized UTF-8 bytes; this is not a physical
RAM guarantee. No truncation or partial results are used.

Metadata includes `source_rows`, `source_column_count`, `selected_column_count`,
`data_rows`, `renamed_columns`, zero-based `source_column_indices`, `header:true`,
`matching:"exact_header_name"` and `normalization:"none"`. Success contains private
caller text: `contains_cell_text:true`, `contains_headers:true`, `safe_to_log:false`.
No automatic logging, persistence, collection or deletion occurs in this adapter.
No network, model, file access or other effects occur.

The existing stateless public `tools.read` route is used. Full-MCP schema errors
use -32602 with `Invalid named column projection arguments`; runtime errors use
the existing tool-error envelope. Offline errors use `isError:true` and the fixed
`Invalid or unsupported tool input`. Errors never include header/cell values.

Production logic is PBLang and reuses unchanged Sheet validation. Existing
Python transport/build boundaries remain; an independent Python test oracle
checks real full/offline protocol results. Native tests check direct/full/offline
parity and detached output. Package tests hide source and compare all80 previous
descriptors using canonical UTF-8 JSON bytes per name. Source qualification,
installed acceptance and already-open client reload are separate evidence.
