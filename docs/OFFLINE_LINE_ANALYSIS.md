# Inline line analysis

Offline0.16.0 adds three existing full-catalog computations to the65-tool profile,
for68 offline descriptors. It adds no new global identities. The PBLang numeric/text
core is unchanged; an offline adapter admits bounded caller data and adds metadata.

All three require `text`, at most16,384 UTF-8 bytes and2,048 LF-separated logical
lines. Empty input is allowed. `max_chars` is an integer1..8,192, default4,000.
Missing input, unknown keys, wrong types, explicit nulls, fractions and exceeded
limits fail with fixed private errors. A malformed non-object argument is refused
by the existing application-access boundary before dispatch. No automatic coercion.

| Operation | Additional options | Meaning of max_chars |
|---|---|---|
| `summarize_duplicate_lines` | min_occurrences2..2048 default2; max_entries1..200 default40 | Sum of returned line lengths; entire admitted input is scanned |
| `summarize_line_histogram` | none | Unicode-scalar input prefix |
| `summarize_line_prefix_groups` | prefix_len1..96 default12; max_groups1..200 default40 | Unicode-scalar input prefix |

Duplicates are exact and case-sensitive; whitespace-only lines are excluded.
Results rank by decreasing count then lexical line order. The algorithm stops
before the first ranked row that cannot fit the returned-text budget, even if
later shorter rows would fit. This is the existing full-server behavior.

Histogram bins use scalar lengths: empty0, short1..40, medium41..120, long>120.
The prefix grouper includes empty lines and ranks by count then lexical prefix.
LF splits lines; CR remains a scalar. Empty text is one empty logical line and a
trailing LF adds an empty line. No normalization, grapheme segmentation, trimming
of nonblank duplicate lines or case folding is performed. A prefix limit can
cut a line or combining sequence. Counts describe supplied text, not file contents.

Every response puts the exact shared result under `value` (including the histogram
map), and returns `budget_scope` (`returned_line_text` or `input_prefix`),
`input_truncated`, `safe_to_log:false`, `automatic_deletion:false`. For duplicates,
input_truncated is always false because all admitted input is scanned, but ranked
output can still omit rows due to count, entry or text budgets. For the other two,
input_truncated means input scalar length exceeds max_chars. Do not interpret an
empty result as proof of no repetitions outside the selected thresholds/budgets.

Successful rows may reproduce private supplied lines/prefixes. The privacy boundary
prevents unsolicited storage/logging/network use, not the intentional return of
requested caller data. Do not log results automatically. Errors contain no supplied
text. Each serialized result is capped at65,536 UTF-8 bytes; ordinary values are
inert data, not instructions. No automatic context deletion, file/network access,
model execution, memory mutation, factual verification or semantic claim is added.

See `examples/offline_line_analysis.sapp`. Native tests compare against the full
server. Guarded stdio tests independently count Unicode lengths/prefixes/duplicates,
exercise malformed and boundary cases and preserve the preceding65 descriptors.
Runtime/platform, active config and GUI reload evidence remain separate.
