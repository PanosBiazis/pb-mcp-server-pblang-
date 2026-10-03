# PB MCP functional benchmark

The MCP interoperability benchmark measures deterministic catalog diff and
tool ranking over 256 descriptors without filesystem, process, model, or
network effects:

```sh
../pblang/target/release/pblang run bench/mcp_interop_bench.sapp --allow-all
```

It verifies the result on every sample and reports median and p95 latency
separately for catalog comparison and ranking.

`document_qr_bench.sapp` measures warm bounded README extraction, native Q-level
QR encoding, and PNG rendering. It performs five warm-up iterations and emits
run counts plus median/min/max milliseconds as JSON:

```sh
../pblang/target/release/pblang run bench/document_qr_bench.sapp --allow-all
```

Run from `products/pb-mcp-server` with the current workspace compiler:

```sh
../pblang/target/release/pblang --lock .
../pblang/target/release/pblang run bench/functional_registry_bench.sapp --allow-all
```

The latest trusted terminal migration and registry measurements are recorded
in `bench/results/2026-08-12-terminal-registry/REPORT.md`.

The SQLite read benchmark creates one deterministic 200-row database and
measures a 100-row query separately from schema inspection. Each sample includes
the stable descriptor snapshot, private worker startup, descriptor capability
handoff, query-only SQLite execution, unlink-before-query, and verified process-
group cleanup:

```sh
../pblang/target/release/pblang run \
  bench/sqlite_read_contract_bench.sapp --allow-all
```

Current host evidence is recorded in
`bench/results/2026-08-13-sqlite-read/REPORT.md`. This is an isolation-path
regression benchmark, not an in-process SQLite throughput benchmark.

SQLite mutation has a separate benchmark because its security contract includes
read snapshot, private transaction execution, optimistic conflict recheck,
atomic publication, and post-publication digest verification:

```sh
PB_NETWORK_PROFILE=local PB_DB_WRITE_ENABLE=1 \
  ../pblang/target/release/pblang run \
  bench/sqlite_exec_contract_bench.sapp --allow-all
```

Current evidence is in
`bench/results/2026-08-13-sqlite-exec/REPORT.md`.

The OpenSSH policy benchmark measures deterministic construction of the
hardened SSH/SFTP adapter status without starting a process or network flow:

```sh
../pblang/target/release/pblang run bench/openssh_policy_bench.sapp --allow-all
```

Twenty warm samples of 200 constructions measured `0.396917 ms` median and
`0.403728 ms` p95 per construction. Real strict SSH, binary SFTP transfer,
no-replace publication and cleanup are covered by the isolated-server semantic
test. See `bench/results/2026-08-13-secure-openssh/REPORT.md`.

Authenticated HTTP admission overhead can be reproduced with:

```sh
../pblang/target/release/pblang run bench/http_admission_bench.sapp --allow-all
```

Trusted bounded system probes require the same explicit process policy as the
runtime tools:

```sh
PB_TERMINAL_ENABLE=1 PB_TERMINAL_ALLOW=ps,df,uname,lscpu,free \
  ../pblang/target/release/pblang run bench/system_probe_stages.sapp --allow-all
```

The read-only Git benchmark exercises the clean-environment, descriptor-bound
executor and the exact production argv policy. It requires no general terminal
capability or allowlist:

```sh
../pblang/target/release/pblang run bench/git_readonly_stages.sapp --allow-all
```

Current evidence and the dependency-wide analyzer boundary are recorded in
`bench/results/2026-08-12-git-readonly/REPORT.md`.

The benchmark reports warm in-process latency for cached classification,
argument validation, full status calculation, first-page MCP discovery, and a
deterministic MCP tool call. Results include median, p90, p95, p99, MAD, IQR,
coefficient of variation, and outlier count through `stdlib:benchmark.sapp`.

Run process-level cold startup separately; do not combine it with these warm
samples. Record the PBLang binary hash, OS, CPU, and available memory when using
results for release comparisons.

The PBLang IAM benchmark builds one 513-user organization and measures the hot
authorization path separately from deterministic member listing:

```sh
../pblang/target/release/pblang run bench/identity_contract_bench.sapp --allow-all
```

