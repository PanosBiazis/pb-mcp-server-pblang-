# Observed displays and focused application

The local desktop profile now has eleven tools, including the
[pull stream tools](DESKTOP_STREAMING.md). The
`pbremote_desktop_context` takes an empty object and returns sampled monitor
geometry, the focused window identifier, and its application-class label.
It requires active local screen-sharing consent, like screen capture. The
ordinary status tool still returns no application or display metadata.

The operator window also displays this context locally, without transmitting it
to the MCP client. Its existing once-per-second review refreshes the sample;
public requests within one second reuse a detached cached value. Changing
screen-sharing consent clears the cache. A Stop or consent-revision change
during observation suppresses the public result. A sample older than three
seconds, or dated in the future, is not displayed as current. The UI continues
to label the scope as the desktop rather than implying application confinement.

## Native and PBLang boundaries

`src/desktop_context.sapp` validates and normalizes geometry, labels, timestamps,
and metadata flags in PBLang. `transport/desktop_context_abi.sapp` is the fixed
temporary C polyglot boundary needed to read X11 structures. It builds a
separate native library linked to X11, XRandR and libc, not GTK. No new Rust,
shell command, external probe process, screenshot, input effect or network
listener is involved in observation.

The native adapter uses XRandR 1.5 active-monitor records on the selected X11
screen. If unavailable, it explicitly reports virtual root geometry instead
of claiming to have enumerated physical monitors. Logical RandR monitors can
be virtual or cloned; their count is not proof of physical hardware count.
Other X11 screens are not silently combined. Focus on another screen yields an
unknown application rather than associating it with this screen's geometry.

Application observation uses XGetInputFocus and at most 16 ancestors, reading
only the bounded WM_CLASS property. It does not read window/document titles,
command lines, process environments or monitor serial numbers. The application
class is supplied by an application and is explicitly unverified. Empty,
oversized, malformed or unsupported labels are unknown or replaced. Current
labels support up to 80 printable ASCII characters; control and bidirectional
markers are not rendered. This does not restrict keyboard text or PBLang source.

The OS API contracts are described in the [Xlib specification](https://www.x.org/releases/X11R7.5/doc/libX11/libX11.html).
The implementation is independently written around these APIs. The API's focus
and property observations are not authenticated identity or authority.

At most 16 monitor records, dimensions up to 32768, and 4096 native result bytes
are accepted. These are limits of this context capability, not the language.
An unsupported layout returns unavailable rather than a truncated valid-looking
layout. The worker runs the native query; the GTK event loop does not. The
existing independent transport deadline/Stop closes a stalled worker. Xlib,
XRandR, the local X server, runtime and owning account remain trusted boundaries;
this does not make an adversarial X server safe.

## Tests and measurements

Pure PBLang tests cover multiple monitors, invalid geometry, duplicate IDs,
malformed application bytes, display-label spoofing, old/future observations,
snapshot detachment and public consent/revocation. Real authenticated Xvfb tests
exercise a focused child window, ancestor application-class lookup, another X11
screen, oversized/control-character properties, screen capture, keyboard input,
Stop, client disconnect and effective service containment. A deliberately
blocked context provider is terminated by both Stop and sharing revocation,
without emitting input or a late result. This is not personal-desktop acceptance.

Validation on 2026-09-18 passed 226 transport/release tests, four native PBLang
context/operator/bridge suites, authenticated Xvfb launcher/service checks, GTK
operator responsiveness checks and lint on 20 touched PBLang files. A fresh
real Codex app-server client discovered all seven tools both before and after
local installation. This discovery did not call a model or a desktop tool.
The installed package pin is
`8bd0815e1ddb842b1fd7c3a6ff261b468cb53fc4a468062706cc3e9098c78ea4`;
its 78 files total 34,628,666 bytes. Existing profiles and local enrollment were
preserved. The context security review covered consent withdrawal during a
blocked observation, detached caches, stale results, bounded native properties,
untrusted application labels, cross-screen focus and independent Stop cleanup.

The reproducible [idle benchmark](../bench/desktop_context_idle.sapp) compares the
previous installed indicator package with the current package on the same
synthetic focused application. Two warmups per profile precede five alternating
one-second observations. [Raw results](../bench/results/2026-09-18-desktop-context/idle.json)
include both package pins.

| UI + worker measure | Before median / p95 | After median / p95 |
| --- | --- | --- |
| CPU per one-second sample | 20 / 20 ms | 10 / 30 ms |
| Summed RSS | 147664 / 148284 KiB | 148492 / 148752 KiB |

The 10 ms accounting resolution and five samples do not establish a CPU
improvement. Median summed RSS rose by 828 KiB (about 0.6%); shared pages are
counted in each process, so this is not exclusive physical-memory consumption.
The measurement excludes the supervisor, X server and other services, and does
not cover active capture/input or large monitor layouts. No zero-cost claim is
made. The native context library's direct dependencies were inspected separately
and contain no GTK library.

## Still unfinished

An [experimental window-bound keyboard backend](DESKTOP_WINDOW_TARGET.md) now
tests lifetime, focus and XID-reuse rejection. It is disabled by default, absent
from the installed release, and fails actual GTK4 text-consumption acceptance.
It does not complete the target-selection/enforcement requirement below.

This observes a changing environment; it does not restrict input or capture to
a chosen monitor/application. Actual target selection and per-action enforcement,
integrated Codex video playback, verified model identity, personal-desktop/model-issued tool
acceptance and non-Linux implementations remain separate unfinished work. A separate [local viewer](DESKTOP_VIEWER.md) displays approved MCP frames. The
context tool never grants itself input or changes focus. The broader final
PB-MCP security review remains open until all remaining functionality is done.
