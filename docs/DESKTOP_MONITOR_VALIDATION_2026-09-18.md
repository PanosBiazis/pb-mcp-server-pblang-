# Local dashboard, activity monitoring and resource work

The local GTK operator now has a PBLang dashboard using the six navigation
sections of the retained Rust dashboard: Overview, Agents, Bus, Tools,
Security and Metrics. The reference `src/bin/pb-dashboard.rs` and
`crates/pb-dashboard/src/main.rs` use demo data and explicitly say live gateway
polling/control is not wired. They were read only. No demo agents, audit events,
metrics, authenticated model identity or working multi-agent bus are claimed.

The new dashboard shows the current local connection and private transport
observations. Unknown operation names collapse to a fixed generic label.
Arguments, results, typed text, screenshots and credentials are not retained
by the monitor. It has constant-size state, no persistence, network listener or
additional capture/polling channel. Timing/counters live in the existing Python
polyglot supervisor; normalization, presentation and the new dashboard are
PBLang. C GTK/X11 adapters and the retained native interpreter still remain.
This is not a complete migration of all Rust product surfaces or dependencies.

The operator and viewer now use a lightweight lifecycle query instead of
building complete display snapshots just to test Stop. Finished startup-sharing
logic no longer constructs another snapshot on every loop. Unchanged widget
sensitivity is not sent repeatedly through the native ABI. The dashboard
creates its window only when opened and refreshes text at most four times per
second, only drawing changed text. Stop/button checks remain at the existing
25 ms loop interval; approval, heartbeat, replay bounds and revocation are
unchanged. Optional Low power keeps a visible static badge/border instead of
pulsing opacity. Animation remains the default; the preference is per session.

## Measurements

Reproduction: export the Python block in
`bench/desktop_operator_resources.sapp` with the PBLang polyglot maintenance
workflow, then supply the before/after frozen artifacts and exported verifier
helpers. The fixture uses authenticated disposable X11, no personal display,
seven alternating-order runs per artifact, two warmups and five two-second
samples. It waits for sharing readiness before the same settling interval.
Both configurations have sharing enabled and the indicator animated, without
frame capture or input; the dashboard is closed in both. Tick resolution is
10 ms. Summed RSS counts shared pages repeatedly and is not whole-machine RAM.

Final exact-artifact results are in
[the raw idle measurements](../bench/results/2026-09-18-desktop-monitor/idle-final.json).

| Metric | Before | After |
| --- | ---: | ---: |
| Median UI + worker CPU per 2 seconds | 40 ms | 40 ms |
| p95 CPU, nearest rank | 50 ms | 50 ms |
| Median summed RSS | 150,888 KiB | 147,208 KiB |
| Observed physical read/write bytes during samples | 0 / 0 | 0 / 0 |

This is approximately 2.4% lower summed RSS, with **no demonstrated CPU speedup**.
The initial run showed 70 versus 40 ms median CPU but overlapped other validation
and used a fixed startup delay. That provisional result is retained separately
as `idle-preliminary.json`, not used as a final performance claim. One repeat
failed its sharing-readiness assertion; the benchmark now explicitly waits
for that precondition rather than sampling an unready window.

The final live-view acceptance also collected
[active-view measurements](../bench/results/2026-09-18-desktop-monitor/viewer-active.json):
median 770 ms CPU per approximately one second and 326,720 KiB summed RSS for
viewer + operator + worker while requesting actual synthetic X11 frames at
2 fps. This is not a before/after comparison. It confirms substantial capture,
validation and image-display cost remains; idle UI improvements do not solve
that workload. GPU, compositor, NPU and peripheral consumption were not measured.
The steady-indicator option was functionally tested, not given an unmeasured
GPU savings percentage. Zero sampled disk writes excludes startup, capture
scratch space, caches and other processes.

The new frozen package is 34,741,700 bytes in 90 files, 10,336 bytes larger than
the preceding package. Its pin is
`d5cb838db4ec12c7189014bbc08f5a94d105f434260583da3f6e70cfabbda643`.
No artifact-size or temporary-space reduction is claimed. Earlier installed
releases and configuration backups remain available for rollback.

## Verification and limits

- 241 transport/maintenance tests passed, including activity counters,
  malformed/unknown labels, failure reporting and no argument/result retention.
- Seven PBLang integration suites and the stateful transport checks passed
  against a disposable copy of the frozen package. Tests cover observed running
  and completed calls, blocked native effects, cancellation, Stop, replay,
  timeouts, bounded frames, file quota and cleanup.
- Native GTK tests passed: six dashboard tabs, close without disconnect,
  dashboard Stop during blocked input, steady but visible indicator, consent,
  saved preferences, revocation, minimize/restore and window close.
- Full exact-package native acceptance passed for X11 capture/input/streams,
  service isolation, signals, parent loss, menu Stop, viewer cleanup and
  unchanged hashes after execution. Synthetic displays and enrollment only.
- Lint completed on 12 touched PBLang files with warnings from the retained
  linter (including existing unused-variable/NaN-check reports); no lint errors.
  No native source adapter, permission policy or cryptographic primitive changed.
- Manual review checked the telemetry path for private content, bounded state,
  label injection and accidental authority changes. No assurance of complete
  security or cross-platform support is claimed.

Two runs of the much larger full-source test fixture failed the artificial
2-second startup deadline before the intended blocked-call tests. The exact
packaged fixture starts in roughly 0.5 seconds and passed those unchanged
2-second timeout tests. The failing larger-fixture results are not described
as full-tree passes, and the product deadline was not relaxed.

The installed Codex configuration points to the new verified package; startup
sharing and remembered input settings were preserved. No local code or saved
approval was read/changed by the installer. Actual AI tool usage of this new
installation still needs a reconnected client: desktop tools were not callable
in the current conversation. All 230 unrelated recorded file hashes were
preserved. No EnterpriseOrg server was used.

Remaining work includes sustained-frame CPU/RAM and scratch-space profiling,
platform GPU/compositor measurements, a native-byte-buffer path that preserves
PNG validation, full gateway/agent/bus integration, provider-supported model
telemetry and replacement of remaining foreign/runtime dependencies. The
existing per-connection MCP request-count and stream-frame quotas still apply.