The original implementation redundantly counted the whole user and
organization maps on every authorization call. Moving structural capacity
validation to the load/publication boundary reduced 512 authorization checks
from `221.3335 ms` median to `37.3557 ms`, a `5.93x` speedup or `83.12%` lower
median latency. The retained run classified authorization as `excellent`
(`0.80%` CV) and measured deterministic listing of 513 members at `0.7607 ms`
median (`excellent`, `4.63%` CV). These are warm in-process policy measurements,
not HTTP authentication or disk-persistence benchmarks.

The chart benchmark measures three pure in-process workloads with correctness
checks: a signed 200-bar responsive SVG, a 1,000-point line SVG, and an escaped
250-node/249-edge Graphviz DOT graph. It starts no renderer or external process:

```sh
../pblang/target/release/pblang run bench/chart_contract_bench.sapp --allow-all
```

This is a regression benchmark for deterministic serialization and scaling,
not a browser-paint or Graphviz-layout benchmark.

The log benchmark measures bounded descriptor-held processing of one
deterministic 3,000-line fixture. It separates level summary, regex search, and
normalized error clustering and starts no external process:

```sh
PB_NETWORK_PROFILE=local PB_LOG_ACCESS_ENABLE=1 \
  ../pblang/target/release/pblang run bench/log_contract_bench.sapp --allow-all
```

This is a warm parser/regression benchmark. It includes a fresh immutable file
snapshot in every sample, but excludes cold process startup, export writes, and
concurrent file mutation.

The dependency-audit benchmark measures descriptor-confined discovery and
parsing of one deterministic Cargo manifest/lock pair with 50 components plus
matching against an explicit empty advisory snapshot:

```sh
PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/dependency_audit_contract_bench.sapp --allow-all
```

It executes no package manager, subprocess, or network request. It is therefore
a regression benchmark for the native policy/snapshot engine, not a benchmark
of online RustSec, npm, PyPI, or other advisory services.
Current host evidence is in
`bench/results/2026-08-13-dependency-audit/REPORT.md`.

The malware scanner benchmark measures real YARA process startup and one
generated literal-rule match over a sealed, kernel-memory-backed target:

```sh
PB_NETWORK_PROFILE=local PB_PROTECT_SCAN_ENABLE=1 \
  ../pblang/target/release/pblang run \
  bench/malware_scan_contract_bench.sapp --allow-all
```

ClamAV is intentionally excluded from repeated benchmark samples because each
invocation reloads its signature database. The one-shot file/directory release
lane, exact commands, host metadata, and current measurements are recorded in
`bench/results/2026-08-13-malware-scanners/REPORT.md`.

The codebase benchmark separates one-pass descriptor inventory, extension/byte
summary, and binary-safe prefix SHA-256 over a deterministic 120-file fixture:

```sh
PB_NETWORK_PROFILE=local PB_CODEBASE_READ_ENABLE=1 \
  ../pblang/target/release/pblang run \
  bench/codebase_contract_bench.sapp --allow-all
```

The integrity benchmark measures binary-safe descriptor snapshots plus pure
PBLang SHA-256 over 16 deterministic 1 KiB files. Generation and exact-manifest
verification are reported separately:

```sh
PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/integrity_contract_bench.sapp --allow-all
```

No subprocess or text transcoding is involved. The benchmark does not model
large-file streaming because the current integrity contract deliberately caps
each immutable snapshot at 4 MiB.

The conversion benchmark measures strict UTF-8 to UTF-16LE transcoding and a
4 KiB descriptor-confined binary hexdump independently:

```sh
../pblang/target/release/pblang run bench/convert_binary_bench.sapp --allow-all
```

All three workloads run through PBLang and include correctness sentinels in
every sample. The hexdump and 250-entry ZIP-list timings include fresh held-
descriptor snapshots; the transcoding timing includes exact hex and Base64
binary-envelope creation. ZIP/TAR/TGZ parsing itself is pure PBLang.
Current stage evidence and the measured binary-hash bottleneck are in
`bench/results/2026-08-13-integrity/REPORT.md`.

The archive extraction benchmark measures the complete ZIP transaction for 100
files: bounded descriptor read, central/local-header validation, decompression
and CRC verification before mutation, exclusive staging, per-file atomic
no-replace writes, and one atomic destination publication. Cleanup is outside
the timed region:

