# Local desktop connection indicator

The PBLang operator window now displays the MCP client's declared name, its
optional declared model, the current sharing/input grants, and pending versus
idle activity. Stop remains available independently of these declarations.
The identity block is below the approval controls so it does not move the
code entry or approval buttons when the connection changes.

The first successful MCP initialization supplies `clientInfo.name` and optional
`params._meta["pb-mcp/model"]`. Both are unverified client declarations, explicitly
labeled as such. Missing metadata says `Not supplied`; no model is guessed from
the client name. ASCII labels are limited to 80 characters. Control characters,
bidirectional formatting and unsupported values are replaced, and GTK renders
plain text. This restriction affects indicator metadata, not PBLang source text
or international keyboard input. A failed or duplicate initialization cannot
replace the accepted identity. Snapshots are detached copies. Nothing is saved
to an identity log, and identity never grants capture or input authority.

The current Linux X11 scope is the desktop, **not one selected application**.
The indicator states that limitation explicitly. The new
[desktop context observation](DESKTOP_CONTEXT.md) displays reported monitor
geometry and the focused application's unverified class. It does not attribute
the local person's input or prove which remote model produced an action.
This is an on-screen status window, not a continuous video stream or
a persistent overlay on every monitor. Hiding/closing the window terminates the
session under the existing visibility/heartbeat policy.

The renderer only resubmits status/detail/identity label text when it changes.
It retains the existing 25 ms event loop and 200 ms heartbeat; there is no added
animation timer. No zero-overhead or whole-session speedup is claimed.

## Validation

Native identity, operator and protocol tests passed, including invalid/forged
metadata, snapshot mutation, repeated initialization, no effect from identity,
foreground consent and Stop. The real GTK test on an authenticated disposable
Xvfb display passed approval, Stop during blocked input, unmap, window-manager
close and forced window loss. The frozen launcher/service tests passed actual
synthetic keyboard input and PNG capture, one-event quota, concurrent-session
refusal, cgroup restrictions, client death/EOF and cleanup.

The operator-only idle measurement used two warmups and five one-second samples:
10, 10, 20, 10 and 20 ms CPU (median 10, p95 20), with 121,864 KiB RSS/HWM.
This excludes the worker, service manager and test display, uses coarse kernel
accounting and has no before/after comparison. It is not total desktop cost.

A separate attempt to capture the personal desktop through the installed
launcher received no local screen-sharing consent within five minutes. It
closed without receiving an image or granting input. Synthetic desktop success
does not establish successful personal-desktop or model-issued tool use.

## Reviewed boundaries and remaining work

Review covered the untrusted identity-to-local-UI path, bounds, plain-text
rendering, unchanged authority controls, and Stop/visibility behavior. Client
identity is not authentication. The native host, X server, owning account and
system libraries remain trusted; X11 still has broad desktop authority.
Real monitor/application selection, independently verified client identity,
integrated Codex video playback and non-Linux acceptance are unfinished.
A separate [local live viewer](DESKTOP_VIEWER.md) now displays approved frames. The broader final
PB-MCP security review remains required after the remaining implementation.
