# Local live desktop viewer

`PB-MCP Live View` is a PBLang GUI client of the same eleven-tool desktop MCP
profile. It displays consecutive PNG frames in memory and requests no keyboard
or pointer lease. This is an actual local viewer, not automatic video playback
inside a Codex conversation. A fresh Codex client discovers the same MCP tools;
the viewer does not call an AI model.

## Use

Launch the installed **PB-MCP Live View** application entry. Select **Start
viewing**, then enable screen sharing in the separate **PB-MCP Local Control**
window. Starting the viewer does not approve sharing. The local unlock code is
not needed for read-only viewing; never enter it in this viewer or send it in chat.
It remains part of the independent input-approval flow in Local Control.

Both windows offer Stop. Closing the viewer ends its session; minimizing the
viewer keeps its event loop active.
The viewer shows the received frame count and identifies itself as a local viewer
with no AI model/input control. The control window retains the declared client
identity, desktop scope and permission indicators. Declarations are not
cryptographically verified client/model identity.

Each viewing stream requests 2 fps and 120 frames. Actual throughput depends on
capture/validation/rendering cost. At exhaustion the image is cleared and Start
can open a new stream while local sharing remains enabled. There is no hidden
background recorder, file export or automatic session restart. Protocol request
capacity eventually closes the session; reopening requires a fresh local session.

Only one desktop service session is admitted per user. A standalone viewer and
a persistent Codex desktop connection cannot own it simultaneously. Close the
existing session first; a competing start fails instead of replacing it. The
viewer does not multiplex or impersonate a Codex/model connection.

The maintainer CLI uses the installed fixed service entry:

```sh
python3 -I -B "$PB_DESKTOP_RELEASE/transport/desktop_service.py" "$PB_DESKTOP_PIN" "$PB_DESKTOP_CONTROL" --viewer
```

These are locally configured release/enrollment locations, not MCP arguments.
The ordinary Codex registration omits `--viewer` and preserves its existing
external MCP pipes. Viewer mode is accepted only as this exact local flag.

## Implementation and security boundaries

- `src/desktop_viewer.sapp` owns initialization, explicit Start, local-sharing
  checks, cadence, response identity, frame sequence, image reuse and deadlines.
  It ignores screen text/instructions and never requests an input lease.
- `src/desktop_viewer_gtk.sapp` keeps the GUI event loop separate from the capture
  worker. It admits bounded JSON responses and renders only PNG image blocks
  from the fixed verified server. Fractional server milliseconds are rounded up
  to avoid early polls. An invalid response, timeout or image closes the viewer.
- The existing temporary GTK C boundary adds nonblocking dedicated pipe I/O and
  in-memory picture loading. It rejects noncanonical base64, unsupported headers,
  oversized files and dimensions before native image loading. The pinned capture
  worker has already performed full PNG validation/metadata removal; this is not
  an arbitrary server, URL or image-file viewer.
