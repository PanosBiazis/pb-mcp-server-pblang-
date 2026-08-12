# Functional registry benchmark - 2026-08-12

## Scope

PBLang-native functional registry, strict schema validation, catalog status,
MCP discovery, and deterministic `text_stats` dispatch. Warm in-process samples
were collected by `bench/functional_registry_bench.sapp` on the current Linux
host. Process startup is outside this report.

## Results

| Phase | Baseline median | Optimized median | Result |
|---|---:|---:|---:|
| cached classification | n/a | 0.0007 ms | reference |
| argument validation | n/a | 0.0063 ms | reference |
| catalog status | 265.7000 ms | 0.0156 ms | about 17,000x faster |
| MCP tools/list page 1 | 0.3713 ms | 0.2539 ms | 31.6% lower |
| MCP text_stats call | 0.2238 ms | 0.2134 ms | 4.6% lower |

The optimized status mean was 0.8900 ms because the first measured sample
populated one remaining immutable cache; median and p95 (0.0227 ms) represent
the steady warm path. The registry now classifies 556 generated tools: 44
complete, 136 plan-only, 22 blocked, and 354 missing. Thirty additions are
bounded deterministic algorithm contracts; `convert_format` is an additional
bounded text-only contract with negative MCP validation tests.

After the later data-contract slice, the live registry classifies 47 complete,
136 plan-only, 22 blocked, and 351 missing tools (8.453237410071942% measured
functional completion). The historical status benchmark above is retained
unchanged rather than retroactively relabeled.

After the classification-contract slice, the current live registry classifies
49 complete, 136 plan-only, 22 blocked, and 349 missing tools
(8.81294964028777% measured functional completion).

After the MinHash slice, the current live registry classifies 51 complete,
136 plan-only, 22 blocked, and 347 missing tools (9.172661870503598% measured
functional completion).

After the task-scheduling slice, the current live registry classifies 52
complete, 136 plan-only, 22 blocked, and 346 missing tools
(9.352517985611511% measured functional completion).

After the stratified-split slice, the current live registry classifies 53
complete, 136 plan-only, 22 blocked, and 345 missing tools
(9.532374100719425% measured functional completion).

After the bootstrap slice, the current live registry classifies 54 complete,
136 plan-only, 22 blocked, and 344 missing tools (9.712230215827338% measured
functional completion).

After the Bloom-filter slice, the current live registry classifies 55 complete,
136 plan-only, 22 blocked, and 343 missing tools (9.892086330935252% measured
functional completion).

After the k-means slice, the current live registry classifies 56 complete,
136 plan-only, 22 blocked, and 342 missing tools (10.071942446043165% measured
functional completion).

After the FFT slice, the current live registry classifies 57 complete,
136 plan-only, 22 blocked, and 341 missing tools (10.251798561151078% measured
functional completion).

After the CSV-analysis slice, the current live registry classifies 58 complete,
136 plan-only, 22 blocked, and 340 missing tools (10.431654676258994% measured
functional completion).

After the JSONL-diff slice, the current live registry classifies 59 complete,
136 plan-only, 22 blocked, and 339 missing tools (10.611510791366907% measured
functional completion).

After the time-series slice, the current live registry classifies 60 complete,
136 plan-only, 22 blocked, and 338 missing tools (10.79136690647482% measured
functional completion).

After the regex-extraction slice, the current live registry classifies 61
complete, 136 plan-only, 22 blocked, and 337 missing tools
(10.971223021582734% measured functional completion).

After the JSON-flatten slice, the current live registry classifies 62 complete,
136 plan-only, 22 blocked, and 336 missing tools (11.151079136690647% measured
functional completion).

After the regex-line-filter slice, the current live registry classifies 63
complete, 136 plan-only, 22 blocked, and 335 missing tools
(11.33093525179856% measured functional completion).

After the context-compression slice, the current live registry classifies 64
complete, 136 plan-only, 22 blocked, and 334 missing tools
(11.510791366906474% measured functional completion).

After the secure file-compression slice, the current live registry classifies
65 complete, 136 plan-only, 22 blocked, and 333 missing tools
(11.690647482014388% measured functional completion).

After the code-language slice, the current live registry classifies 66
complete, 136 plan-only, 22 blocked, and 332 missing tools
(11.870503597122303% measured functional completion).