```sh
PB_NETWORK_PROFILE=local PB_CONVERT_WRITE_ENABLE=1 \
  ../pblang/target/release/pblang run bench/archive_extract_bench.sapp --allow-all
```

This is a warm local-filesystem regression benchmark. It does not represent
cold storage, network filesystems, or encrypted archives, which are rejected.
Seven measured transactions on the current host produced a `79.7781 ms` median,
`83.0337 ms` p95, and `2.00%` CV (`excellent`). Each transaction published 100
verified files; fixture generation and cleanup were outside the timed region.

The native GZIP benchmark measures deterministic pure-PBLang compression and
strict single-member decompression independently over an 8 KiB UTF-8 payload:

```sh
../pblang/target/release/pblang run bench/gzip_base64_bench.sapp --allow-all
```

Every sample checks byte-exact round trip and canonical Base64. It excludes MCP
transport, cold process startup and filesystem input so codec regressions remain
separable from server/import overhead. Seven current-host runs over 8,280 input
bytes measured `52.7368 ms` median compression and `10.7266 ms` median strict
decompression; both distributions were `excellent`. The encoder is therefore a
measured optimization target rather than an unsubstantiated speed claim.

The media inspection benchmark measures 100 descriptor-held native-PBLang PNG
or WAV metadata reads per warm sample, including the bounded memfd snapshot and
metadata parser but no external process:

```sh
../pblang/target/release/pblang run bench/media_info_contract_bench.sapp --allow-all
```

It is a regression benchmark for the current implementation, not an equivalent
comparison with `ffprobe` or ImageMagick. Deep codec/container decoding remains
outside this benchmark. Current host results and scope are recorded in
`bench/results/2026-08-13-media-info/REPORT.md`.

The image-pipeline benchmark measures three warm PBLang-native RGBA transform
chains and three PNG encode/decode round trips per sample over a 16x16 fixture:

```sh
../pblang/target/release/pblang run bench/image_pipeline_bench.sapp --allow-all
```

Seven retained samples measured `3.0225 ms` median and `3.1293 ms` p95 per
transform operation, plus `27.8309 ms` median and `28.2688 ms` p95 per PNG
round trip. Both distributions were `excellent`. This deliberately small
microbenchmark excludes MCP, filesystem I/O and external codecs. An initial
64x64 tree-interpreter workload exceeded 628 MiB RSS and was rejected; larger
image allocation/dispatch remains a real optimization target. Full scope and
raw evidence are in `bench/results/2026-08-13-image-pipeline/REPORT.md`.

The PCM audio benchmark measures ten PBLang-native transform, analysis, and
WAV codec operations per sample over 800 mono frames:

```sh
../pblang/target/release/pblang run bench/audio_pcm_bench.sapp --allow-all
```

Nine retained samples measured `1.9706 ms` median per segment/volume/reverse
operation, `2.7298 ms` per waveform/silence operation, and `3.0329 ms` per WAV
round trip. All distributions were `excellent`. This excludes filesystem,
MCP, and external codecs. Scope and raw evidence are in
`bench/results/2026-08-13-audio-pcm/REPORT.md`.

The EXIF benchmark separates pure bounded TIFF parsing from the complete
descriptor-held file tool:

```sh
../pblang/target/release/pblang run bench/exif_contract_bench.sapp --allow-all
```

Every operation also verifies mandatory sensitive-tag redaction. It does not
benchmark XMP payload parsing, pixel decoding, or external EXIF programs.

The quarantine benchmark measures the complete trusted mutation lifecycle:
atomic descriptor-bound no-replace quarantine, bounded SHA-256 and metadata
verification, followed by confirmed no-replace restore. Each sample executes
two static syscall helpers generated by PBLang; no shell or external compiler
is involved.

```sh
PB_NETWORK_PROFILE=local PB_PROTECT_WRITE_ENABLE=1 \
  PB_PROTECT_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run \
  bench/quarantine_contract_bench.sapp --allow-all
```

The firewall parser benchmark measures pure PBLang normalization of 1,000
nftables allow rules with 500 unique policy ports. It starts no process and
does not claim that policy-allowed ports are listening sockets. Live nftables,
iptables-save and UFW adapter verification is an explicit test lane because
privileged tools can take several seconds to return permission-denied evidence.

