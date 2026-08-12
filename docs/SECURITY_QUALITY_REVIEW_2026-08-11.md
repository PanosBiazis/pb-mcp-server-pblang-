# PB MCP Server Security and Quality Review

Review date: 2026-08-11

Scope:

- PBLang implementation: `products/pb-mcp-server`
- Rust reference: `library/tools/rust/pb-mcp-server`
- Published Rust commit: `b9a0894c76996aa6d51bf757aa0f39fd3c135857`
- Published PBLang commit before this working-tree review:
  `3763157bb56c68b0d2c4928fcd8431f5dedb6ab2`

This is a bounded source, dependency, build, test, and repository review. It is
not a penetration test, formal verification, or independent cryptographic
audit. Dirty user changes in both repositories were preserved.

## Executive Result

Neither implementation has sufficient evidence for a production-ready claim.
The Rust reference has one published dependency vulnerability in the exact
commit currently visible at the remote. The PBLang port has complete generated
catalog routing, while functional completion is now classified and measured:
many routes intentionally return plans, are blocked, or remain missing.

The PBLang status contract now reports these facts separately. It keeps the old
`catalog_completion_percent` field only as a compatibility alias for routing
coverage, adds `catalog_routing_coverage_percent`, and derives functional
completion from an explicit evidence registry. The current result is 63 of 556
generated tools complete (11.33093525179856%); `production_ready=false`.

## Confirmed Findings

### P1 - Published Rust lockfile contains RUSTSEC-2026-0204

The remote HEAD and local committed HEAD are identical. Their `Cargo.lock`
contains `crossbeam-epoch 0.9.18`. `cargo audit` reports
RUSTSEC-2026-0204, an invalid-pointer dereference in pointer formatting, and
requires `crossbeam-epoch >=0.9.20`. The dependency enters through direct
`crossbeam`, `ignore`, `rayon`, and `sysinfo` paths.

Release consequence: the GitHub security-audit job should not be treated as
green release evidence until the lockfile is upgraded and the complete test
matrix passes.

### P1 - Rust security integration suite contains placeholder tests

`tests/security_integration_tests.rs` declares 60 tests, but at least 139 lines
containing the intended `PathGuard`, `SecurityContext`, command-policy,
rate-limit, symlink, concurrency, and performance assertions are commented out.
Several tests only assert `true`, directory existence, or fixture existence.

Release consequence: test count and green status currently overstate security
coverage. Replace each placeholder with a call to the real boundary or remove
the test from release evidence until that boundary exists.

### P1 - Rust local-trust mode exposes an unrestricted shell endpoint

`POST /exec` runs `sh -lc` over caller-provided command text when
`trust_local_network` is enabled and the peer is classified as local. That mode
intentionally bypasses token and signature checks. Startup refuses a
non-loopback bind in the reviewed binary, which reduces exposure, but any local
process can reach the endpoint and shell output is collected without a byte
cap. Timeout/recovery behavior also needs a process-group termination test.

Required correction: remove shell-string execution from the production route;
use an explicit program/argv allowlist, mandatory authentication even on
loopback, bounded output, process-group cancellation, and negative tests.

### P1 - PBLang file boundary was lexical and allowed symlink escapes

The PBLang `safe_rel_path` rejected `..`, absolute paths, Windows drive roots,
and NUL bytes, but ordinary `FS.read` still followed symlinks. `sec_scan` was
worse: it read caller-provided paths without invoking the lexical guard.

Fixed in this slice for `sec_scan`, core read/grep/list operations, file
inspection, and workspace scratch read/write/list/delete. Linux now uses
PBLang `secure_file` and `linux_dirfs`, which walk parent components through
`openat`, apply `O_NOFOLLOW`, use atomic publication for writes, and never
downgrade to ordinary path I/O after a rejection. Real file- and
directory-symlink escape regression tests pass. Other modules with direct
filesystem calls remain in the migration backlog, and non-Linux systems still
have only the lexical boundary.

### P1 - PBLang catalog routing was presented as implementation completion

The generated catalog contains 556 Rust tool names and all route to PBLang
handlers, but source inspection found many handlers returning `executed:false`,
`blocked:true`, empty provider results, identity placeholders, or validated
command plans. The former `catalog_completion_percent: 100` was therefore not a
functional-completion measurement.