After the import-extraction slice, the current live registry classifies 67
complete, 136 plan-only, 22 blocked, and 331 missing tools
(12.050359712230216% measured functional completion).

After the complexity-analysis slice, the current live registry classifies 68
complete, 136 plan-only, 22 blocked, and 330 missing tools
(12.23021582733813% measured functional completion).

After the lexical-outline slice, the current live registry classifies 69
complete, 136 plan-only, 22 blocked, and 329 missing tools
(12.410071942446043% measured functional completion).

After the dead-code-hint slice, the current live registry classifies 70
complete, 136 plan-only, 22 blocked, and 328 missing tools
(12.589928057553957% measured functional completion).

After the first agent-bus read slice, the current live registry classifies 74
complete, 136 plan-only, 22 blocked, and 324 missing tools
(13.309352517985612% measured functional completion).

After the agent-bus query slice, the current live registry classifies 78
complete, 136 plan-only, 22 blocked, and 320 missing tools
(14.028776978417266% measured functional completion).

After the agent-bus aggregate slice, the current live registry classifies 82
complete, 136 plan-only, 22 blocked, and 316 missing tools
(14.748201438848922% measured functional completion).

## Single-snapshot coordination aggregate

`bench/agent_bus_aggregate_contract_bench.sapp` builds status, roster, topic,
and recent-message sections from one confined six-record snapshot over nine
warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| one parse plus complete coordination view | 0.2725 ms | 0.3034 ms | stable |

The result contains six messages, four sender rows, two topics, and six recent
records. Semantic tests verify topic recency ordering, first/last timestamps,
sender/receiver/kind counts, per-sender breakdown, body elision, response body
budgets, strict MCP schemas, and rejection of internal snapshot overrides.

## Single-snapshot agent-bus queries

`bench/agent_bus_query_contract_bench.sapp` derives three inboxes from one
confined six-record JSONL snapshot over nine warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| one parse plus three inbox filters | 0.1807 ms | 0.2015 ms | stable |

Correctness sentinels verify three unique identity sections and the expected
DM/broadcast counts. Semantic tests additionally cover body-only search,
case sensitivity, body elision, own-broadcast exclusion, duplicate identities,
strict inbox timestamps, inclusive thread timestamps, record-budget failure,
and MCP schema rejection. This is not a multi-tenant authorization benchmark.

## Secure agent-bus reads

`bench/agent_bus_read_contract_bench.sapp` parses a deterministic confined
JSONL fixture and selects the two newest messages newer than a strict
millisecond threshold over nine warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| confined parse, validation, and recent selection | 0.1462 ms | 0.1645 ms | stable |

Correctness sentinels verify three valid records, two malformed records, exact
UTF-8 byte versus character accounting, complete bounded scanning, and the
Linux race-resistant read boundary. The parser accepts finite non-negative
fractional millisecond timestamps because that is the current PBLang
`now_ms()` contract. This is an in-process PBLang measurement; it does not
measure process startup, concurrent writers, or network transport.

## Conservative dead-code hints

`bench/dead_code_contract_bench.sapp` builds a bounded cross-file identifier
index over 100 source files and 930,380 characters for three warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| 100 confined files / 930,380 characters | 2,297.9189 ms | 2,324.8185 ms | excellent |

The fixture reports three definitions and exactly one unreferenced candidate.
It deliberately reaches the 100-file budget and therefore reports
`scan_complete: false`; incomplete evidence is never promoted to semantic
certainty. Results are non-destructive lexical hints, not proof that removal is
safe. This is an in-process PBLang measurement and does not compare another
language.

## Language-aware lexical outline

`bench/code_outline_contract_bench.sapp` securely reads and outlines the
1,371-line, 63,323-character completion module over seven warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| confined read plus 296 structural nodes | 309.5173 ms | 314.3976 ms | excellent |

The result preserves all 296 nodes, source order, kind counts, nesting metadata,
and the Linux race-resistant boundary. It explicitly reports
`semantic_ast: false`; this is a bounded lexical outline, not a semantic parser.
This is an in-process PBLang measurement and does not compare another language.

## Lexical cyclomatic complexity

`bench/code_complexity_contract_bench.sapp` securely reads and analyzes the
1,218-line, 53,912-character completion module over seven warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| confined read plus lexical decisions | 398.0867 ms | 403.9857 ms | excellent |

