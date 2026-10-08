# Short Unicode edit distance

Offline0.15.0 exposes the existing `text_levenshtein_distance` computation through
its unchanged PBLang core. This adds one callable route to the64-tool offline
profile, without adding a global tool identity or provider dependency.

Supply strings `a` and `b`, each at most512 UTF-8 bytes (empty is valid).
Optional integer `max_len` is1..128, default128. Unknown keys, missing strings,
explicit nulls, wrong types, fractions and out-of-range values receive the fixed
offline input error. Schema scalar limits are supplemented by byte admission.
The fixed prefix cap bounds the shared dynamic program to128x128 cells per call.

The result's `value` is the minimum number of single Unicode-scalar insertions,
deletions and substitutions between the clipped prefixes. Case matters. There
is no normalization, grapheme segmentation or special transposition operation:
`kitten` to `sitting` is3; `γάτα` to `γάτες` is2; `ab` to `ba` is2; composed `é`
to decomposed `e\u0301` is2. Emoji or combining sequences can contain multiple
scalars even when displayed as one glyph. Whitespace and punctuation count.

The response includes `unit:"unicode_scalar"`, `normalization:"none"`,
`case_sensitive:true`, `compared_length_a`, `compared_length_b`, `truncated_a`,
`truncated_b`, `semantic_similarity:false` and `source_identity_verified:false`.
A zero distance for truncated prefixes does not prove whole-string equality.
It does not establish factual agreement, source identity or authority to delete
context. Source strings and edit sequences are never returned or stored; only
numbers and interpretation flags leave this operation. There is no model,
file, network, logging or memory mutation in this adapter.

The numeric result equals the full-server operation for the same explicit
`max_len`. The full server has a larger default; this offline profile deliberately
uses128. Only the published `max_len` spelling is accepted offline, not the
full facade's legacy `max_len_each` alias.

Run `examples/offline_distance.sapp` for a Greek comparison and a clipped-prefix
counterexample. Native tests compare full/offline numeric results; guarded stdio
tests use an independent Python full-matrix oracle, synthetic Unicode fixtures,
malformed input, private error checks and post-error recovery. Deployment checks
are recorded separately;65 descriptors are not65 exhaustively tested tools.
