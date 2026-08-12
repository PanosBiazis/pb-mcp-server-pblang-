# PB MCP functional benchmark

Run from `products/pb-mcp-server` with the current workspace compiler:

```sh
../pblang/target/release/pblang --lock .
../pblang/target/release/pblang run bench/functional_registry_bench.sapp --allow-all
```

The benchmark reports warm in-process latency for cached classification,
argument validation, full status calculation, first-page MCP discovery, and a
deterministic MCP tool call. Results include median, p90, p95, p99, MAD, IQR,
coefficient of variation, and outlier count through `stdlib:benchmark.sapp`.

Run process-level cold startup separately; do not combine it with these warm
samples. Record the PBLang binary hash, OS, CPU, and available memory when using
results for release comparisons.

The algorithm benchmark compares the previous nested-window moving average
against the replacement rolling-sum implementation in the same PBLang process:

```sh
../pblang/target/release/pblang run bench/algorithm_contract_bench.sapp --allow-all
```

The conversion benchmark measures the current `array_sort` implementation over
3,000 lines. It explicitly records the former string-comparison implementation
as a runtime-error baseline rather than assigning it a misleading timing:

```sh
../pblang/target/release/pblang run bench/convert_contract_bench.sapp --allow-all
```

The agent-bus read benchmark measures a confined JSONL snapshot, validation,
strict timestamp filtering, and bounded recent-message selection:

```sh
../pblang/target/release/pblang run bench/agent_bus_read_contract_bench.sapp --allow-all
```

It uses a deterministic fixture and does not measure append contention,
cross-process locking, network transport, or process startup.

The query benchmark derives three deduplicated inboxes from one confined bus
snapshot, including DM/broadcast and strict incremental timestamp filtering:

```sh
../pblang/target/release/pblang run bench/agent_bus_query_contract_bench.sapp --allow-all
```

This benchmark measures read/filter cost only. It does not establish
session-bound identity authorization or multi-process writer safety.

The aggregate benchmark builds status, sender activity, topics, and a bounded
recent window from one immutable bus snapshot:

```sh
../pblang/target/release/pblang run bench/agent_bus_aggregate_contract_bench.sapp --allow-all
```

It verifies snapshot consistency and aggregate counts; it does not measure
concurrent append locking or remote transport.

The model-network protocol benchmark measures one complete trusted-cluster
request/answer/review round with canonical envelopes, HMAC authentication,
expiry and replay checks, quorum resolution, and capability intersection:

```sh
../pblang/target/release/pblang run bench/model_network_protocol_contract_bench.sapp --allow-all
```

It does not measure inference or transport and does not establish public
federated identity security. Shared HMAC keys remain internal; the public
network adapter is fail-closed until PBLang has audited asymmetric signing and
server-owned key storage.

The file scanner benchmark measures a confined, component-no-follow directory
walk, bounded binary snapshots, native PBLang SHA-256, and exact duplicate
grouping over a deterministic three-file fixture:

```sh
../pblang/target/release/pblang run bench/file_scan_contract_bench.sapp --allow-all
```

It runs only in a trusted profile and measures neither concurrent mutation nor
unbounded trees. Budget exhaustion is reported as `scan_complete=false`.

The file-crypto benchmark measures the verified warm native-PBLang C99 worker
over a deterministic 4 KiB payload. It reports three samples each for
PBKDF2-HMAC-SHA256 (210,000 rounds) plus AES-256-GCM encryption and decryption,
and verifies the final SHA-256 round trip:

```sh
../pblang/target/release/pblang run bench/file_crypto_contract_bench.sapp --allow-all
```

The lazy first worker build is intentionally excluded from the distributions;
measure it separately with `tools/pbbuild.sapp` when evaluating build latency.

The file-signature benchmark measures one exact Rust-compatible double-SHA256
key derivation, binary HMAC-SHA256, atomic confined `.sig` publication, and
constant-time verification:

```sh
../pblang/target/release/pblang run bench/file_signature_contract_bench.sapp --allow-all
```

The benchmark fixture contains no secret. Production callers must supply their
own strong passphrase through a secret channel; the tool never logs it.

The file-stats benchmark measures a full bounded prefix snapshot and byte scan,
single-file descriptor metadata, and a maximum-size 30-path metadata batch
through the same held no-follow boundary used by the public MCP tools:

```sh
../pblang/target/release/pblang run bench/file_stats_contract_bench.sapp --allow-all
```

The reproducible fixture is a deterministic 64 KiB binary file and the measured
prefix is 32 KiB. Current verified medians are `8.8062 ms` for the 32 KiB
prefix, `0.6956 ms` for one descriptor metadata record, and `17.5410 ms` for a
30-path batch. The single-record distribution is scheduling-sensitive and was
reported unstable; the prefix and batch distributions were stable. It includes memfd snapshot
creation, line/NUL scanning, UTF-8 and base64 previews, and result construction.
It does not measure process startup, cold filesystem cache, or concurrent
mutation.

The repository-content benchmark measures a complete immutable local Git read:
ref resolution to a full commit OID, blob type and one-megabyte size checks, and
bounded blob retrieval while the repository and `.git` directories remain held
through descriptor paths:

```sh
../pblang/target/release/pblang run bench/repository_content_contract_bench.sapp --allow-all
```

Nine warm runs on the current host measured a `5.5137 ms` median and `5.7122 ms`
p95. The benchmark includes four bounded argv-only Git subprocesses. It does
not measure cold filesystem cache, remote transport, linked worktrees, or
working-tree reads.

The checksum benchmark hashes the same immutable 64 KiB binary snapshot with
pure-PBLang SHA-256 and BLAKE3:

```sh
../pblang/target/release/pblang run bench/checksum_contract_bench.sapp --allow-all
```

Seven warm runs measured `834.5356 ms` median SHA-256 and `524.6211 ms` median
BLAKE3 with excellent stability. This is an honest safety-first baseline: it
includes descriptor traversal, memfd snapshot creation and one-shot VM digest
allocation. It does not claim high-throughput file hashing yet.

The unified-diff benchmark compares 400 deterministic lines with six separated
replacements using the same bounded PBLang LCS/hunk renderer as the trusted
tool:

```sh
../pblang/target/release/pblang run bench/sandbox_diff_contract_bench.sapp --allow-all
```

Seven warm runs measured a `120.1216 ms` median and `122.5533 ms` p95 with
`2.17%` CV. The correctness gate requires 12 edit operations, six hunks, and a
664-character unified diff. This measures text mode only; descriptor traversal
and immutable file snapshots are covered by the semantic contract test.

The trusted file-watch benchmark measures an unchanged immutable content
snapshot around a configured 100 ms polling interval:

```sh
../pblang/target/release/pblang run bench/sandbox_file_watch_contract_bench.sapp --allow-all
```

Five warm runs measured a `102.2542 ms` median and `102.3878 ms` p95 with
`0.088%` CV. The roughly `2.25 ms` median overhead includes two confined
descriptor snapshots and two SHA-256 digests. Trigger execution is covered by
the semantic contract and intentionally excluded from this no-change latency
measurement.
