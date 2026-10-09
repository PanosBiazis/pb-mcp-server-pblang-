# Typed table ordering and exact integer groups (offline 0.22.0)

Two PBLang operations use the unchanged literal Sheet admission and return only
caller-supplied data or deterministic derivatives. They perform no I/O, inference,
formula evaluation, model loading or storage. Successful results are private:
`safe_to_log:false`, `contains_cell_text:true`. Error messages omit caller values.

## Stable multi-key ordering

`data_table_sort_rows` accepts closed `{document,keys,header?}` arguments.
`keys` contains1–8 distinct in-range columns in priority order, each a closed
`{column,type,descending?}` object. Type is explicitly `text` or `integer`;
`descending` defaults to false independently for each key.

For cells `[["Group","Units"],["B","2"],["A","3"],["A","-1"]]`, use
`header:true,keys:[{column:0,type:"text"},{column:1,type:"integer",descending:true}]`.
The detached output document contains the header followed by source rows2,3,1;
`source_indices:[2,3,1]` maps every data row back to the input. Header indices are
excluded from that mapping. `keys` contains detached normalized descriptors.

Text order is lexicographic Unicode scalar order, equivalent to UTF-8 byte order
for valid scalar strings. It is not locale collation. Empty text sorts first in
ascending order. Case, whitespace, composed/decomposed Unicode, supplementary
characters and formula-looking strings remain literal and unchanged. Numeric
keys use the grammar below. All equal keys retain original source order, even
when descending; sorting does not reverse a previously sorted array.

Every numeric key cell is validated before comparisons, including singleton
tables and keys that an earlier unique key would otherwise make unnecessary.
At most32 rows use a bounded stable insertion pass over precomputed keys; this
adds no runtime or standard-library package dependencies and claims no speedup.

## Exact grouped integer statistics

`data_table_group_integer_stats` accepts closed
`{document,key_columns,value_column,header?}` arguments. `key_columns` contains
1–8 distinct in-range columns in caller order. `value_column` may also occur in
the keys. Each group returns `{key:[literal strings],count,sum,min,max}`; groups
follow first occurrence. All32 possible groups fit because no synthetic heading
consumes an output table row. `returned_group_count` and `rows_checked` are complete.

The existing exact grouping adapter supplies JSON-array tuple identity and key
admission. Control delimiters cannot merge distinct tuples. No group keys are
trimmed, normalized or interpreted as numbers: `"-0"` and `"0"` are different
keys, although both represent zero when selected as numeric values. Every value
must be valid; no cells are skipped. There is no mean or rounding.

## Numeric and shared boundaries

Numeric text is ASCII `-?(0|[1-9][0-9]*)`, absolute value at most1000000000.
`-0` is accepted as zero. Empty text, padding, plus signs, redundant leading
zeros, decimal points, exponents, Unicode digits, nonfinite names and formulas
refuse the complete operation. A bounded digit accumulator avoids general
decimal conversion. With32 rows, absolute sums cannot exceed32000000000, within
exact binary64 integer representation. This is integer support, not decimal
currency or arbitrary precision arithmetic.

`header` defaults to false. With true, row0 is copied once for sorting and ignored
for numeric validation/grouping. A header-only input returns its header unchanged
and an empty index list, or zero groups. Selectors are still validated.

Documents retain exactly `format` and `cells`, Sheet-v1 format,1–32 rows,
1–8 columns, rectangular strings,256 UTF-8 bytes per cell,8192 total bytes,
and no NUL. Empty strings remain valid text but invalid numeric cells. Missing or
null cells are invalid. Column indices are zero-based integers, not booleans;
numeric0 and-0 designate the same column and cannot be repeated. Arguments and
constructed output are capped at65536 serialized UTF-8 bytes. The result check
does not establish a physical RAM bound.

Both operations follow existing stateless public `tools.read` routing. Full-MCP
schema failures use -32602 and `Invalid table ordering or integer aggregation
arguments`; runtime failures use the established tool-error response. Offline
failures use `isError:true` and `Invalid or unsupported tool input`. Output metadata
describes behavior; it does not cause deletion or prove deployed user isolation.

Native tests cover direct/full/offline parity, immutable input and detached output.
Real-protocol tests use an independent test-only Python comparator and integer
oracle, malformed inputs, recovery, source-hidden packaging and exact prior78
descriptor parity. Production logic is PBLang; existing Python transport/build
and test-only boundaries remain. Source delivery, workspace qualification,
installed acceptance and already-open client refresh are separate evidence.
