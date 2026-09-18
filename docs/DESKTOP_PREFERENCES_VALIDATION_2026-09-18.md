# Desktop indication and local preferences: validation

This change implements the requested perimeter/badge and both remembered-input
preferences for any locally named AI connection profile. It does not resume the
larger paused migration project or implement a general Rust-dashboard replacement.

## Evidence

- 240 declared transport/maintenance tests passed. PBLang lint completed for
  18 changed `.sapp` files, with existing-style diagnostics and no errors.
- Seven integration suites passed: cleanup, viewer, streams, context, identity,
  operator/trust policy, and the PBRemote composition bridge. Stateful transport
  checks covered malformed frames, duplicate IDs, EOF, heartbeat loss, deadlines,
  independent termination during blocked input/capture and no effect replay.
- Real GTK on an authenticated disposable Xvfb display exercised both checkboxes,
  the warning/confirmation dialog, cancellation, successful private persistence,
  reconnection without code, scope refusal, local Forget and record-removal revocation.
  A record removed after UI startup but before client initialization granted no input.
- Actual X11 overlay checks verified empty input regions on all five surfaces,
  pointer passthrough, unchanged input focus, opacity updates, argument bounds,
  hide/show and destruction. Synthetic images were inspected.
- The preference I/O ABI rejected unsafe modes, oversized writes and symlink reads;
  atomic replacement did not modify the symlink target. The PBLang policy rejected
  changed keys, cross-profile records, tampering and unsupported scopes.
- More than one 512-event lease executed with exactly one effect per call.
  Rolling typed-text policy survived the renewal boundary; a prohibited combined
  text was rejected before any corresponding effect. A two-effect move/click was
  renewed before its quota became insufficient, with exactly two effects.
- Frozen-release acceptance exercised real synthetic X11 input/capture and the
  native viewer, effective systemd restrictions, signal/EOF cleanup, integer MCP
  schemas and local release integrity. Persistent writes were allowed only inside
  the chosen profile directory; the enrollment directory and profiles parent
  remained read-only. No personal desktop or enrollment was used by these tests.

## Cost and limits

The tested frozen artifact contains 86 files and 34,717,407 bytes. Compared with
the preceding installed artifact (82 files; 34,657,790 bytes), this is 59,617 bytes
more. The retained runtime and PBRemote/stdlib dependency bytes were unchanged.

One synthetic operator-only sample set (2 warmups, 5 one-second samples) recorded
CPU times of 20, 20, 20, 20 and 20 ms (median 20 ms; nearest-rank p95 20 ms) and
112,628 KiB RSS/high-water RSS. This is not a paired baseline measurement, does
not include X server/compositor costs, and establishes neither a speedup nor
zero overhead. Capturing an animated badge can prevent unchanged-frame reuse.

Only Linux/X11 was exercised. Translucency needs a compositor; the tested Xvfb
fallback is opaque. The badge describes permission/session state and unverified
client declarations. A profile is a local connection capability, not attestation
of an AI vendor/model. Same-user or X11-session compromise is outside this boundary.
Screen sharing requires its own local switch. There is one active contained desktop
session per account. Cross-platform GUI/backend verification remains open.

Graphify AST update completed; it is not semantic coverage of PBLang `.sapp`.
The 18 PB-MCP and 212 PBLang pre-existing unrelated file changes were preserved.
No EnterpriseOrg server was used, and no code under `sw` was modified.
