# Installed desktop stream and encoder update

On 2026-09-23 the locally selected Codex desktop and Live View release was updated
to `b5ef51d4fa9aee8b4b0e51de73762cb6875f656b50ab2fbf95755e34400d1ba8`.
The package contains 93 files and 34,765,979 payload bytes. Only three source
modules changed compared with the previously selected package:

- `src/desktop_stream.sapp`: clear cached image references before backend close,
  including when cleanup throws; retain the identifier for an explicit retry.
- `pbremote/core/frame_delta.sapp`: compare equal frame regions in small blocks
  and avoid scanning when a useful delta is impossible. Exact reconstruction,
  hashes and full-frame fallback remain compatible.
- `pblang/stdlib/windows_native_abi.sapp`: the separately tested batch-write
  improvement. Its Windows performance does not imply an improvement in this
  Linux desktop session.

The three package lockfiles were rebuilt and published using PBLang's portable
lock publisher. The builder used committed dependency sources plus the single
reviewed PBRemote encoder change. Unrelated dirty source files were excluded.
No approval policy, enrollment credential, input/screen preference, protocol,
native ABI shim or transport implementation changed.

## Activation and rollback

The selected release takes effect on the **next new local session**. An existing
personal desktop session was left running; its main PID and service invocation
were unchanged during installation. Do not start repeated clients to force an
update while the single-session service is occupied. Stop the current session
with its local Stop control when ready, then reconnect the desktop client or
open Live View.

The old frozen release and private configuration backups were retained for
rollback. The new inventory was checked before configuration publication and
again afterwards. Other Codex configuration values, the enabled state, the
viewer Stop action and enrollment-file metadata were preserved. No local code
was read into the transcript or generated automatically. Retaining an additional
release costs approximately 34.8 MB; this update does not claim disk savings.

## Verification and limits

- 245 transport/packaging tests passed from a fresh maintenance export.
- The final package's exact bytes passed isolated native X11/GTK acceptance:
  enrollment failure/success paths, denied capture before approval, MCP discovery,
  synthetic keyboard input and quota, capture, adaptive streaming and frame
  budget, context privacy, Stop, signals, viewer parent EOF and invalid input.
- Ten PB-MCP integration suites passed with the final PBRemote encoder, alongside
  its boundary/reconstruction and 100-transition tests. The synthetic examples
  require no personal desktop.
- Both the final frozen package and the existing installed package were verified
  unchanged after testing. Test processes used a separate authenticated Xvfb
  display; the personal display and code were not used.

The fixed user-service containment tests were skipped to preserve the existing
personal session. The transport/service files themselves are byte-identical to
the prior installed release. This run does not prove that an active Codex tool
connection switched versions or that the current personal session has the fix.

PBRemote's paired Linux/Windows encoder benchmarks demonstrate faster encoding
for the measured sparse, unrelated and small-frame workloads. They do **not**
demonstrate faster end-to-end live viewing, lower GPU/NPU consumption, or general
RAM savings. Absolute synthetic-viewer observations are recorded separately;
they are not a matched before/after experiment.

The desktop runtime still uses the retained executable and existing polyglot OS
boundaries. This update does not enable the kernel cycle collector or self-hosted
VM in the desktop product. Windows lockfile publication, general cycle/FFI
ownership, long collection pauses, complete polyglot replacement and broader
device/platform support remain open. No EnterpriseOrg server was used.

[Installation and validation evidence](evidence/desktop-frame-delta-install-2026-09-23.json)
