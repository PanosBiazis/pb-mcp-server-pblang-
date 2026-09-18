# Local desktop operator

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

Status: PBLang presentation, approval logic and native GTK4 renderer pass tests on
a private Linux x86_64 Xvfb display with a synthetic worker. A local desktop
registration is installed; its current operator-selected enabled state is preserved.
This does not establish completed enrollment or actual-client acceptance. Offline
Codex tools use a separate installation.
No OpenAI API key, network listener or tunnel is needed for this local transport.

## Behavior and authority

The window displays screen-sharing/input status, requested scopes, duration and
remaining event quota. It warns that shared screen content may reach the AI
provider. Input approval requires the displayed private review token, a local
unlock code and a foreground window. The code field is cleared after an approval
attempt and whenever the reviewed request changes; it is not retained in the
presentation snapshot. This is not a secure-memory-erasure guarantee.

Grant controls are disabled while agent input authority is active. A waiting or
busy view cannot grant again; a fresh review is required. Input revocation and
Stop remain available. The guard terminates a blocked worker independently of the
UI. Stop ends the session and never retries an effect.

Normal close, hide/unmap, minimize or suspend closes the session. Focus loss
disables grants while allowing already approved work in the target application.
The renderer checks GTK's documented [toplevel state](https://docs.gtk.org/gdk4/flags.ToplevelState.html)
and [active window](https://docs.gtk.org/gtk4/method.Window.is_active.html).
These observations do not prove human presence or protect against unrelated
malicious software already controlling the same desktop account.

## Implementation boundary

- `src/desktop_operator.sapp`: detached presentation state, validation, exact
  review binding, grant suppression and terminal Stop.
- `src/desktop_operator_gtk.sapp`: native GTK widgets and event loop in PBLang.
- `tools/desktop_operator.sapp`: private operator entry. Its stdin must be a
  dedicated inherited Unix socket, never the MCP input stream.
- `transport/operator_gtk_abi.sapp`: `@c` block for the temporary fixed ABI adapter. The retained FFI
  dispatcher lacks some multi-argument void call shapes (including `i,s->v`).
  The adapter declares GTK's actual C prototypes, performs fixed calls and
  returns an integer zero. GTK `gboolean` arguments use C int, not C `_Bool`.
  The adapter also supplies bounded nonblocking socket reads/writes and a
  borrowed text pointer. It contains no approval policy, command runner,
  dynamically selected symbol or network listener.

The adapter is compiled only into the disposable test bundle with compiler
warnings treated as errors, RELRO and immediate symbol binding. No native binary
is committed. This does not validate older direct PBRemote GTK adapters, nor does
it eliminate the retained runtime/native dependency.

The loop processes at most 16 GLib event iterations and sleeps 25 ms. It sends a
heartbeat every 200 ms and requests a fresh review every second. Each receive is
bounded to 4 KiB; pending text is bounded to 16 KiB; outbound messages to 4 KiB.
The independent supervisor applies its own framing, output and time limits.
Tests use a 1.5 GiB UI address-space limit and disable core dumps. Address-space
reservation is not physical memory use; these limits are specific to the desktop
session, not general PBLang compiler/program limits.

## Reproduce

```sh
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_transport.py" --operator-ui
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_transport.py"
python3 -B -m unittest discover -s "$PB_MCP_MAINTENANCE_DIR/tests" -p 'test_desktop_guard.py'
```

The test constructs portable temporary dependency bundles and a cookie-protected
Xvfb display with TCP disabled. The fixture disables accessibility-bus autolaunch
and host session-bus access; screen-reader compatibility remains untested.
It does not capture or type on the personal
desktop. It builds the adapter, runs the pure presentation suite, starts the real
PBLang GTK UI and requests control through the actual MCP/guard/worker pipeline.
The provider used by this test is synthetic. Separate bridge tests exercise real
X11 effects; these results should not be conflated.

Coverage includes foreground rejection, detached snapshots, exact review tokens,
single activation, no nonce in the presentation, suppression of grants during
input authority, terminal Stop and malformed views. Native tests type a synthetic
unlock code, approve the displayed request, check sharing cannot be expanded
during active input, and press Stop during a blocked provider call. Additional
sessions test unmap, normal WM_DELETE_WINDOW and forced X window destruction.
Forced destruction may terminate GTK with a native error; missing heartbeat then
terminates the worker. It is not claimed to be a clean normal window close.

## Observed resource cost and limits

The final clean-checkout run used two one-second warmups and five one-second samples.
UI CPU samples were 20, 20, 20, 20, 30 ms (median 20, p95 30); process accounting
resolution was 10 ms. UI RSS/HWM was 122,176 KiB and virtual size 1,219,268 KiB.
These figures exclude the worker/supervisor and are not a before/after speedup.
The native GTK surface has meaningful idle CPU and memory cost.

That run observed Stop during blocked input at 102.8 ms, unmap at 20.9 ms,
normal close at 40.3 ms and forced destruction at 1179.2 ms. These are individual
test observations, not latency guarantees. Mesa was limited to one software
rendering thread; without this setting, an earlier bounded startup failed to
create a GLib thread. The test uses software rendering, not a GPU performance gate.

The final transport run passed 16 real-worker scenarios; all 20 Python transport
unit tests passed. A prior parallel run hit the deliberately short two-second
timeout during worker startup, before the intended blocked-effect check. The
serial repeat passed; timing-sensitive startup under load remains a test limitation.
Five touched PBLang files passed lint with existing analyzer-style warnings
(the intentional NaN comparison and closure/loop variable accounting). Temporary
builds republished portable locks before verification. Graphify completed its AST
refresh, but does not establish semantic PBLang coverage.

The [verified release launcher](DESKTOP_LAUNCHER.md) now passes whole-process
tests with real X11 input/capture. [Local credential enrollment](DESKTOP_ENROLLMENT.md)
also passes integrated tests. The [installed-package checks](DESKTOP_INSTALLED_ACCEPTANCE.md)
now exercise the selected frozen bytes on the current host. Remaining: personal
enrollment and actual Codex desktop acceptance;
actual-client checks of the [contained service](DESKTOP_SERVICE.md);
Windows/macOS/Android equivalents; production/runtime compatibility and resource
optimization. Other original PB-MCP browser/docs/service, AI and Graphify scope
also remains unfinished. No complete-implementation or absolute-security claim
is made.
