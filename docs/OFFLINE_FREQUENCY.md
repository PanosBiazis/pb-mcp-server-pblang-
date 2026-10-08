# Bounded lexical frequencies

Offline 0.17.0 exposes two existing full-catalog operations, for 70 descriptors
(previous 68 unchanged). No new global identity or model dependency is added.
Both accept required `text` ≤8192 UTF-8 bytes and integer `max_chars` 1..4096,
default 4000. Empty input is valid. Unknown fields/aliases, nulls, wrong types,
fractions and exceeded limits are refused. Each result ≤65536 serialized bytes.

`summarize_top_terms`: ASCII `[A-Za-z0-9_]+` tokens, lowercase, `min_token_len` 2..32
(default 2), `max_terms` 1..80 (default 20). It excludes this fixed English stop set:
a an and are as at be by for from in is it of on or that the this to was were with.

`summarize_identifier_frequency`: ASCII `[A-Za-z_][A-Za-z0-9_]*` runs,
`min_len` 1..64 (default 1), `max_identifiers` 1..120 (default 20), boolean fold_case
(default false). Leading digits are skipped, so `123foo` yields foo. It counts strings
and comments too; it is not a code parser, symbol resolver or reference counter.

Both first clip a Unicode-scalar prefix, possibly cutting a token or combining
sequence, then count and rank by descending count with lexical ties. Non-ASCII
letters are ignored or split ASCII runs. For example, Greek-only text has no
ASCII tokens; mixed `αcacheβ` contributes cache. No Unicode normalization occurs.

The shared core and full-server results are unchanged. Offline results put those
rows under value and add token_coverage:"ascii_only", ascii_tokens_present
(before minimum-length/stopword filters), input_truncated, case_folded,
stop_words_excluded, semantic_analysis:false, safe_to_log:false and
automatic_deletion:false. A stopword-only input can have ASCII tokens yet return
no rows. Greek-only empty output is not evidence of empty or unimportant text.

Returned terms/identifiers may reproduce private caller data. Do not log results
automatically. No files/network/model/execution/storage, automatic context
collection or deletion is involved; frequency does not prove semantic importance,
factual accuracy or source identity. Fixed errors never echo rejected content.

Use examples/offline_frequency.sapp. Native full/offline parity and real guarded
stdio tests use synthetic Unicode, independent regex/Counter oracles, malformed
inputs and boundary cases. Installed configuration and GUI reload remain separate.
