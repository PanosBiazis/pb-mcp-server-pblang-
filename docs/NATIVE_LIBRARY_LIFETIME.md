# Native UI library lifetime and desktop update

The PBLang GTK facade now owns a four-handle acquisition ledger. On partial
acquisition failure it attempts release of every successfully acquired library,
in reverse order. On normal close it attempts ABI, libc, GLib and GTK release,
even if an earlier release throws. Removal before invocation and a closed flag
prevent automatic retries or duplicate release on repeated close. This applies
to the viewer, Local Control and code-enrollment window through their existing
shared GTK facade. It does not change rendering calls or add per-frame work.

The new module is PBLang only. Its loader/releaser injection is a trusted local
test seam; library names and production lookup remain fixed in source. Original
foreign library errors are not retained. Acquisition, cleanup and combined
failure have separate generic messages; a close error now surfaces after all
remaining closes have been attempted. The original error text cannot currently
be preserved by the retained exception API.

This completes the partial-acquisition and sequential-library-close gaps noted
in [viewer resource scope validation](VIEWER_RESOURCE_SCOPE_VALIDATION.md).
It does not guarantee recovery from OOM during bookkeeping, abrupt termination,
a native crash or a hanging native call. A failed release is an attempted release,
not proof the OS freed that resource. The general object/cycle collector, other
FFI resources and other OS backends remain unfinished. Existing foreign GTK,
transport and maintenance boundaries remain active; they were not deleted or
represented as pure PBLang replacements.

## Tests and reproducibility

`tests/integration/desktop_native_libraries_test.sapp` runs all 30 combinations of
successful/failed acquisition positions and single/all release failures. It
checks fixed load order, no later loads after failure, retained successful
handles, reverse release order, exactly one attempt, continued release after
failure, repeated-close behavior and surfaced errors. The self-hosted companion
runs the same test through the PBLang frontend. Both passed, as did retained lint
and self-hosted source checks; the retained linter reports false unused-variable
warnings for three values used in negated conditions.

The existing [maintenance workflow](POLYGLOT_MAINTENANCE.md) exported reviewed
polyglot helpers and passed 245 tests. Build the current desktop candidate with
`build_desktop_release.py` into a new directory. Use the resulting external pin
with `verify_desktop_launch.py --installed-release CANDIDATE --manifest-pin PIN`.
Here `--no-user-service` was supplied because the personal desktop service was
already running. That preserves the active session; it does not test a second
instance of the fixed production systemd unit.

The exact candidate passed authenticated disposable X11 tests for local
creation/cancellation of synthetic enrollment, real capture/input, one-event
quota, adaptive streaming, Stop, launcher termination and viewer parent-pipe
failure. Candidate hashes were unchanged after execution. All fixtures used
synthetic screens/codes, not personal enrollment or the user's display. The
existing temporary native shim was rebuilt, not replaced with new foreign code.

## Measurements and installation

[Raw streaming samples](../bench/results/2026-09-20-native-libraries/streaming.json)
use two warmups and five approximately one-second observations at requested
2 fps. Median summed viewer/operator/worker CPU was 650 ms per sample, p95
930 ms; median summed RSS was 295472 KiB, p95 298368 KiB. Summed RSS double-counts
shared pages and excludes the supervisor and X server. These are absolute
observations of the current candidate, not a before/after speedup or memory
reduction. Physical GPU/NPU/peripheral use, energy and total disk writes were
not measured. Broader device and sustained-load acceptance remain open.

The installed candidate pin is
`119e046de77c9b06751b4ddc02fca5d8b6be4a1ff2cd56d952588831b216e06f`:
93 files, 34762819 bytes, 5247 bytes larger than the prior installed bundle.
The copy was verified against the same external pin before and after publication.
Codex's desktop registration and the local viewer entry now select this release;
other MCP profiles are unchanged. Local enrollment file identity/size/mtime/mode
were unchanged, and both the old release and protected configuration backups
were retained for rollback. Retaining a rollback copy uses additional disk space.

The existing active desktop connection was not restarted. It continues using
its previous process image; a new connection is needed to use the update.
This is installation plus synthetic candidate acceptance, not evidence of a
fresh personal-desktop Codex input session or a rerun of the occupied production
systemd unit's containment tests. No EnterpriseOrg server was used.

The focused source review checked fixed library selection, ownership transfer,
partial acquisition, continued release, duplicate-close prevention and unchanged
native call paths. No new permission, network route or MCP tool was added. This
review does not certify the entire runtime or desktop subsystem. Graphify's AST
refresh is separate from semantic PBLang verification.
