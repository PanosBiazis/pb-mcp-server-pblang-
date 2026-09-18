# Desktop input limits and background operation

This slice adds PBLang total input budgets, independent duration/event controls,
authenticated version-2 saved preferences, confirmation for finite reconnects,
background operator/viewer lifetime, a fixed current-user Stop launcher, and a
larger activity badge on high-resolution X11 monitors with an available font.

## Verification

- 240 maintenance/transport tests passed. Fourteen touched PBLang files passed
  lint. Builds and portable-lock publication ran in isolated test/release trees.
- Seven desktop integration suites and the stateful transport gates passed.
  Budget tests include exact expiry, backward clock, malformed numbers,
  unlimited counters, a 514-event allowance spanning internal renewal, rejection
  of event 515, insufficient move-and-click quota without a partial effect,
  stale review tokens, signed/tampered limits and legacy preference compatibility.
- Real GTK/X11 tests exercised finite and unlimited preference controls, local
  warning/confirmation, saved reconnect, cancel, scope restriction, deletion,
  revocation and unchanged credential privacy. Both operator and viewer survived
  unmapping for six seconds and could be restored. Window close and Stop still
  ended the session. This is X11 unmap/restore evidence; an actual window-manager
  minimize button on every desktop environment is not claimed tested.
- Native acceptance of the exact frozen artifact passed actual synthetic X11
  input/capture, one-event quota, stream budget, context privacy, service
  containment, signals, client loss, Stop during a blocked action, viewer
  background operation and the new application-menu Stop command.
- The Stop menu command removed the synthetic service and all three native
  worker/operator/viewer processes. No personal desktop or enrollment was used
  by these acceptance tests. The installed preference and local code were not
  altered by installation.
- Manual defensive review covered private-channel-only limit changes, exact
  review binding, no renewal-based quota reset, no silent finite reconnect,
  signed limits, no input replay, foreground confirmation, retained background
  heartbeats and termination ownership. No Daybreak invocation was attempted.
- All 230 unrelated local file hashes were preserved. No EnterpriseOrg server or
  external source project was modified. Graphify AST refresh completed; it does
  not establish semantic PBLang coverage.

## Artifact and costs

The installed manifest pin is
`7fff670736f235149ef1444a025c7aa041223f914106c286b133634a38d07ba6`:
88 files, 34,729,554 bytes, 12,147 bytes above the previous artifact. PBLang
runtime and PBRemote dependency bytes are unchanged from the previous release.

Two warmups and five one-second synthetic operator idle samples measured
20/20/20/10/20 ms CPU (median/p95 20 ms), RSS 112,720 KiB. These exclude the
X server and compositor and are not a paired before/after benchmark. Whole
viewer/operator/worker samples at requested 2 fps measured median 700 ms CPU
per second and summed RSS 291,648 KiB, counting shared pages repeatedly.
The viewer therefore still has substantial cost; no speedup, zero overhead or
general RAM improvement is claimed. Animation may defeat unchanged-frame reuse.

## Limits

Only Linux/X11 is verified. Finite input time uses host wall-clock deltas and
revokes on backward movement; no monotonic-time guarantee is claimed. An
already admitted operation is subject to its existing operation timeout.
The dialog reports total authorization, while internal leases remain bounded.
Unlimited authorization does not remove the existing 4,096-request MCP replay
ledger; a fresh connection is required when that ledger fills. The live-view
stream has its separate frame budget. High-resolution font enlargement has a
fixed-font fallback and is not proof of universal DPI or multi-monitor support.

See [local controls and termination](DESKTOP_LOCAL_PREFERENCES.md) for setup,
finite/unlimited selection, remembered approval semantics and termination.