```sh
../pblang/target/release/pblang \
  bench/firewall_parser_bench.sapp

PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 \
  PB_MCP_FIREWALL_LIVE=1 \
  ../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_firewall_contract_test.sapp --allow-all
```

The process-anomaly parser benchmark measures 1,000 privacy-minimized process
rows with spaces in executable paths and deterministic zombie, ephemeral,
deleted-executable, CPU, and memory heuristics. It starts no process and does
not expose command lines, environments, or executable paths:

```sh
../pblang/target/release/pblang bench/process_anomaly_parser_bench.sapp
```

The cron-audit parser benchmark processes 1,000 deterministic user-crontab
entries and verifies exact redacted heuristic totals. It excludes the live
descriptor-held system-source and current-user `crontab` adapters:

```sh
../pblang/target/release/pblang bench/cron_audit_parser_bench.sapp
```

The SSH-key parser benchmark validates and hashes 500 deterministic OpenSSH
wire blobs, checks duplicate fingerprint accounting, and verifies that keys,
comments, and raw lines remain absent from results. It does not access a real
home directory:

```sh
../pblang/target/release/pblang bench/ssh_key_audit_parser_bench.sapp
```

The network-anomaly parser benchmark normalizes 1,000 deterministic procfs TCP
rows with exact listener/established and redacted policy checks. It starts no
process and returns no raw IP address or process identity:

```sh
../pblang/target/release/pblang bench/network_anomaly_parser_bench.sapp
```

The rootkit-indicator parser benchmark processes a deterministic 1,000-line
`ld.so.preload` fixture without accessing the host or launching an external
scanner. It verifies exact active-entry accounting and redaction:

```sh
../pblang/target/release/pblang run bench/rootkit_indicator_parser_bench.sapp
```
Current measurements and the exact scope are recorded in
`bench/results/2026-08-13-rootkit-check/REPORT.md`.

The unified search benchmark extracts bounded contextual snippets from 1,000
deterministic lines using a regular expression. It verifies all ten expected
matches on every warm sample and performs no filesystem or subprocess work:

```sh
../pblang/target/release/pblang run bench/search_tools_bench.sapp --allow-all
```

Current measurements and limitations are recorded in
`bench/results/2026-08-13-search-tools/REPORT.md`.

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

The HTTPS policy benchmark measures URL parsing, method/header/body validation,
SSRF policy, deterministic header-map normalization, and request-budget
construction without DNS or network I/O:

```sh
../pblang/target/release/pblang run bench/sandbox_network_validation_bench.sapp --allow-all
```

Thirty batches of 100 validations measured a `10.8912 ms` batch median, or
`108.9 us` per validation, with `4.01%` CV and excellent stability. The live
TLS/DNS/curl path is verified separately because Internet latency and provider
availability are not reproducible language-performance measurements.

The sandbox-exec benchmark separately measures pure request validation and the
fixed `true` process path under the complete namespace/resource policy:

```sh
../pblang/target/release/pblang run bench/sandbox_exec_validation_bench.sapp --allow-all
```

Validation uses 30 batches of 100 requests after warm-up. The process series
uses nine isolated executions and requires every sample to report user/PID/
network/IPC/UTS isolation and a descriptor-bound read-only workspace. It is a
Linux host-adapter startup benchmark, not a general command-throughput claim.
The current run measured `1.8026 ms` per 100 validations (`18.03 us` each)
with stable validation distribution. Full isolated `true` startup measured a
`5.3828 ms` median and `7.8667 ms` p95, but the nine-sample process series was
unstable (`25.22%` CV); repeat it under controlled host load before using it as
a release-regression threshold.

The agent-coordination benchmark separates immediate read-only polling from a
complete durable two-phase round:

```sh
../pblang/target/release/pblang run bench/agent_coordination_contract_bench.sapp --allow-all
```

Twenty batches of 100 immediate fixture-backed inbox probes measured a
`19.5968 ms` batch median, or `195.97 us` per probe, with `3.98%` CV and
excellent stability. Nine one-participant prepare/confirm rounds measured a
`52.1355 ms` median and `54.2254 ms` p95 with `2.00%` CV. Every sync sample
includes participant validation, secure random ID generation, descriptor locks,
atomic state publication, and durable prepare/confirm audit messages. It does
not measure remote agents, network transport, or contention across hosts.

