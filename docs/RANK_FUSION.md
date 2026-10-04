# Ranked retrieval composition

`ai_rank_fusion` and `src/rank_fusion.sapp::fuse` combine caller-supplied ordered
identifier lists. The implementation is original PBLang, using reciprocal rank
fusion: each occurrence contributes `1 / (rank_constant + one_based_rank)`.
This joins literal documentation ranking and cosine vector ranking without
assuming their raw scores share a scale. The method is described in the
[Elastic reference](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion);
no external implementation was copied or installed.

The exact request contains `rankings`, `rank_constant` and `top_k`. There are
1–16 sources, each containing 0–4,096 unique string IDs of 1–128 characters,
and at most 16,384 entries in total. The rank constant is an integer 1–10,000;
result count is an integer 1–100. Booleans, extra properties, malformed lists,
duplicates within a source and excess work are rejected. These are MCP request
limits, not language/compiler/project limits. The transport byte limit applies
independently, so combined schema maxima need not fit one frame.

All lists are validated before score records are accumulated. Across sources,
matching IDs receive combined scores and a source count. Equally scored results
preserve first-seen order across the supplied lists; map enumeration order is
irrelevant. Empty sources contribute nothing. Repeated *source lists* are allowed:
source independence and truthfulness are not verified. Scores are floating-point
ranking signals, not probabilities, confidence, authorization or relevance proof.
Contributions are accumulated in increasing rank order. Consequently, identical
rank multisets have exactly equal computed scores even if the sources arrive in
a different order. Source order still determines the first-seen tie break.
This corrects source-order roundoff that could reverse top-k selection; for
example, with constant 2, ranks 1,2,3 and 2,3,1 previously produced different
floating scores. Existing scores may change in their final floating-point bits.
No epsilon merges close scores, and this is not exact rational arithmetic:
different rank multisets with equal mathematical sums are not guaranteed to tie.

Output includes top-k IDs/scores/source counts, evaluated unique count and total
ranked entries. Only k result records are retained; all unique IDs still need
score/count tracking. Time is O(entries + sources × longest source + unique IDs × k), auxiliary space
O(unique IDs + largest source + k). No documents, scores from external systems,
files, models or executable expressions are loaded. No data is persisted and
identifiers remain untrusted caller data.

`examples/hybrid_context.sapp` composes existing documentation search, supplied
embeddings, fusion and required-first context budgeting. It returns
`["rules","cache"]` for its synthetic fixture. Callers must align identifiers,
apply source/version/access filters before supplying lists, and provide accurate
context costs. This is not complete document ingestion, embedding generation,
model inference or an end-to-end RAG system.

`examples/rank_fusion_stability.sapp` demonstrates equal-rank sources returning
the first-seen document under a top-1 limit. Validation includes all six source
permutations, Unicode identifiers, unchanged input, rejected final-source
duplicates, private-error diagnostics and subsequent request recovery through
the local MCP transport. These checks do not install or update a running client.

## Current validation (2026-10-04)

The canonical-summation change passes the native rank-fusion regression,
self-hosted smoke test, shared knowledge tests and both runnable examples.
All 11 tests in `tests/transport/test_offline_release.sapp` pass, including
48 seeded rank-fusion comparisons and the permutation/privacy/recovery case.
The native regression also covers a 4,096-entry source, a one-entry source and
14 empty sources together, exercising the 65,536 source/rank traversal bound.
These are local runtime/package checks; no hosted-CI, installation or performance
improvement is implied.

## Historical validation and resource observations (2026-09-19)

The following test/tool counts and measurements predate canonical summation.
They describe the earlier source-order implementation, not current performance.

- Focused native tests cover ties, overlap, input preservation, Unicode,
  special map keys, malformed input, 16 sources, 16,384 entries and overflow.
- The self-hosted frontend passes positive/tie/duplicate-rejection checks.
- 48 seeded independent numerical comparisons run through the actual MCP
  transport, including private-error and failed-request recovery checks.
- The complete transport/package suite passes 244 tests. Four existing offline
  semantic suites and 25 generated AST references pass; discovery exposes 12 tools.
- Linux measurements use two warmup pairs and seven alternating sample pairs,
  including a fresh process, fixture construction and output encoding. At four
  disjoint lists of 4,096 IDs, median CPU is 0.40 s, wall time 0.415 s and peak
  RSS 19,436 KiB. Nearest-rank p95 is 0.48 s / 0.487 s / 19,660 KiB.
  These absolute observations exclude MCP transport, GPU/NPU and models. There
  is no earlier equivalent baseline and no speedup claim. Small-fixture CPU
  readings below the timer's 0.01-second resolution are not zero resource use.

Reproduce with `bench/rank_fusion.sapp`, setting `PB_FUSION_BENCH_CASE` to
`small` or `large`, in a writable copy of the offline release. Raw samples are
in `bench/results/2026-09-19-rank-fusion/measurements.json`.