The analyzer reports total complexity 501 and all 63 function records. It
removes strings and comments before counting decision occurrences and exposes
per-kind and per-function results. The result is correct and stable, but the
repeated per-line regex calls are a measured optimization target. This is an
in-process PBLang measurement and does not compare another language.

## Language-aware import extraction

`bench/code_imports_contract_bench.sapp` securely reads and scans the 996-line,
43,975-character `src/completion_tools.sapp` over nine warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| confined read plus dependency extraction | 45.6526 ms | 46.4691 ms | excellent |

Correctness sentinels verify PBLang detection, three exact dependency records,
and the Linux race-resistant read boundary. Semantic fixtures additionally
cover Python categories, Go aliases and multiline blocks, comments and quoted
false positives, detail truncation with exact totals, traversal rejection, and
MCP schema dispatch. This is an in-process PBLang measurement and does not
include startup or compare another language.

## Code-language detection

`bench/code_language_contract_bench.sapp` classifies a generated 4,000-line,
122,939-character PBLang source by extension and content over nine warm runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| extension plus 16 content scorers | 0.1602 ms | 0.1750 ms | excellent |

Correctness sentinels verify high-confidence PBLang classification, a content
score of five, and two independent syntax signals. Separate semantic cases
cover unknown extensions, extension/content conflicts, confined file reads,
path traversal, schema rejection, and MCP dispatch. This is an in-process
PBLang measurement and does not include startup or compare another language.

## Secure file compression

`bench/compress_file_contract_bench.sapp` takes a single confined snapshot of
the 623-line `src/completion_tools.sapp`, deduplicates lines, and applies
balanced head/tail compression to exactly 12,000 characters over seven warm
runs.

| Workload | Median | p95 | Stability |
|---|---:|---:|---:|
| secure read plus compression | 2.1321 ms | 2.2106 ms | excellent |

Correctness sentinels verify 27,055 source characters, all 623 selected lines,
the exact output budget, no source truncation, and the Linux race-resistant
read boundary. It is an in-process PBLang measurement and does not include
process startup or compare another language.

## Context compression

`bench/compress_context_contract_bench.sapp` deduplicates 5,000 lines and
applies balanced head/tail compression to an exact 12,000-character ceiling
over seven warm runs.

| Workload | Median | p95 | Peak RSS | Stability |
|---|---:|---:|---:|---|
| 5,000 lines / 4,001 unique | 9.0342 ms | 14.6801 ms | 20,260 KiB | unstable |

The result verifies the exact input-line, processed-line, output-character, and
truncation metadata. Because the sample is unstable, it is recorded as a local
observation rather than a stable performance claim. It is an in-process PBLang
measurement and does not include process startup or compare another language.

## Regex line filtering

`bench/compress_regex_contract_bench.sapp` filters 6,000 repeated log lines,
including 600 matching debug records, over seven warm runs. The fixture remains
inside the public 200,000-character input ceiling.

| Workload | Median | p95 | Peak RSS | Stability |
|---|---:|---:|---:|---|
| 6,000 lines / 600 removed | 4.0933 ms | 4.6516 ms | 20,280 KiB | stable |

The result verifies exact input, kept, and dropped counts. It is an in-process
PBLang measurement, not a cross-language benchmark.

## JSON flattening

`bench/json_flatten_contract_bench.sapp` parses 10,000 nested source objects
and produces 20,000 scalar entries over seven warm runs.

| Workload | Median | p95 | Peak RSS | Stability |
|---|---:|---:|---:|---|
| 10,000 objects / 20,000 output entries | 107.3191 ms | 109.6069 ms | 45,840 KiB | excellent |

The fixture verifies the first and last values. This is an in-process PBLang
measurement and does not include process startup or compare another language.

## Regex extraction

`bench/regex_extract_contract_bench.sapp` extracts 10,000 IPv4 matches from
10,000 lines over five warm runs. Both paths use the same PBLang runtime's
RE2-style engine and preserve exact match counts.

| Implementation | Median | p95 | Peak RSS | Stability |
|---|---:|---:|---:|---|
| previous per-line compile | 1,208.7327 ms | 1,231.9906 ms | 23,724 KiB | excellent |
| single-compile line-safe scan | 65.7668 ms | 67.8760 ms | 26,400 KiB | excellent |