- Native loading uses GTK's documented [memory texture API](https://docs.gtk.org/gdk4/ctor.Texture.new_from_bytes.html)
  and [picture ownership contract](https://docs.gtk.org/gtk4/method.Picture.set_paintable.html).
  Encoded bytes and old textures are released after replacement. GTK/system
  libraries remain trusted, and the API is not a general untrusted-image sandbox.
- Viewer, operator and worker all run in the same existing contained service
  group, with the same no-IP-network/read-only mounts/temporary quotas. The
  independent Local Control window remains available if rendering or capture
  stalls. A Stop cannot retract a frame already displayed or undo an earlier
  separately approved input effect.
- A distinct parent-lifetime pipe is monitored before worker output. Wrapper
  death, EOF or unexpected data closes the entire viewer session, even though
  its internal MCP client is still alive. The lifetime descriptor cannot alias
  the approval or MCP pipes. No unit restart or takeover is added.

The supported entry is the frozen verified service, not invoking an extracted
renderer against arbitrary input. Linux x86_64/X11 and the installed GTK backend
are the currently tested combination. Personal-desktop model-issued acceptance,
other platforms and integrated Codex video playback remain unverified.

## Validation

Native PBLang tests cover explicit Start, no early capture, consent waiting,
fractional cadence, matching response IDs, image reuse, request deadlines,
malformed timing/sequence, Stop cleanup and absence of input requests. Authenticated
Xvfb tests display consecutive actual MCP frames and exercise viewer Stop,
parent EOF, unexpected parent data and contained-wrapper SIGKILL. They verify
three owned processes disappear and all three belong to the same service cgroup
in the contained case. Synthetic previews contain no personal screen content.

Transport tests additionally reject aliased/non-pipe lifetime descriptors before
spawning a child, and verify viewer mode retains the same service restrictions.
The existing capture/input/enrollment/containment suite is rerun for ordinary
Codex mode. Test harness cleanup checks the owned service invocation before
stopping it and avoids signaling a process group after reaping its leader.

Reproduce with [maintenance helpers](POLYGLOT_MAINTENANCE.md):

```sh
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_transport.py"
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_launch.py" --viewer-only
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_launch.py"
```

Viewer measurements use two one-second warmups and five one-second samples of
the viewer, operator and worker during actual synthetic X11 streaming. Summed
RSS counts shared pages repeatedly and excludes the supervisor/X server. This
is an absolute workload observation, not a before/after optimization claim.

### Recorded result

The 82-file release contains 34,654,827 bytes and has external manifest pin
`af83195b74fff995972b2af5faafbe3b30011bcb9e0a247a6bcfb2767447bf6b`.
The final run passed 227 transport/release tests, six native PBLang suites,
real worker transport checks and the full authenticated-X11 launcher/service
suite. All four viewer termination cases removed their owned children; observed
cleanup ranged from 15.7 to 83.0 ms in that run. These measurements are not hard
real-time guarantees. No personal screen or real enrollment code was used.

[Raw samples](../bench/results/2026-09-18-desktop-viewer/streaming.json) recorded
median 490 ms CPU per approximately one-second sample, with nearest-rank p95
950 ms. Median summed RSS was 278,796 KiB and p95 331,976 KiB. Samples varied
from 30 to 950 ms CPU, so five short observations do not establish sustained
throughput or an optimization. The existing retained interpreter, screen
validation and GTK processes contribute to this cost. Shared pages are counted
more than once; GPU/NPU and whole-machine memory were not measured.

The final source review checked local-only activation, unchanged permissions,
parent descriptor separation, Stop priority, bounded framing/decoding, image
ownership and process cleanup. No unresolved new blocker was found in this
slice. This is not a finding that the entire PB-MCP project is secure: X11
application isolation, authenticated model identity, other platforms and the
remaining project-wide review still require work.

The candidate and installed release both passed fresh real Codex app-server
discovery of all eleven desktop tools (0.486 and 0.521 seconds respectively).
Discovery called no model or desktop tool and is not personal-desktop acceptance.
The local application entry passed desktop-file validation. Installation changed
only the desktop release arguments; other MCP profiles and the local enrollment
were preserved. All 230 unrelated files in the preservation baseline matched.
Graphify updated its supported AST graph; this does not provide semantic `.sapp`
coverage. The current conversation still has no callable PB-MCP tool bindings.

## Scoped resource cleanup (source integration, 2026-09-20)

The source viewer now uses PBLang `resource_scope.with_scope` for its lifetime.
It attempts Stop, window destruction, buffer release and native closure in that
order, including when rendering fails. Each registered finalizer is attempted
once; an exception does not prevent the remaining finalizers from running.
The existing best-effort Stop still clears local model state even if its pipe
has disconnected; a successful cleanup report is not proof of remote Stop delivery.

Window and buffer slots are cleared before release, preventing implicit retries.
Previously ignored window/buffer cleanup errors now make the production entry
fail with `local viewer resource cleanup failed`. Rendering failures retain the
existing generic rendering/connection message. The scope separately records
body and cleanup failure status; it cannot recover the original host exception
message. The trusted `run_with(native)` seam is for lifecycle tests, not a new
MCP capability or a way to grant native access.

The render loop, image-generation reuse, cadence, framing limits, permissions,
and explicit Start behavior are unchanged. One resource scope is created per
viewer invocation, not per frame. No new resource limit, background collector,
latest-update queue or automatic foreign-code rewrite is introduced.

See [validation and measurements](VIEWER_RESOURCE_SCOPE_VALIDATION.md).
This section describes the source change, not deployment to the pinned local
Codex desktop bundle. Packaging and end-to-end acceptance of a new installed
bundle remain separate work.

Subsequent update: [native library lifetime and installed desktop package](NATIVE_LIBRARY_LIFETIME.md)
resolves the partial native-library acquisition/close gap and installs the viewer
scope integration for the next connection. Other limitations above remain.

## Revision-driven presentation (2026-09-23)

The GTK loop now uses the model's scalar `revision()` to avoid creating identical
state snapshots while idle. `snapshot()` still returns a fresh public map.
Deadlines, consent, Stop, input permissions, image reuse and polling cadence are
unchanged. This is not a background-recording or automatic approval capability.

See `examples/viewer_state_changes.sapp` for a synthetic client with no screen
access, and [measurements, installation and limitations](VIEWER_PRESENTATION_COST.md).
