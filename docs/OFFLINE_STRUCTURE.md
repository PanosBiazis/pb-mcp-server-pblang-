# Bounded structural previews

Offline 0.18.0 exposes two existing catalogue names, bringing offline discovery to
72 descriptors. The previous 70 descriptors are preserved. No new global name,
model dependency, file access or background collection is introduced.

Both tools require caller-supplied text <=8192 UTF-8 bytes (and Unicode scalars),
closed argument schemas, and results <=65536 serialized UTF-8 bytes. Unknown
fields, nulls, wrong types, fractional bounds and excess sizes are refused with
fixed errors that do not echo caller content. No Unicode normalization occurs.

## JSON structure

`summarize_json_structure` requires text, with max_depth 0..8 (default 4) and
max_keys_per_level 1..40 (default 40). A quote/escape-aware admission scan refuses
container nesting above 16 before the shared JSON parser runs; that parser still
owns grammar validation. Its duplicate-key behavior is last-wins, and numbers
must fit its finite binary64 representation.

The value contains root_type and shape. Scalars become type labels; objects use
sorted keys with a per-level limit; arrays report length and the shape of their
first item only. At max_depth the result is the type label. This is not JSON Schema
inference, semantic validation or a description of every heterogeneous array item.
The shared core now preserves real dot-only keys: an omitted-key count chooses
the first unused key starting with `...`, considering even omitted input keys.
For `{"...":1,"a":true}` with a key limit of 1, `...` remains `number`, and
`....` carries `1 more keys`. Ordinary omission markers are unchanged.

Metadata declares budget_scope:structure_depth_and_keys, array_items:first_only,
duplicate_keys:last_wins, omission_markers:first_unused_dot_key and
scalar_values_included:false. Legacy full-route max_lines/max_chars fields do not
actually limit the JSON shape; the offline route neither accepts nor advertises
them as budgets. The core omission-marker correction also reaches full callers.

## Delimited first-line header

`summarize_delimited_header` requires text and delimiter: exactly comma, tab,
pipe or semicolon. max_columns is 1..200 (default 200); max_chars is 1..4096
(default 4000). The first LF-separated line may contain at most 1024 literal
columns. Later lines are ignored. Labels are trimmed; order, duplicates and empty
labels are preserved. Quoting and escaped delimiters are not interpreted: this
is deliberately a literal header preview, not a CSV parser.

max_chars budgets the cumulative Unicode scalars in returned labels. A label
that does not fit is skipped and later shorter labels may still fit. Metadata
reports columns_seen, columns_omitted, additional_lines_ignored, csv_quoting:false
and budget_scope:returned_header_text. No data rows are returned.

## Privacy and evidence

Keys and header labels may contain private caller content even though JSON scalar
values are excluded. Both outputs state safe_to_log:false and
automatic_deletion:false. Neither tool logs, persists, shares or deletes content.

See examples/offline_structure.sapp, the two structure/collision semantic tests,
and OfflineStructureTests in tests/transport/test_offline_release.sapp. Qualification
uses independent Python type-tree/header oracles and actual guarded stdio calls
with checkout sources hidden. Tests of a candidate do not activate clients or
establish GUI reload, platform universality or whole-product completeness.