Fixed in subsequent hardening: catalog entries now say `port_status: routed`
and carry one of `complete`, `plan-only`, `blocked`, or `missing`. Complete
entries require a strict schema and named regression evidence. Missing and
blocked entries are not advertised over MCP; plan-only entries disclose that
they perform no external effect.

### P2 - Rust dependency health includes unsound/unmaintained warnings

`cargo audit` also reports current warnings for `anyhow 1.0.102`,
`event-listener 5.4.1`, `memmap2 0.9.10`, and `paste 1.0.15`. The first three
include published unsoundness reports; `paste` is unmaintained. They require
dependency-tree ownership and planned removal or upgrades, not blanket warning
allowance.

### P2 - PBLang audit is complete but not clean

The final bounded module audit scanned 156 files and completed without
truncation. It reported 42 heuristic findings: 9 medium, 28 low, and 5
informational. Five of the additional medium findings are self-referential
matches in this review document; they are retained rather than silently
suppressed. The important source finding is the real identity FFT placeholder in
`completion_tools.sapp`; other findings identify documented plan-only adapters,
roadmap text, and security-sensitive surfaces that need manual triage.

### P2 - PBLang tests pay repeated full import cost

The 11-file semantic suite passes, but ten files take roughly 9-11 seconds and
the large port test takes about 29 seconds on this host. Each test imports much
of the 49-handler graph. Split pure contracts from full-router integration,
cache an immutable source graph, and keep one bounded full-router test instead
of repeatedly paying cold import cost.

### P1 - Dependency-wide PBLang security analysis exhausts practical memory

A current `pbsecure main.sapp --mode=audit --project-root=.` run remained active
for more than 68 seconds at about 3,229,344 KiB RSS and one saturated CPU core,
without producing its bounded report. It was terminated deliberately and no
background analyzer was left running. Entry-only scans of the four changed
modules completed in about 2.5 seconds total with zero blocking findings.

Required correction: stream module findings instead of retaining the complete
source/AST/report graph, deduplicate shared imports, enforce an analyzer memory
budget, and return an explicit incomplete report on budget exhaustion.

### P2 - PBLang host panics when a stdout pipeline closes early

During report summarization, an unavailable downstream command closed the
pipe. The current PBLang executable panicked while printing to stdout with
`Broken pipe (os error 32)`. This is a host-runtime reliability defect, not a
finding in the MCP modules. Until the PBLang output path converts EPIPE into a
clean exit or structured error, MCP stdio clients that terminate abruptly can
produce noisy host panics.

### P2 - Current secret scan has fixture matches, not confirmed credentials

High-confidence token-pattern scans in current files and Git history matched
scanner patterns and synthetic security fixtures in both repositories. No live
credential was confirmed. This scan did not inspect deleted binary blobs or
external release artifacts and is not a substitute for GitHub secret scanning.

## Verified Controls

- PBLang build succeeds.
- PBLang semantic baseline passed 11/11 before the fixes.
- Focused PBLang path/security and full port tests pass after the fixes.
- Rust `cargo fmt --all -- --check` passes.
- Rust `cargo clippy --workspace --all-targets -- -D warnings` passes.
- The Rust remote HEAD was verified with `git ls-remote`.
- The final PBLang module audit completed all 156 files without truncation.
- The current PBLang manifest build succeeds and the expanded semantic suite
  passes 35/35 with the intended `semantics` capability profile.

## Required Next Slices

### Completed after the bounded review

- Added a PBLang-native MCP 2025-06-18 JSON-RPC layer with real stdio and
  stateless Streamable HTTP `/mcp` transports.
- Added strict JSON-RPC request validation, bounded pagination, MCP tool-result
  envelopes, notification `202 Accepted` behavior, loopback-only HTTP binds,
  and server-wide `Origin` validation against DNS rebinding.
- Live HTTP now refuses startup without a bounded `PB_MCP_HTTP_TOKEN` and uses
  constant-time Bearer verification on every route. Stdio remains the
  credential-free local subprocess transport.
