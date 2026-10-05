# Native PBLang vector search

For optional relevance/diversity selection after retrieval, see
[Diverse context selection](VECTOR_DIVERSIFY.md).

`ai_vector_search` ranks caller-supplied embeddings by cosine similarity to a
supplied query. It is an independent PBLang implementation: no model is loaded,
no embedding is generated, no document is opened and no training or persistence
occurs. It is available in the normal computation catalog and the guarded
eleven-tool offline MCP profile. A similarity score is not a probability or
proof that a document is relevant, true or safe.

The request has exactly `query`, `items`, and `top_k`. Each item has exactly
`id` and `vector`. Query and candidate vectors must have the same dimension,
contain finite numbers of magnitude at most 1,000,000,000,000 and be nonzero.
Zero vectors are rejected because their cosine direction is undefined. IDs
are unique, nonempty strings of at most 128 characters. Unsupported inputs
produce a fixed MCP error without echoing argument values.

The service admits dimensions 1–1,024, at most 4,096 candidates, at most 65,536
candidate cells and `top_k` from 1 to 100. These are per-request service bounds,
not language/compiler/project limits. Transport framing limits apply too.

Results contain at most `top_k` IDs and scores, highest score first. Equal
computed scores preserve input order. The selected records are detached from
input records; embeddings are never returned. IDs remain untrusted caller data,
not instructions. Avoid putting sensitive document contents into IDs.

## Arithmetic and memory

Each vector is divided by its largest absolute component before computing the
norm. Division is performed component by component, without an inverse-scale
intermediate that could overflow for tiny inputs. This avoids squaring an
entire tiny vector into zero. The norm of a nonzero scaled vector is at least
one. Computed scores are clamped to [-1,1] for floating-point roundoff. No exact
real arithmetic, semantic embedding quality or GPU/NPU acceleration is claimed.

The query uses one normalized working vector. Candidates are read without
copying their matrix. The selector maintains at most k scored records and an
ID set for duplicate detection: additional working space is O(d+n+k), not
O(k) alone. Work is O(n*d+n*k) for the bounded ordered selection; it is not an
approximate nearest-neighbor index or a persisted vector database.

`examples/vector_context.sapp` composes vector ranking with the existing context
budget selector. It retains required rules first and considers ranked optional
IDs using caller-supplied costs. This is selection only, not a complete RAG
system, tokenizer, summarizer or prompt-injection defense.

## Verification

- The pure PBLang suite covers order, ties, negative/orthogonal similarities,
  tiny nonzero values, zero vectors, duplicate IDs, dimensions, extra fields,
  exact batch/work boundaries and unchanged inputs.
- Forty actual MCP calls were compared to independent Python `math.hypot` /
  `math.fsum` calculations, with matching IDs and scores within 12 decimal
  places. Malformed-input rejection and successful subsequent calls passed.
- A small actual self-hosted frontend case covers positive ranking, equal-score
  order and zero-vector refusal. This does not establish every backend/OS.
- 243 transport/package tests, four existing offline suites and 25 generated
  source-reference cases passed. Actual eleven-tool discovery, positive/negative
  context calls and vector search passed against the installed artifact.

The retained lexer still differs on negative-exponent source literals. The
tiny-value retained test obtains `1e-300` through JSON, matching actual MCP
transport. That compiler compatibility issue is recorded, not silently fixed
or claimed resolved by this numerical tool.

## Resource observations

`bench/vector_search.sapp` uses `PB_VECTOR_BENCH_CASE=small` or `large`. Two
warmup pairs and seven retained alternating pairs measured each fresh process,
including input construction and result encoding, without MCP transport or
model loading. CPU timing resolution is 0.01 seconds, so the small-case CPU
reading of zero means below resolution, not zero work.

| Case | Median wall | Median peak RSS | Encoded result bytes |
| --- | --- | --- | --- |
| 64 vectors × 32 dimensions, k=10 | 7.1 ms | 10,608 KiB | 388 |
| 4,096 vectors × 16 dimensions, k=100 | 210.0 ms | 17,152 KiB | 3,964 |

Large-case median CPU was 0.20 s; p95 CPU/wall was 0.26/0.265 s, with p95 peak
RSS 17,340 KiB. Small-case p95 wall was 8.4 ms and peak RSS 10,792 KiB.
These are absolute observations with no older equivalent baseline, so no
before/after speedup or general RAM-saving claim is made. Raw samples are in
`bench/results/2026-09-19-vector-search/measurements.json`.

The frozen installed snapshot contains 14 files / 33,602,842 bytes, with manifest
SHA-256 `e6f844d5c10adaec4345bfbfff3edb41c31a304bbd63eec4f7cc2a0ffaec3318`.
The numerical implementation is PBLang, while the retained executable and
guarded OS transport still have foreign implementation boundaries. Reconnecting
an existing client is required to load a changed local snapshot.

## Cancellation correction (2026-10-05)

The shared pure-PBLang `src/vector_dot.sapp` now uses Neumaier compensated
summation for scaled inner products. For query `[1,1,1]`, the vector
`[1,1e-17,-1]` has a small positive cosine. Ordinary left-to-right accumulation
previously rounded that score to zero, tying it with `[1,-1,0]` and potentially
returning the orthogonal item as top1. The correction retains the signed residual
across cancellation. Search and MMR relevance/redundancy reuse the same kernel.
Exact computed-score ties still preserve input order. No schema, descriptor,
work quota, model loading, persistence or retrieval authority changes.

This remains floating-point cosine: products can still round or underflow, and
compensation does not promise exact arithmetic or universal permutation invariance.
The regression covers six permutations of the specific cancellation fixture,
an independent 90-digit decimal oracle, MMR relevance and redundancy, existing
invalid-input behavior, the 65,536-cell boundary and actual source-hidden MCP.
The additional summation work is measured separately; no speedup is claimed.

The search kernel also fuses norm and compensated-dot accumulation into one
pass, sharing the scaled component instead of repeating its division. A direct
regression checks identical serialized scores against the separate compensated path;
MMR retains its already normalized inner-product path.

## Full top-k cutoff (2026-10-05, cycle 9)

Once the retained list contains k results, a later score at or below its tail
cannot enter the list. Search now rejects that candidate before scanning the
insertion positions. An equal score loses to the already retained earlier item,
so stable ties are preserved. Better scores still follow the original insertion
path. Every record is validated and scored first: a late duplicate ID, invalid
vector or nonfinite value still rejects the request even after top-k is full.

The compensated numerical kernel, MMR, descriptors, work quotas and result shape
are unchanged. This only removes unnecessary selection work for noncompetitive
candidates; it does not skip vector validation or approximate the cosine.
Improving-score streams may gain little or incur the extra cutoff comparison.
See `examples/vector_topk.sapp`, `tests/integration/vector_cutoff_test.sapp` and
the real MCP cutoff regression for ties, late winners and invalid tails.