Median latency is `18.38x` lower. The optimized path deliberately falls back
for patterns containing newline-capable tokens or CRLF input; this benchmark is
an in-process implementation comparison, not a cross-language claim.

## Time-series anomaly detection

`bench/timeseries_detect_contract_bench.sapp` processes 100,000 finite samples
with a 512-sample rolling window over five warm runs. Ten deterministic spikes
are injected and detected on every run.

| Implementation | Median | p95 | Peak RSS | Stability |
|---|---:|---:|---:|---|
| sliding population Welford | 219.6626 ms | 228.3757 ms | 18,640 KiB | excellent |

This is an in-process PBLang measurement. It does not include compiler or
process startup and is not a cross-language performance claim.

## Algorithm optimization

`bench/algorithm_contract_bench.sapp` compares both implementations in one
warm PBLang process using 3,000 values, a 1,000-value window, and seven runs:

| Implementation | Median | p95 | Stability |
|---|---:|---:|---|
| previous nested window | 397.5054 ms | 400.7635 ms | excellent |
| rolling sum | 1.8889 ms | 1.9312 ms | excellent |

Median speedup is 210.44x. This is an implementation comparison, not a
cross-language benchmark.

The same benchmark compares the former allocate-and-sort rolling statistics
with the sliding-Welford and monotonic-queue implementation over 1,200 values, a
400-value window, and five runs:

| Implementation | Median | p95 | Stability |
|---|---:|---:|---|
| previous allocate and sort | 174.7166 ms | 176.0586 ms | excellent |
| linear rolling state | 4.5508 ms | 4.7842 ms | excellent |

Median speedup is 38.39x. Both paths calculate the same population-statistics
workload in one warm PBLang process.

## Graph contracts

`bench/graph_contract_bench.sapp` exercises 256 nodes and 3,960 directed edges,
near the public 4,096-edge contract limit, over seven warm runs:

| Operation | Median | p95 |
|---|---:|---:|
| deterministic Dijkstra plus path | 28.9705 ms | 30.0231 ms |
| deterministic topological sort | 6.0349 ms | 6.2702 ms |
| deterministic DFS | 3.7058 ms | 3.8804 ms |

The shortest-path check returned distance 16 and a valid 17-node path from
`n0` through `n255`. These are bounded in-process PBLang measurements.

## Text and math contracts

`bench/text_math_contract_bench.sapp` runs five warm iterations of each bounded
public contract:

| Operation | Workload | Median | p95 | Stability |
|---|---:|---:|---:|---|
| map-backed n-gram Jaccard | 2,500 characters | 7.7249 ms | 7.7646 ms | excellent |
| numeric cosine | 10,000 dimensions | 25.0256 ms | 25.1187 ms | excellent |
| exact Unicode Levenshtein | 256 x 256 cells | 95.2825 ms | 95.8350 ms | excellent |
| native SHA-256 | 160,000 UTF-8 bytes | 0.4780 ms | 0.8887 ms | unstable |

All correctness sentinels passed. The SHA-256 sample contains one outlier, so
its median is recorded as a local observation rather than a stable performance
claim. This benchmark does not compare other languages.

## Stable paired statistics

`bench/statistics_contract_bench.sapp` exercises the public 10,000-pair limit
over five warm iterations:

| Operation | Median | p95 | Stability |
|---|---:|---:|---|
| online Pearson | 26.9465 ms | 27.0673 ms | excellent |
| online OLS regression | 27.0554 ms | 27.1752 ms | excellent |
| tie-aware Spearman | 302.5706 ms | 307.4252 ms | excellent |

Correctness sentinels reported Pearson `0.9999999733`, Spearman `0.9999999829`,
OLS slope `3.0000002699`, and r-squared `0.9999999467` for large-offset noisy
data. The first near-limit Spearman run exposed an out-of-bounds rank write for
non-sorted original indices. The implementation now preallocates rank slots and
the semantic suite includes that exact regression case.

## Validated matrix operations

`bench/matrix_contract_bench.sapp` measures five warm iterations after strict
shape and finite-value validation:

| Operation | Workload | Median | p95 | Stability |
|---|---:|---:|---:|---|
| multiplication | 32 x 32 | 9.1104 ms | 9.2738 ms | excellent |
| partial-pivot determinant | 12 x 12 | 0.4277 ms | 0.4443 ms | excellent |
| partial-pivot inverse | 12 x 12 | 1.0073 ms | 1.0133 ms | excellent |

