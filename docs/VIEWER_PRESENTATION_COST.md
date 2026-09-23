# Revision-driven viewer presentation — 2026-09-23

## Change

The PBLang viewer publishes a scalar `revision()` marker. It changes when a
request changes pending state, Start succeeds, an accepted response is consumed,
or Stop first runs. `snapshot()` remains a fresh public map; private mutable state
is not shared with a renderer. GTK creates a snapshot only when the marker changes.

Deadline handling, consent polling, frame requests, GTK event processing, explicit
Start, Stop, the 25 ms loop and 256-step memory maintenance stay active. This is a
single event-loop mechanism, not a cross-thread atomic synchronization primitive.
The existing request/session bounds keep the counter far below numeric precision
limits. A refused or malformed response still closes the viewer and clears frames.

## Measured component cost

`tools/benchmark_viewer_presentation.sapp` compares `PB_VIEW_POLICY=eager|changes`
with `PB_VIEW_WORKLOAD=idle|consent` on the same model. Each process handles 50,000
synthetic polls with identical input, memory maintenance, requests and final state.
One warmup, seven measured samples per variant, alternating order. Run with the
retained runtime from a clean package; use process CPU and peak RSS from `/usr/bin/time`.
This isolates presentation policy; it does not benchmark images, GPU or screen capture.

| Workload | Median CPU eager → changes | p95 CPU | Median peak RSS (KiB) | Snapshots |
|---|---:|---:|---:|---:|
| idle | 0.43 → 0.25 s | 0.50 → 0.30 s | 10560 → 10632 | 50000 → 1 |
| consent | 0.40 → 0.26 s | 0.41 → 0.27 s | 10620 → 10604 | 50000 → 1250 |

Component median CPU falls about 42% idle and 35% waiting for consent. There is no
general RAM reduction. Original eager presentation is retained in the benchmark
for comparison; no foreign implementation was silently removed.

## Native acceptance and limits

The previous installed release and candidates were checked on authenticated,
private Xvfb with real synthetic MCP PNG frames at 2 fps. Each measured session
had two warmups and five one-second samples. Viewer, operator and worker CPU/RSS
are summed; RSS counts shared pages repeatedly. Supervisor and X server are excluded.
These short sequential sessions are noisy and cannot establish a general speedup.

- previous: median summed CPU 910 ms/sample, p95 1020; median summed RSS 296832 KiB.
- candidate_first: median summed CPU 800 ms/sample, p95 1040; median summed RSS 298456 KiB.
- final_selected: median summed CPU 740 ms/sample, p95 1030; median summed RSS 301316 KiB.

Native checks passed frame display, consent, bounded input, Stop, parent EOF/data,
SIGTERM/SIGHUP and owned process cleanup. There were 245 transport/packaging test
passes, 16 selected PBLang integration suite passes, four lock/resource suite passes,
eight touched-file lint checks (existing warnings), and two example runs. The native
text-cleanup suite was mistakenly included in the headless selection; it refused to
open without its private accessibility bus/target. That fixture was not recreated,
so this is not a pass or a claim of full-suite coverage.

On the authorized Windows workstation, the retained Windows executable passed the
viewer revision model and quoted-path normalization tests. Only literal stdlib
imports were remapped into an isolated local fixture. No Windows GUI, lockfile
publication, GPU or NPU test is implied. The runtime digest was verified before
execution and the unique test directory/processes were removed afterward.

The final 93-file release was verified before installation and selected in the
existing Codex registration and viewer launcher. Existing enrollment metadata and
active service identity stayed unchanged. It activates on a new connection, not
inside the existing desktop session. Private rollback files/old releases remain.
The current tool channel does not become a fresh MCP client by editing its config.

Still open: safe Windows lock publication, GC pause/cycle work, full runtime/FFI
lifetime management, remaining polyglot replacement, measured GPU/NPU execution
and broader platform support. No EnterpriseOrg server was used; only the authorized
workstation and laptop. No whole Live View speedup or general memory saving is claimed.

[Raw measurements and selected release](evidence/viewer-presentation-2026-09-23.json)

Final review checked quoted delimiters, path identity/digest preservation, viewer
state invalidation and cleanup/consent boundaries. No new native code or external
capability was introduced. Existing foreign/runtime boundaries are not certified
by this scoped review. All 367 pre-existing changed files across the three repositories
matched the preservation snapshot. Graphify completed for PB-MCP; the PBLang refresh
was stopped after 35 seconds. Graphify does not provide semantic `.sapp` coverage.
