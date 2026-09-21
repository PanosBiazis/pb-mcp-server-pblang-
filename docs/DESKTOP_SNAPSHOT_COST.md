# Local operator snapshot cost

The PBLang local-control model now reads wall time once per snapshot, constructs
one overlay presentation and copies validated scope strings with `slice` instead
of JSON serialization followed by parsing. This is a change to the operator
module actually shipped in the desktop release, not to an unused kernel collector.
No Rust or foreign implementation code was added.

## Behavior and review

The input validator already requires one or two scope strings selected from
`pointer` and `keyboard`. A new shallow array is sufficient for that flat value
domain; returning the internal array would not be sufficient. The new regression
mutates both a returned snapshot and the original incoming message, then verifies
that later scopes and presentation fields remain independent. The full incoming
view still passes through its existing detached JSON copy on receipt.

Each snapshot uses one current observation time for context freshness, overlay
expiry and approval presentation. Time is not cached between snapshots or actions.
The action path still requests a fresh snapshot; the worker's authorization,
expiry, quota, foreground, local-code and Stop checks are unchanged. This is not
a new authorization cache or verified AI identity. Existing wall-clock rollback
behavior and the raw/native boundary remain outside this optimization.

Stopped models already clear their internal view. Constructing the overlay once
from that view therefore preserves the initial/stopped hidden indicator and the
live sharing/input modes. The native renderer, animation cadence, heartbeat rate,
polling delay, frame budgets and cleanup cadence are unchanged.

## Reproduction

Baseline operator source: `aafb996`. Compare that file and the candidate using
identical copies of the previous verified desktop bundle and the same retained
executable. Build the disposable test package and publish its portable lock with
PBLang before timing. Run the same committed benchmark in both variants:

```
pblang run bench/desktop_snapshot.sapp -- sharing
pblang run bench/desktop_snapshot.sapp -- input
```

Each process creates 200,000 snapshots, checks presentation behavior and runs the
same weak-registry maintenance every 256 iterations. There are two warmups and
seven measured runs per variant, alternating order. GNU time records user+system
CPU, elapsed time and peak RSS; nearest-rank p95 is the maximum of seven samples.
No native acceptance tests, builds or Graphify run during these measurements.
This synthetic loop measures snapshot generation, not a live frame pipeline.

## Measurements

| Mode | CPU median before / after | CPU p95 before / after | RSS median before / after (KiB) | RSS p95 before / after (KiB) |
| --- | --- | --- | --- | --- |
| Sharing | 5.47 / 5.21 s | 6.38 / 5.76 s | 11,556 / 11,472 | 11,956 / 11,636 |
| Input | 7.08 / 6.50 s | 7.24 / 6.55 s | 11,484 / 11,548 | 11,632 / 11,664 |

CPU medians fell 4.8% and 8.2% respectively in these workloads. RSS changed
-0.7% and +0.6%; this is not evidence of general RAM savings. Raw samples and
retained-executable identity are in [measurement evidence](evidence/desktop-snapshot-cost-2026-09-22.json).
The earlier rooted kernel collector overhead is a different workload and was not
removed by this change.

## Validation and installed scope

Eight source suites cover the new snapshot contract, operator, context, identity,
weak-registry maintenance, viewer state, viewer resource cleanup and native-library
lifetime. The new regression includes expired approvals, invalid scopes, detached
arrays, active/expired overlay modes and exactly one Stop. Native lint passes;
the operator retains its existing advisories and the benchmark has an unused
loop-index advisory. Disposable build and portable lock publication pass.

The exact frozen candidate also passes authenticated disposable X11 tests for
enrollment cancellation/mismatch/retry, existing-code preservation, actual MCP
input/capture/streaming, adaptive stream pressure, one-event quota, Stop, signal
cleanup and viewer parent-pipe failures. Closed-inventory verification succeeds
before and after execution. No personal desktop or personal enrollment is used.
Fixed user-service tests are skipped to preserve the active personal session.

An initial direct invocation of the native GTK lifecycle fixture outside its
required native/display setup failed library acquisition. It was not counted as
a passed semantic suite; the frozen-launcher acceptance tests provide the actual
native validation. No failure was hidden by weakening the fixture.

The verified 93-file release is configured for the next new Codex/viewer session:
`e03a298a36dd586a865226f4d04899177d42da2e8916d7c127d24e01efe6f3cc`.
Only `src/desktop_operator.sapp` differs from the previous release. Inventory
payload is 34,763,187 bytes, 186 bytes larger. Retaining the previous release adds
one full release copy on disk; this update does not claim disk savings. Active
personal sessions were not restarted. Other configuration and enrollment metadata
were preserved; enrollment contents were not read.

[Validation evidence](evidence/desktop-snapshot-validation-2026-09-22.json) records
the source suites, native checks, installation and absolute synthetic-viewer
observations. Actual frame-pipeline CPU has not been compared before/after.

Graphify AST refresh completed successfully and its process group exited. This
does not establish semantic analysis of PBLang source.

## Remaining work

The measured snapshot loop does not establish whole-session streaming acceleration,
lower GPU/NPU usage, less disk I/O or shorter GC pauses. The native acceptance
tool records absolute viewer/operator/worker observations, with shared pages
counted repeatedly and the supervisor/X server excluded; these are not a paired
before/after streaming benchmark.

Kernel collection pauses, self-hosted closure-capture compatibility, general
runtime/FFI ownership, replacement of existing foreign boundaries and broader
platform/device validation remain open. The kernel collector and self-hosted VM
are still absent from this desktop package; they cannot safely substitute for
missing retained-runtime roots. No EnterpriseOrg server was used.