Correctness sentinels verify result shapes and non-singular outputs. Dedicated
semantic cases cover row-pivot inverse, jagged rows, missing or incompatible
matrix B, non-square determinant, and singular inverse.

## Dataset preparation contracts

`bench/data_contract_bench.sapp` measures five warm iterations of bounded
Unicode chunking, exact duplicate quality analysis, and label statistics:

| Operation | Workload | Median | p95 | Stability |
|---|---:|---:|---:|---|
| Unicode chunks | 120,000 characters | 18.1885 ms | 18.2892 ms | excellent |
| dataset quality | 10,000 records | 157.6870 ms | 161.3014 ms | excellent |
| label distribution | 10,000 labels / 100 classes | 7.6130 ms | 7.8956 ms | excellent |

The quality workload contains 999 exact duplicate records. SHA-256 narrows
candidate buckets, but every candidate is still compared with its source text
before grouping; outputs expose only hashes, counts, and bounded sample indices.
Chunking returned 134 complete Unicode windows without truncation. These are
warm in-process PBLang measurements, not cross-language results.

## Classification contracts

`bench/classification_contract_bench.sapp` measures five warm iterations:

| Operation | Workload | Median | p95 | Stability |
|---|---:|---:|---:|---|
| dense confusion matrix | 10,000 samples / 100 classes | 21.9836 ms | 22.2491 ms | excellent |
| tie-aware rank ROC-AUC | 10,000 samples | 184.2310 ms | 185.4247 ms | excellent |

Correctness sentinels report 0.8 accuracy and AUC 0.501 for the deterministic
near-limit fixtures. Regression cases separately verify canonical AUC 0.75,
average-rank ties, dense matrix cells, macro/weighted metrics, malformed labels,
length mismatch, and undefined single-class AUC.

## MinHash contracts

`bench/minhash_contract_bench.sapp` measures five warm iterations:

| Operation | Workload | Median | p95 | Stability |
|---|---:|---:|---:|---|
| 64-hash signature | 18,890 chars / 5,222 unique shingles | 314.3267 ms | 315.0741 ms | excellent |
| exact shingle Jaccard | 2 x 18,890 chars | 458.0042 ms | 461.9624 ms | excellent |

The exact fixture reports 4,719 shared shingles, 5,222 union shingles, and
similarity 0.9036767522. These times are honest optimization baselines: map and
Unicode-slice overhead remain material even though the output and work are
strictly bounded.

## Task scheduling contract

`bench/task_schedule_contract_bench.sapp` exercises the public 2,000-task cap
with 2,496 dependency edges over five warm runs:

| Operation | Median | p95 | Stability |
|---|---:|---:|---|
| deterministic earliest-start DAG schedule | 26.8462 ms | 27.9074 ms | excellent |

The correctness sentinel reports all 2,000 tasks, makespan 3,999, and an order
from `task-0` through `task-1999`. Dedicated negative tests cover duplicate
IDs/edges, unknown dependencies, malformed durations, and cycles.

## Stratified split contract

`bench/stratified_split_contract_bench.sapp` splits 10,000 samples across 100
classes with ratio 0.2 over five warm runs:

| Operation | Median | p95 | Stability |
|---|---:|---:|---|
| seeded per-class split | 202.8955 ms | 206.5339 ms | excellent |

The sentinel reports 8,000 training and 2,000 validation indices, with exactly
20 validation members in every 100-member class. Regression cases cover seed
determinism/change, ratio 0/1 boundaries, malformed labels, and out-of-range
ratios.

## Bootstrap mean interval contract

`bench/bootstrap_contract_bench.sapp` runs the maximum two-million-draw budget
(1,000 values x 2,000 samples) for five warm iterations:

| Operation | Median | p95 | Stability |
|---|---:|---:|---|
| deterministic percentile bootstrap | 1005.0278 ms | 1007.5146 ms | excellent |

The fixture observed mean is -0.455 and the 95% interval is approximately
[-2.19535, 1.24615]. This is intentionally documented as a bounded batch-path
baseline; it is not presented as interactive latency.

## Bloom filter contract