- Corrected generated client configuration: `stdio` now launches the actual
  stdio loop, while HTTP points to `/mcp`.
- Added protocol and negative regression coverage. The semantic suite now
  passes 16/16. This closes protocol interoperability, not the functional
  classification or execution depth of all routed tools.
- Evidence-backed tool descriptors expose strict schemas and server-side
  argument validation. Unverified routes are omitted from MCP discovery. The
  remaining 520 generated tools still require individual parity work or an
  explicit plan-only/blocked decision before a production claim.
- Verified fourteen bounded deterministic algorithm contracts. Fibonacci now
  uses exact decimal arithmetic through n=186, signed base conversion covers
  the exact i128 domain, combinatorics follows saturating-u128 reference
  semantics, set/frequency outputs are deterministic, moving average is O(n),
  and MCP rejects malformed or out-of-range arguments before dispatch.
- Corrected five additional numeric contracts: binary search now returns real
  insertion bounds, histograms expose reference-compatible bin/count fields,
  Tukey outliers include complete metadata, normalization supports robust and
  population-z-score modes, and rolling statistics use population variance.
  Sliding Welford state keeps variance stable for large nearby values while
  removing repeated window allocation and sorting.
- Completed deterministic DFS, topological sort, and weighted shortest-path
  contracts. They enforce 256-node/4,096-edge budgets in both MCP validation
  and direct calls, reject invalid Dijkstra weights, report cycles, reconstruct
  paths, and fail closed when no path exists.
- Completed bounded text/math parity for exact Unicode edit distance,
  map-backed n-gram Jaccard, strict numeric-vector cosine, canonical Roman
  numerals, and native SHA-256. Silent truncation, invalid-value clamping,
  unequal-vector truncation, zero-vector ambiguity, and mislabeled hashes now
  fail closed. SHA-512, MD5, and BLAKE3 remain unavailable rather than being
  advertised without real PBLang implementations.
- Completed stable Pearson, tie-aware Spearman, and ordinary least-squares
  contracts. Paired lengths and finite values are enforced, constant-x OLS
  fails closed, and online moments retain accuracy for large-offset data. The
  near-limit Spearman benchmark found an out-of-bounds write for ranks whose
  original indices were not encountered in ascending order; preallocation and
  a non-sorted regression case now cover that boundary.
- Completed bounded matrix transpose, multiplication, determinant, and inverse
  contracts. Rectangular shape, dimensions, finite values, square-only
  operations, partial pivoting, and singularity are checked before unsafe
  indexing; jagged and incompatible negative paths are covered through MCP.
- Completed bounded text chunking, dataset-quality, and label-distribution
  contracts. Chunks use Unicode offsets and explicit truncation under chunk and
  output budgets. Duplicate grouping uses deterministic SHA-256 buckets plus
  exact-text collision checks without exposing record content. Label rows are
  deterministic for count ties and include the complete canonical statistics.
  Schema and direct-call paths reject coercion, oversized input, and malformed
  arrays before indexing or unbounded allocation.
- Replaced the confusion-matrix and ROC-AUC placeholders with bounded native
  PBLang implementations. Confusion arrays must have equal dimensions and
  produce deterministic dense matrices plus per-label/macro/weighted metrics.
  ROC-AUC now uses average ranks for exact score ties and validates binary
  classes before division; fixed-threshold counts and rates are real results.
- Replaced the single-hash MinHash placeholders with deterministic bounded
  Unicode shingling, a 1..256-entry exact-arithmetic signature family,
  positional signature comparison, and exact text-shingle Jaccard mode.
  Oversized text, malformed modes/signatures, and excessive shingle/hash work
  fail closed before unbounded allocation or computation.
- Replaced the task-scheduler input-order placeholder with a deterministic DAG
  scheduler. It validates task identity, duration, edge count, duplicate and
  unknown dependencies, detects cycles, and calculates earliest starts,
  finishes, and critical-path makespan within explicit task/edge budgets.
- Replaced the every-N stratified-split placeholder with deterministic seeded
  class grouping and per-class rounded allocation. Output indices and label
  metadata are ordered, while malformed labels, ratios, seeds, and oversized
  inputs fail closed at both schema and direct-call boundaries.
