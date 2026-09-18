# Desktop transport: long-running operator memory failure

## Evidence and implementation

Local service metadata identified a retained PBLang **operator UI** abort on
2026-09-18 at 22:58:33 EEST. Symbolication of the installed binary resolves its
stack to `str_to_bytes`, allocation failure and abort. No core contents, screen
contents, unlock code or personal input were read for diagnosis.

The runtime container registry keeps weak entries until explicit cycle
collection. The UI repeatedly allocates temporary arrays/maps at its 25 ms
event-loop cadence; none of the long-running desktop loops previously invoked
collection. A synthetic operator workload reproduces allocation failure under
an unchanged per-run memory ceiling; enabling periodic upkeep completes it.
This establishes a concrete failure path, not a claim that every possible
desktop disconnect has the same cause.

`src/desktop_memory.sapp` invokes the existing collector every 256 completed
turns. Operator and viewer call it after event handling/heartbeat work; the
worker calls it after emitting a completed reply. Each loop owns its counter.
The change is PBLang source only; the retained runtime and existing native
boundaries remain. It does not introduce limits on session duration or events,
raise process limits, restart a session or replay a request. Live native handles
are deliberately outside the collector sweep in this retained runtime.

## Validation

- 241 existing transport/maintenance Python-boundary tests passed.
- Eight PBLang integration suites passed, including 65,536 maintained snapshots
  checking live aliases, closures, UI state, no grants and terminal Stop.
- Stateful worker tests completed 768 local reviews across collection cycles,
  retained an active lease, performed exactly one synthetic effect, and stopped.
- Existing cancellation, denial, input/capture/native hangs, framing, duplicate
  messages, EOF, heartbeat timeout and cleanup checks passed without replay.
- Real GTK/X11 tests on an authenticated disposable display passed: remembered
  approval/revocation, overlay, dashboard, minimization and Stop during a blocked
  input. Stop in that test completed in approximately 308 ms.
- Frozen-release tests passed for real synthetic capture/input/streams, viewer
  images and Stop, parent EOF/data, SIGTERM/SIGHUP, and child cleanup. Both viewer
  and operator stayed alive while unmapped for 14 seconds, spanning multiple
  collection cycles. The frozen inventory remained unchanged.
- Tests which replace the fixed personal systemd user unit were explicitly
  skipped using `--no-user-service`, preserving the user's running connection.
  Those service operations have not been revalidated in this slice.
- Eight touched PBLang files passed lint. The isolated desktop package build
  passed and its dependency locks were published with `tools/pblock.sapp`.
- Own review: collection is outside native input effects, traverses live roots,
  does not change authorization or queues, and does not close native handle
  tables. No safety deadlines, permissions or screenshot validation were relaxed.

## Reproducible measurements

Use `bench/desktop_memory.sapp` in a writable copy of the frozen desktop package,
with portable locks refreshed. Set `PB_MEMORY_BENCH_MODE` to `before` or `after`
and `PB_MEMORY_BENCH_ITERATIONS` to `60000` or `1000000`. Run the same retained
binary with a **512 MiB virtual-address ceiling for the synthetic test only**,
core output disabled, and record CPU, wall time and peak RSS with `/usr/bin/time`.
No actual display or network is involved. The `before` mode is intentionally
expected to fail the million-snapshot stress case; use only synthetic data.

Two warmups and five alternating measured samples per mode, identical workload:

| 60,000 snapshots | Before median / p95 | After median / p95 |
| --- | ---: | ---: |
| CPU seconds | 1.74 / 2.29 | 1.81 / 2.12 |
| Wall seconds | 1.75 / 2.30 | 1.82 / 2.13 |
| Peak RSS KiB | 48,776 / 48,880 | 11,512 / 11,824 |

Median peak RSS fell about 76.4% **in this synthetic workload**. Median CPU rose
about 4%; no zero-overhead or general acceleration claim is made. Background
machine activity and coarse timing remain sources of variance.

At one million snapshots, the unmaintained workload aborted on allocation
failure (245,580 KiB peak RSS). The maintained workload completed with
11,536 KiB peak RSS. Timings of an aborted and completed run are not comparable.
Raw samples: [measurements](../bench/results/2026-09-19-desktop-memory/measurements.json).

The two intentional baseline aborts produced OS-owned compressed diagnostics
totalling 43,534,262 bytes (about 41.5 MiB), despite the process core-size limit
being zero: this host uses a piped system core collector. These runs contained
synthetic data only. The diagnostics were not opened or uploaded. Removal was
attempted for those two exact test artifacts but requires administrator access;
they remain outside the repository. Other temporary test packages were removed.

The active native viewer still consumed substantial CPU in its separate short
test (median 1,000 ms CPU per roughly one-second sample, summed RSS 348,940 KiB
across operator/viewer/worker). That is not a paired performance comparison;
shared RSS is double counted and capture/PNG cost remains unresolved. No GPU,
NPU, peripheral, day-long soak or universal platform claim is made.

## Installation

Verified release pin:
`1f206d8b34af361e0e7944a070ca8df64a7795009ebd4f8feae432b41bda647a`.
91 files, 34,742,556 bytes: 856 bytes more than the previous package.
Codex and the local viewer launcher now select this release. Existing local
preferences and enrollment were preserved; other MCP profiles were unchanged.
The already running connection still uses the previous release until the client
reconnects. Read-only status succeeds on that connection; it is not evidence of
the new release having loaded into it.
