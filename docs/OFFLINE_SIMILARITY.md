# Inline context overlap

Offline0.14.0 exposes the existing `text_token_jaccard` operation, using the unchanged
shared PBLang text implementation. This adds one callable computation to the63-tool
offline profile; it adds no global catalog identity or model/provider dependency.

Supply `text_a` and `text_b` (each at most16,384 UTF-8 bytes; empty allowed).
Optional `fold_case` is boolean, default true. Optional integer `max_chars_each`
is256..16,384 (default16,384); `max_tokens_scanned_per_text` is50..8,192
(default8,192). Unknown keys, explicit nulls, wrong types and out-of-range values
are refused with the existing fixed offline error. JSON Schema scalar bounds are
supplemented by runtime UTF-8 byte admission. Inputs are bounded before processing.

The computation first clips each Unicode-scalar prefix (possibly cutting a word),
extracts ASCII `[A-Za-z0-9_]+` tokens, optionally lowercases them, keeps the first
N token occurrences, then deduplicates. The result is the intersection size divided
by the union size. Order and repetitions do not affect sets, but repeated early
tokens can consume a requested token limit. The numeric `value` matches the full server. The offline result additionally exposes
`token_coverage:"ascii_only"`, `ascii_tokens_present_a`, `ascii_tokens_present_b`,
`both_token_sets_empty`, `semantic_similarity:false`, and
`source_identity_verified:false`. Presence refers to the same clipped prefixes as
the numeric computation. No input text or tokens are returned. These fields make
the empty-set convention explicit to a machine caller; they do not authorize
context deletion or prove semantic equivalence.

For `parser cache` versus `cache network`, the value is1/3. Identical nonempty token
sets give1. One empty set gives0; **two empty sets give1**, including different
Greek-only or punctuation-only texts. This is the existing convention, not proof
that two texts are identical. Non-ASCII letters are delimiters: no Unicode lexical
matching or normalization is claimed. Use it as a lexical signal in context
selection; it does not generate answers, measure meaning, verify facts, delete
content or authorize actions. No model, file access, network, logging or persistence.

The full profile retains its larger limits and existing behavior. For input admitted
by both, the shared computation produces identical values. `src/offline_similarity.sapp`
owns the narrower public offline contract. The previous63 descriptors are unchanged.
The package version is a candidate until the parent separately activates clients.

Run `examples/offline_similarity.sapp` for a concrete context comparison.
Native full/offline parity and real guarded transport tests cover independent set
oracles, case/token/prefix limits, UTF-8 edges, malformed arguments, privacy and
post-error recovery. Candidate and active counts are recorded separately in delivery
evidence; discovery is not proof that all catalog tools were tested.