- Replaced the normal-approximation bootstrap placeholder with deterministic
  percentile resampling. The implementation uses stable online sample means,
  validates finite values/confidence/seed/sample count, and enforces a strict
  two-million-draw work budget before executing the nested sampling loop.
- Replaced exact-set membership mislabeled as a Bloom filter with a bounded bit
  array and deterministic double hashing. Build/query inputs, memory, and hash
  work are capped; strict tests cover deterministic bits, membership, legacy
  response compatibility, false-positive behavior, and malformed requests.
- Replaced round-robin assignments mislabeled as k-means with deterministic
  bounded Lloyd iterations. Rectangular finite input, cluster/iteration limits,
  convergence, inertia, ties, empty clusters, and an explicit CPU work ceiling
  are covered by focused public-protocol and direct-call regression tests.
- Replaced the FFT identity placeholder with a radix-2 Cooley-Tukey transform
  and bounded exact DFT fallback. Known spectra, normalized magnitudes, method
  selection, malformed samples, public routing, and the quadratic-work ceiling
  are covered by focused regression evidence.
- Replaced the comma/newline split CSV placeholder with bounded RFC-aware
  analysis over the shared PBLang CSV library. The implementation rejects
  malformed quote placement, bare CR, duplicate headers, oversized cells and
  rows, preserves UTF-8, and maintains the legacy numeric `columns` response.
  Entry-scoped `pbsecure` reports zero findings; this is not a dependency-wide
  semantic or interprocedural security claim.
- Replaced equality-only JSONL comparison with deterministic positional and
  typed-key structural diff. Strict parsing rejects malformed/non-object lines,
  missing or duplicate keys, and unsupported key types; bounded details do not
  alter exact change counts. This closes the reference implementation's silent
  malformed-line and duplicate-key loss behavior.
- Replaced repeated-window time-series detection with a bounded O(n) sliding
  Welford implementation. Finite numeric validation, window/response ceilings,
  exact aggregate counts, truncation behavior, flat data, spikes, and MCP
  routing are covered by focused regression tests. Entry-scoped `pbsecure`
  reports zero findings; this remains a bounded source audit.
- Replaced the `data_regex_extract` substring placeholder with real PBLang
  RE2-style matching, numbered/named captures, line evidence, strict syntax and
  empty-match policy, exact counts, and independent input/detail quotas. A
  single-compile fast path is used only when the pattern cannot cross line
  boundaries; the conservative fallback preserves line-local behavior.
- Replaced unbounded JSON flattening with a collision-aware PBLang data
  contract. Maps, arrays, empty containers, root scalars, custom separators,
  and bracket-style array paths are deterministic; malformed JSON, path
  arguments, depth, key, entry, and output-budget violations fail closed.
- Replaced substring-only `compress_drop_lines_matching_regex` with real
  PBLang RE2-style line filtering. Invalid expressions fail closed, optional
  case folding is scoped to the pattern, repeated lines are cached, and output
  truncation does not corrupt exact filtering counts. The broad completion
  module still has three residual linter warnings that require a separate
  linter/legacy-code triage slice.
- Replaced the conversion module's invalid string insertion sort and fragile
  quote-scanning JSON formatter. The complete MCP subset is text-only,
  read-only, schema-enumerated, output-bounded, and rejects malformed decoders.

1. Upgrade the vulnerable Rust dependency graph as reference maintenance, then
   rerun audit and CI. Do not add new product behavior in Rust.
2. Expand the PBLang functional-verification registry one tool group at a time,
   adding strict schemas, negative tests, and evidence IDs only after parity.
3. Migrate every remaining PBLang filesystem read/write/delete to confined
   directory-handle operations, beginning with `.mint-mcp` state and uploads.
4. Replace the Rust placeholder security tests with real boundary tests and
   port their behavioral contracts to PBLang.
5. Replace shell-string execution with bounded argv/process-group APIs in the
   PBLang runtime and server.
6. Separate lightweight module tests from the single full-router integration
   lane and publish cold/warm timings.

Production readiness remains false until these gates and the advertised network,
provider, device, media, and privileged effects have real end-to-end evidence.
