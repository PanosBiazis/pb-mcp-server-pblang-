# Documentation MCP delivery — 2026-09-18

The separate local `pb-mcp-documentation` Codex connection is installed and its
exact configured command passed initialize, tool discovery and a real HTTPS
fetch. It exposes `documentation_sources` and `documentation_fetch`. The prior
eight-tool offline connection is unchanged; desktop control remains disabled.
No API key, public listener, tunnel or EnterpriseOrg server was used. This running
task did not receive the newly installed tools in its callable tool metadata;
a Codex reload may be necessary. Direct configured-command validation is not a
claim of successful tool refresh inside the current task.

## Delivered behavior

PBLang owns validation, the fixed catalog, protocol dispatch, SHA-256, pagination
and results. A pure core is shared with the existing capability-gated general
router. The deployed worker denies effects; a narrow Python/Linux boundary
performs fixed-source HTTPS and owns cancellation. Both children terminate on
cancellation, request deadlines, disconnection and guard death. Unexpected
private frames cannot become client-visible tool results or extra fetch phases.
The general router's existing principal/capability checks remain in place.

The 11-member frozen package contains 33,498,493 payload bytes (about 31.95 MiB),
plus its manifest. This is an additional local package, including a retained
binary copy; no disk saving is claimed. Its manifest SHA-256 is:

`e2eaa970ef7da9a8337ac88a41c02abb12bc2a761c4809605020b976958e9153`

Configuration backups and the installation receipt are owner-only and local,
outside the repository. No source document contents, private paths, credentials
or personal configuration were committed.

## Tests and observations

Eleven PBLang suites and 86 Python transport/build tests passed. The new PBLang
protocol also passed with effects denied. Five PBLang files passed lint; current
analyzer warnings remain. Build and canonical portable-lock publication passed
in an isolated sibling-dependency snapshot. The frozen package built twice with
identical manifests; mismatching pins and modified members were refused.

The frozen profile completed 12 MCP requests: initialize/list/catalog, malformed
input, denied unrelated tool, five real fixed-source fetches, a digest-bound
continuation and ping. Document sizes were 29,859; 92,590; 14,161; 8,088; and
15,710 bytes. These are observed upstream snapshots, not permanent size promises.
A further configured-command fetch passed. A separate configured-command
cancellation observed both the actual PBLang worker and HTTPS helper, cancelled
them, confirmed neither remained active, and successfully sent a fresh ping.
Cancellation cannot undo a GET already received by an upstream host.

Process fixtures independently checked deadline, EOF, SIGTERM and SIGKILL
cleanup, reuse, wrong/extra private fields and repeated private-phase refusal.
HTTPS tests include real test-owned TLS positive/negative controls and DNS
policy. This is bounded evidence, not an OS sandbox, universal platform support
or a guarantee against all possible failures.

## Measurements

Two warmups and five measured, alternating runs compared the original general
adapter at `c5f5c76` with the shared-core version, using the same retained runtime,
fixtures, timing command and output hashes. Neither workload made network calls.
The columns below are elapsed seconds / user CPU seconds / peak RSS KiB.

| Synthetic document | Before median | After median | Before nearest-rank p95 | After nearest-rank p95 |
| --- | --- | --- | --- | --- |
| 8 KiB | 0.13 / 0.11 / 24,492 | 0.13 / 0.11 / 24,540 | 0.13 / 0.12 / 24,688 | 0.13 / 0.11 / 24,696 |
| 128 KiB | 2.79 / 2.76 / 29,488 | 2.74 / 2.71 / 29,408 | 2.79 / 2.77 / 29,568 | 2.88 / 2.86 / 29,672 |

Results are similar and variable. The larger case's slightly lower medians and
higher tail do not establish a general speedup or RAM saving.

Separately, two warmups and five measured launches of the new frozen profile,
each performing initialize and eight pings without HTTP, had median elapsed
0.10 s, user CPU 0.08 s, system CPU 0.02 s, and maximum-process RSS 22,336 KiB.
Their nearest-rank p95 values were 0.11 / 0.08 / 0.02 s and 22,372 KiB.
Median initialization latency was 96.4 ms; the median of each run's ping median
was 0.162 ms. GNU time's maximum-process RSS is **not** summed concurrent memory
and this workload does not measure the HTTPS helper's memory. These are
new-capability observations, not an old/new speed comparison or zero-overhead
claim. An exploratory 17-request burst correctly reached admission limits;
that invalid workload was discarded before the documented nine-request samples.

## Remaining work

- Actual local desktop enrollment and platform-specific live control acceptance;
  the installation remains disabled until enrollment is completed.
- Live browser integration and real provider/account adapters, with explicit
  authority and verification for each effect.
- Broader Rust PB-MCP/other-tool idea migration, additional neural capabilities
  and semantic `.sapp` knowledge-graph coverage.
- Native FFI/runtime completion and verified containment on Windows/macOS and
  other supported platforms. This documentation launcher is Linux-only.
- ChatGPT integration remains deferred in favor of local Codex without a key.

Graphify updated 129 recognized files into 1,777 nodes and 1,967 edges. Its AST
analyzer does not establish semantic PBLang coverage. This slice used existing
ideas/contracts and did not perform another broad disk or marketplace scan.
The overall PB-MCP/PBLang 1.0.0 work is not complete.