`bench/bloom_contract_bench.sapp` builds and queries a 100,000-bit filter over
10,000 distinct strings with 16 deterministic hashes for five warm iterations:

| Operation | Median | p95 | Stability |
|---|---:|---:|---|
| build | 267.0554 ms | 267.8798 ms | excellent |
| query | 165.1846 ms | 166.6750 ms | excellent |

The sentinel reports 62,333 set bits and confirms inserted-item membership.
Regression cases additionally cover deterministic builds, non-member behavior,
legacy response compatibility, malformed operations/items, and all public
memory/work limits.

## K-means contract

`bench/kmeans_contract_bench.sapp` clusters 5,000 four-dimensional points into
eight groups over five warm runs:

| Operation | Median | p95 | Stability |
|---|---:|---:|---|
| deterministic Lloyd k-means | 134.8132 ms | 135.1944 ms | excellent |

The sentinel converges in two iterations with inertia 260,043.7888. Focused
regressions cover exact separated clusters, deterministic repeats, tie-breaking,
empty-cluster handling, jagged/non-numeric matrices, invalid `k`, and the
50,000,000 distance-component work ceiling.

## FFT contract

`bench/fft_contract_bench.sapp` transforms a two-tone, 16,384-sample real signal
over five warm runs:

| Operation | Median | p95 | Stability |
|---|---:|---:|---|
| radix-2 Cooley-Tukey FFT | 132.7715 ms | 133.6070 ms | excellent |

The generated tones have normalized magnitudes 0.4999992 and 0.2499996 at bins
17 and 211. Focused tests additionally cover impulse spectra, sine-bin
selectivity, non-power-of-two exact DFT, malformed samples, and quadratic-work
rejection.

## CSV analysis contract

`bench/csv_contract_bench.sapp` analyzes 10,000 rows by eight columns with
quoted commas and escaped quotes over five warm runs:

| Operation | Median | p95 | Peak process RSS | Stability |
|---|---:|---:|---:|---|
| bounded RFC-aware CSV analysis | 770.2507 ms | 773.2126 ms | 176,624 KiB | excellent |

The prior quoted parser exceeded the 30-second benchmark timeout. The linear
UTF-8 byte scan is therefore at least 38.95x faster on this fixture. The
correctness sentinel reports all 10,000 rows, eight columns, numeric/string
inference, three preview records, and no truncation. Dedicated regressions cover
embedded newlines, escaped quotes, Unicode, CRLF, duplicate headers, row shape,
unterminated/misplaced quotes, bare CR, public schema validation, and legacy
response compatibility.

## JSONL diff contract

`bench/jsonl_diff_contract_bench.sapp` compares two 10,000-record streams by a
typed `id` key over five warm runs. Ten records change and all other records are
deeply equal despite field-order differences:

| Operation | Median | p95 | Peak process RSS | Stability |
|---|---:|---:|---:|---|
| deterministic key-indexed JSONL diff | 229.5354 ms | 240.0575 ms | 91,820 KiB | excellent |

The sentinel reports ten modified, 9,990 unchanged, zero added, and zero removed
records. Focused regressions cover positional mode, deterministic ordering,
typed key identity, malformed/non-object records, missing/duplicate/composite
keys, bounded detail truncation with exact aggregate counts, unknown arguments,
and public MCP routing.

The 3,000-line native `array_sort` conversion path has a `2.6848 ms` median and
`2.7519 ms` p95 over seven runs, with excellent stability. The previous
insertion implementation is recorded as `runtime_error`, because PBLang string
ordering via `>` is invalid; no artificial baseline timing is reported.

## Reproduction

```sh
../pblang/target/release/pblang --lock .
../pblang/target/release/pblang run bench/functional_registry_bench.sapp --allow-all
../pblang/target/release/pblang run bench/algorithm_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/convert_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/graph_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/text_math_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/statistics_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/matrix_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/data_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/classification_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/minhash_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/task_schedule_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/stratified_split_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/bootstrap_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/bloom_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/kmeans_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/fft_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/csv_contract_bench.sapp --allow-all
../pblang/target/release/pblang run bench/jsonl_diff_contract_bench.sapp --allow-all
PBLANG_TEST_MAX_JOBS=2 PBLANG_TEST_WORKER_MB=768 \
  ../pblang/target/release/pblang test semantics --timings --slow 20
```

No comparison with another programming language is claimed by this benchmark.