The bounded file-read benchmark verifies that preview cost depends on the
requested view rather than source-file size:

```sh
../pblang/target/release/pblang run bench/bounded_file_read_bench.sapp --allow-all
```

It reads a 4,096-character view from a descriptor-held 256 MiB sparse source.
The implementation copies at most 16,384 bytes before UTF-8 decoding and must
report source size and truncation correctly. Sparse allocation keeps the fixture
reproducible without consuming 256 MiB of physical storage.

The current 21-iteration run measured a `0.2473 ms` median, `0.3010 ms` p95,
`0.3105 ms` maximum, zero outliers, and `8.45%` CV (`stable`). These numbers
measure warm local descriptor/snapshot latency on this host, not disk throughput
or remote MCP transport latency.

The native reverse-engineering benchmark separates random-access rendering
from byte-distribution analysis:

```sh
PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_binary_contract_bench.sapp --allow-all
```

The hexdump lane reads and formats 4 KiB beginning at offset 900,000 in a
1 MiB file without loading the skipped prefix. The entropy lane scans a bounded
256 KiB prefix in 64 blocks and requires the deterministic fixture to measure
exactly 8 bits per byte. Both lanes use descriptor-held snapshots and reject
shell or external-tool fallback. The retained implementation measured a
`10.0283 ms` median and `10.3474 ms` p95 for the 4 KiB hexdump, and a
`106.9116 ms` median and `112.4611 ms` p95 for the 256 KiB entropy lane; both
distributions were classified `excellent`. A single-pass mutable-count-array
variant measured `139.2688 ms` median and was rejected as a `30.27%`
regression on the current VM.

The content-inspection benchmark exercises adversarial overlap and a complete
binary comparison:

```sh
PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_content_contract_bench.sapp --allow-all
```

The thermal-safe routine lane searches 64 KiB of repeated `A` bytes for a
64-byte repeated needle and must count all `65,473` overlapping matches while
publishing only eight. This guards the KMP linear-time implementation against a
quadratic regression. The routine diff lane compares two 64 KiB files with one
changed byte and requires exact complete-comparison semantics. SHA-256 remains
available through explicit `include_hash=true`; it is not part of the routine
performance lane because the portable pure-PBLang digest measured roughly
`1.6 s` for a 64 KiB pair on the current interpreter.
The retained run measured `48.3452 ms` median and `48.5151 ms` p95 for the
overlap-heavy KMP search (`excellent`, `0.22%` CV). The no-hash diff measured
`16.3916 ms` median but `25.4913 ms` p95 and `21.72%` CV, so that five-sample
lane is explicitly unstable and is not suitable as a release threshold yet.
The original 1 MiB, five-iteration stress configuration was stopped after
90 seconds because interpreter dispatch made it unsuitable for a routine gate;
that is a measured runtime optimization target, not hidden benchmark evidence.

The carve benchmark measures a 64 KiB range beginning deep inside a 1 MiB
source, first as a bounded 512-byte preview and then as atomic no-replace
publication:

```sh
PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 PB_RE_WRITE_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_carve_contract_bench.sapp --allow-all
```

Every timed publication removes only its own fixture, writes through the held
project directory, verifies the complete 64 KiB output, and refuses shell or
overwrite fallback. The current seven-sample run measured a `1.6602 ms` median
and `1.7400 ms` p95 for preview, plus a `33.1272 ms` median and `35.1021 ms` p95
for atomic publication. Both lanes were classified `excellent`.

The structure benchmark parses and decodes 128 alternating `u32le` and
`bytes:4` fields from one 512-byte descriptor range:

```sh
PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_struct_contract_bench.sapp --allow-all
```

Each timed sample validates the final numeric and raw-byte fields. The same
tool supports signed/unsigned 8/16/32/64-bit integers, IEEE-754 f32/f64 and
bounded raw bytes with explicit endianness. The retained 11-sample run measured
`7.7888 ms` median, `8.2399 ms` p95 and `3.25%` CV, classified `excellent`.

The readiness/planning benchmark measures the filtered catalog dashboard and
the deterministic work-bucket planner:

```sh
../pblang/target/release/pblang run bench/readiness_planning_bench.sapp
```

