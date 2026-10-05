# Diverse context selection

`ai_vector_diversify` and `src/vector_search.sapp::diversify` implement greedy MMR
in independently written PBLang. They operate on supplied vectors and return IDs
and scores; no text retrieval, embedding generation, model loading, persistence
or network access occurs. The general idea is described in
[LangChain's MMR API](https://reference.langchain.com/python/langchain-core/vectorstores/base/VectorStore/max_marginal_relevance_search);
no external implementation was copied or installed.

## Contract

All fields are required; unknown fields fail.

| Field | Meaning |
| --- | --- |
| `query` | Nonzero numeric vector, width 1–1024 |
| `items` | Up to 4096 objects with unique `id` and matching-width `vector` only |
| `top_k` | Integer 1–100; output count is min(top_k, candidate count) |
| `relevance_weight` | Finite number 0–1, higher means more relevance |

IDs contain 1–128 Unicode scalars. Every vector must be nonzero, with finite
coordinates within ±10^12; booleans fail. Max-absolute scaling before normalization
handles tiny values without squaring their original magnitude. Input is unchanged.
Candidate cells N*width may not exceed 65536, and N*width*min(top_k,N) may not
exceed 1048576. These are MCP-operation bounds, not language/compiler limits.

The first result always has the highest query cosine, including at weight zero.
Subsequent results maximize:

```
weight * cosine(query, candidate)
  - (1 - weight) * max(cosine(candidate, already_selected))
```

Exact computed-score ties preserve input order. Weight one uses relevance only;
weight zero emphasizes diversity after the seed. Negative cosine is preserved:
strong diversity can select an item opposed to the query. This is a greedy
heuristic, not an optimal subset or semantic-quality guarantee. Near ties may
order differently across floating-point backends.

Each result contains `id`, `relevance`, `redundancy`, `selection_score`. For the
seed, redundancy is null and selection_score is weight*relevance; selection still
uses the explicit seed rule. Scores are not probabilities or confidence. IDs
remain untrusted caller data, never instructions or proof of document access.

`examples/diverse_context.sapp` feeds selected IDs into the existing explicit-cost
context planner. Callers must supply tokenizer-derived costs, maintain document
version bindings and separately authorize later retrieval/model calls.

## Resources

The selector normalizes candidates once and caches one maximum redundancy per
candidate, avoiding a full N-by-N similarity matrix. For K=min(top_k,N)>=1,
candidate-to-selected comparisons are `(K-1)*N-K*(K-1)/2`; for K=0 they are zero.
Work is O(N*K*width), storage O(N*width+N+K). This is an algorithm property, not
a measured speedup over an older PB-MCP implementation.

`bench/vector_diversify.sapp::run(N,width,K,repeats)` uses fixed synthetic inputs.
Fresh Linux x86_64 processes, two warmups and seven samples, alternating case
order, include imports, input construction, repeated calls and checks. All effects
except imports are denied. Raw samples and source/runtime hashes are in
`bench/results/2026-09-20-vector-diversify/measurements.json`.

| N / width / K / calls | Median CPU ms | p95 CPU ms | Median wall ms | p95 wall ms | Median / p95 RSS KiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 / 8 / 6 / 10 | 10.396 | 14.108 | 10.646 | 14.401 | 19560 / 19560 |
| 256 / 16 / 16 / 2 | 44.063 | 45.698 | 44.254 | 46.152 | 19560 / 19560 |

These are per-process measurements, not single-request latency. There is no
equivalent previous baseline, RAM-saving or zero-overhead claim. MCP encoding,
model execution, GPU/NPU, devices and other OSes were not benchmarked.

## Validation and installation

12 focused suites pass: new direct/self-hosted selection, existing vector,
context/chunk/fusion/neural/AST operations and general catalog/schema/router/MCP
integration. Cases include duplicate vectors/IDs, negative cosine, tiny values,
ties, preserved inputs, empty input, malformed requests and exact/overflow work
admission. Ten touched code/test/example files pass lint (warnings remain); the
vector module also passes the self-hosted frontend check.

64 independently recomputed numeric references match actual guarded stdio MCP
calls: IDs exactly and scores within 10^-11. Six refusals, fixed-error privacy,
recovery and chunk-tool regression pass. All 245 existing transport/package tests
pass, including local fixture-server checks. No external provider or EnterpriseOrg
server was used.

The general-registry staging fixture needed its nested dependency/lock spelling
adapted to the retained resolver's caller-CWD behavior. This is a fixture workaround,
not a resolver fix. The installed fixed closure has no such nested package; its
release lock is repository-relative.

Codex's offline profile now uses tested 15-file manifest
`3bd6c7bd718fcbe1fd4a036e43bd7b99ebafb4f1b9fa8d75184ba939820dacf3`, with 14 tools.
Installation reuses the verified 33,448,472-byte runtime by hard link, preserves
other configuration and does not restart the desktop broker. Stdio discovery and
calls were verified; a running conversation may need reconnect/reload.

This computation adds no polyglot block or dependency. The existing stdio/process
guard and retained host remain foreign boundaries. Full PBLang-only server,
HTTPS, Rust/AI parity, desktop broker, general memory cleanup and wider platform
verification remain open. See [local intake and backlog](IDEA_INTAKE_2026-09-20.md).

The [2026-10-05 cancellation correction](VECTOR_SEARCH.md#cancellation-correction-2026-10-05)
uses the same compensated inner-product kernel for query relevance and candidate
redundancy. A small positive similarity must not become an artificial zero tie:
this can change both the initial seed and later diversity choices. API and work
limits remain unchanged; floating-point/exactness limitations remain explicit.

### Already-normalized dot products

The internal MMR cosine path uses `vector_dot.unit` after `_unit` normalizes
both operands. It retains the same Neumaier accumulation order as
`scaled(left, right, 1)` while omitting the redundant per-component division
by one. Input validation, work quotas, ties, selection scores and
`pair_comparisons` are unchanged. This is still floating-point arithmetic:
compensation does not recover underflowed products or promise exact results.
Native regression tests compare serialized results with the previous scaled
kernel across cancellation permutations and signed-zero/underflow cases;
source-hidden MCP tests separately check cancellation against a Decimal oracle.

A bounded Linux comparison of the installed compensated kernel and this path
used the existing 256-item, 16-dimension, top-16 workload (weight 0.5), five
alternating request pairs, and identical full MCP results. Median elapsed
request time was 45.172 ms before and 45.344 ms after (3/5 pairs faster).
This removes 63,616 divisions by one in that workload but does **not** establish
a practical speedup. Search control workloads were mixed, including a higher
median for the unchanged 4,096-item search path; these measurements are not a
universal performance claim or evidence that the earlier compensation cost
has been recovered.