Twenty warm samples measured `17.28 us` median and `18.64 us` p95 per six-item
work-bucket plan. The dashboard initially measured `884.34 us` median per
filtered query; caching its immutable projection/index reduced the repeated
query median to `261.86 us` and p95 to `265.32 us`, a `3.38x` speedup or
`70.39%` lower median latency. The cache stores catalog metadata only and does
not cache request filters or caller data.

The coding-agent toolchain benchmark measures the complete deterministic
catalog and one filtered projection without filesystem, process, network, or
external-product effects:

```sh
../pblang/target/release/pblang run \
  bench/toolchains_catalog_bench.sapp --allow-all
```

Current evidence is in
`bench/results/2026-08-13-toolchains-catalog/REPORT.md`.

The integration-catalog benchmark measures structured GitKraken hosted-tool
discovery, redirect lookup, and the fail-closed AI integration guide:

```sh
../pblang/target/release/pblang run \
  bench/integration_catalog_bench.sapp --allow-all
```

The retained run measured medians of `0.0112 ms` for the 11-entry catalog,
`0.0404 ms` for redirect lookup, and `0.0054 ms` for guide construction. These
sub-millisecond distributions are timer-noisy; the useful gate is deterministic
output with zero filesystem, process, network, authentication, or provider
effects. Full details are in
`bench/results/2026-08-13-integration-catalog/REPORT.md`.

The app-policy benchmark measures strict validation of 64 hook declarations
and one fail-closed permission decision. It performs no external effects:

```sh
../pblang/target/release/pblang run bench/app_policy_bench.sapp
```

Current evidence is in
`bench/results/2026-08-13-app-policy/REPORT.md`.

The app plugin/skill benchmark measures deterministic matching across 128
local skill manifests and capability summarization across 64 local plugin
manifests. It performs no plugin loading or external effects:

```sh
../pblang/target/release/pblang run bench/app_plugin_skill_bench.sapp --allow-all
```

The retained run measured `2.8788 ms` median and `3.0072 ms` p95 for skill
matching, and `1.0419 ms` median and `1.0899 ms` p95 for plugin summarization.
Full evidence is in
`bench/results/2026-08-13-app-plugin-skill/REPORT.md`.

The app task/worktree benchmark schedules a 256-task dependency graph and
builds an effect-free worktree plan:

```sh
../pblang/target/release/pblang run bench/app_task_worktree_bench.sapp --allow-all
```

Indegree/adjacency scheduling reduced the task-plan median from
`1068.5853 ms` to `4.4952 ms`, a `237.71x` speedup. The worktree-plan median is
`0.0684 ms`. Full evidence is in
`bench/results/2026-08-13-app-task-worktree/REPORT.md`.

The HTTP benchmark summary benchmark measures deterministic percentile and
error aggregation for 64 response records without process or network effects:

```sh
../pblang/target/release/pblang run \
  bench/http_benchmark_summary_bench.sapp --allow-all
```

Thirty warm samples measured `0.07996 ms` median and `0.08813 ms` p95. The
separate focused semantic gate exercises supervised worker startup, exact
request accounting and default-deny policy. Full evidence is in
`bench/results/2026-08-13-http-benchmark/REPORT.md`.

The tracepath parser benchmark parses and deduplicates 32 deterministic hops
without process or network effects:

```sh
../pblang/target/release/pblang run \
  bench/traceroute_parser_bench.sapp --allow-all
```

Thirty warm samples measured `3.5757 ms` median and `4.2301 ms` p95. The
separate semantic gate executes a real bounded loopback trace. Full evidence is
in `bench/results/2026-08-13-traceroute/REPORT.md`.

The AXFR parser benchmark validates and retains exactly 500 deterministic DNS
records, including two required SOA boundaries, without process or network
effects:

```sh
../pblang/target/release/pblang run \
  bench/dns_axfr_parser_bench.sapp --allow-all
```

Fifteen warm samples measured `3.8091 ms` median and `4.1851 ms` p95. Full
evidence is in `bench/results/2026-08-13-dns-axfr/REPORT.md`.

The bandwidth metric benchmark validates one pinned-peer curl metric record
without process or network effects:

```sh
../pblang/target/release/pblang run \
  bench/bandwidth_metric_parser_bench.sapp --allow-all
```

One hundred warm samples measured `0.00391 ms` median and `0.00415 ms` p95.
The meaningful security and transport behavior is covered by the separate
focused semantic gate. Full evidence is in
`bench/results/2026-08-13-bandwidth/REPORT.md`.

The native serial benchmark uses a test-only PTY to measure one exact 64-byte
read and write in each direction without a subprocess or physical serial
device:

```sh
PB_PROJECT_TEST_ENABLE=1 ../pblang/target/release/pblang run \
  bench/serial_roundtrip_bench.sapp --allow-all
```

Twenty warm samples measured `0.4430 ms` median and `0.5032 ms` p95, with
`18,656 KiB` peak process RSS for the complete benchmark process. Security and
alias parity are covered by the separate four-route focused contract. Full
evidence is in `bench/results/2026-08-13-native-serial/REPORT.md`.

The MQTT codec benchmark constructs and parses a 1,024-byte QoS 2 PUBLISH frame
entirely in PBLang, without a process or network effect:

```sh
../pblang/target/release/pblang run bench/mqtt_codec_bench.sapp --allow-all
```

Fifty warm samples measured `0.9823 ms` median and `1.1478 ms` p95; peak process
RSS was `19,076 KiB`. Real QoS broker dialogues, policy and process cleanup are
covered by the focused semantic gate. Full evidence is in
`bench/results/2026-08-13-native-mqtt/REPORT.md`.

The quick-service parser benchmark expands one 128-port range and classifies
128 deterministic passive banners without network or process effects:

```sh
../pblang/target/release/pblang run \
  bench/quick_service_scan_parser_bench.sapp --allow-all
```

Fifty warm samples measured `0.7085 ms` median and `0.7834 ms` p95, with
`30,184 KiB` peak process RSS. The separate focused gate executes a real open
and closed loopback scan. See
`bench/results/2026-08-13-quick-service-scan/REPORT.md`.

The classic-PCAP parser benchmark processes 128 deterministic packet records
without network, subprocess or payload publication:

```sh
../pblang/target/release/pblang run bench/pcap_parser_bench.sapp --allow-all
```

Fifty warm samples measured `5.251343 ms` median and `5.774072 ms` p95 for a
10,264-byte capture. The separate focused contract performs a real two-packet
capture only inside an isolated network namespace. See
`bench/results/2026-08-13-packet-capture/REPORT.md`.

The desktop/device contract benchmark executes responsive geometry, secure
transport policy, and thermal policy calls without subprocesses or I/O:

```sh
../pblang/target/release/pblang run bench/desktop_device_tools_bench.sapp --allow-all
```

Across 100 samples of 300 calls, the hardened contracts measured
`0.014285 ms` median and `0.018226 ms` p95 per call. The focused release gate
routes all 30 tools, validates their schemas and privacy boundaries, and also
requires at least 600 discoverable tools. See
`bench/results/2026-08-13-desktop-device-tools/REPORT.md`.

The MCP interoperability benchmark measures deterministic catalog diff and
bounded top-10 tool ranking over 256 descriptors without process, filesystem,
network, or model effects:

```sh
../pblang/target/release/pblang run \
  bench/mcp_interop_bench.sapp --allow-all
```

Across 31 warm samples, catalog diff measured `3.6840 ms` median and
`4.0553 ms` p95; bounded ranking measured `2.5792 ms` median and `2.6495 ms`
p95. The top-k implementation is 8.51x faster than the initial full-sort
baseline for this workload. See
`bench/results/2026-08-14-mcp-interop/REPORT.md`.

The portable computer-use benchmark executes rectangle intersection, bounded
drag planning, permission intersection, adaptive frame pacing, and action-batch
validation without input, capture, process, filesystem, or network effects:

```sh
../pblang/target/release/pblang run \
  bench/computer_use_tools_bench.sapp --allow-all
```

Across 50 warm samples of 500 calls, the 20-tool contract layer measured
`0.026740 ms` median and `0.029690 ms` p95 per call. A separate five-test
focused release matrix verifies routing, schemas, discovery and catalog
invariants. See
`bench/results/2026-08-14-computer-use-tools/REPORT.md`.

## Diagnostic comparison

See [bounded diagnostic comparison allocation measurements](DIAGNOSTICS.md) and `agent_diagnostics.sapp`. The 0.11.1 fast path preserves the public contract; results include mixed timing and resource metrics, not a general speed guarantee.
