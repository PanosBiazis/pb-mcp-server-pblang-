# Experimental window-bound keyboard backend

**Disabled by default and not included in the installed desktop release.** This
is a tested foundation for application targeting, not completed per-application
control. In particular, a real GTK4 text entry did not consume the directed core
X11 events. The stricter GTK acceptance gate therefore fails and activation as
general application control is not permitted by the current evidence.

A separate [selected-field AT-SPI backend](DESKTOP_TEXT_TARGET.md) now passes
actual Unicode insertion through PBLang/MCP in GTK4. Its password-mode safety
gate fails, so it also remains disabled. The X11 implementation and its original
acceptance gate are retained unchanged; there is no automatic fallback between them.

## Implemented behavior

`src/desktop_target.sapp` accepts a trusted-local window binding and implements
PBRemote's normalized input-executor contract. Input still requires the exact
PBRemote owner-bound, locally approved lease when composed through the MCP bridge.
The experimental API accepts printable ASCII text up to 256 bytes and fourteen
portable named keys. Unsupported input closes the binding. Pointer operations,
Unicode text, window selection UI, window-only capture and other platforms are
not implemented here. These are limits of this inactive backend, not PBLang
application/compiler limits; no working profile was reduced to these capabilities.

`Target.open()` is disabled. A reviewed local integration fixture must explicitly
use `Target.open(true)`. The [PBLang implementation switch](IMPLEMENTATION_MIGRATION.md)
refuses activation before FFI loading and preserves the retained implementation
in source. No new MCP tool, install change, global input fallback or implicit
activation was added. Public status expressly reports that capture is not
restricted and application consumption of submitted events is not verified.

The temporary `transport/desktop_target_abi.sapp` OS boundary holds one dedicated
X11 connection and an owner-specific binding handle. A second constructor or a
stale handle cannot close or replace the current owner's binding. The target's
lifetime is watched on that connection. Destruction, unmapping or reparenting
latches it invalid; mapping or reparenting back does not restore it. Queued
lifetime events are checked before inspecting the current window attributes,
so recycling the same numeric XID cannot restore authority.

At submission, focus must be the target or one of its descendants. Validation
and enqueueing use a bounded server-grab section, containing no subprocess,
sleep, image encoding or application callback. Events name the exact descendant,
never the current-focus pseudo-window, and do not propagate or use global XTest
injection. All text/key translation is checked before the first event. Failure
never replays the operation; a failure after partial delivery cannot undo it.

The design follows X.Org's [Xlib contracts for window events and server grabs](https://xorg.freedesktop.org/archive/current/doc/libX11/libX11/libX11.html).
A server grab is discouraged for long work and blocks other X clients while held;
its cost still needs measurement under representative loads before activation.
X11, local clients, native libraries and the dedicated serialized worker remain
trusted. These checks are not OS-level isolation from a malicious X11 client,
application authentication, proof of application consumption, or a guarantee that
an application's response stays inside its own window.

## Validation and unresolved acceptance

The pure PBLang suite covers invalid IDs, no silent retargeting, unsupported input,
strict provider results, disabled startup and idempotent closure. The native
fixture uses a newly created cookie-authenticated Xvfb server with TCP disabled.
It verifies actual key press/release events in an owned child window, exact text,
absence of events at a second window after focus changes, and invalidation after
destroy, unmap/remap and reparent/back. It also forces actual XID reuse across
fixture client reconnection and confirms that the old binding remains invalid.

A real PBLang run exercises MCP initialization and calls through the PBRemote
lease API. No input occurs before approval. The exact `PBLang42` event sequence
arrives at the bound child. Unsupported Unicode closes both the bridge and binding
without a global fallback. A second backend constructor leaves the first intact.

A separate real GTK4 entry is then checked for text consumption. On the tested
GTK 4.14/X11 combination it remains unchanged. The diagnostic run reports
`gtk4_text_consumed:false` and `general_application_control_ready:false`;
**its successful process exit is not GTK or general desktop acceptance**. The
`--require-gtk` gate retains a failing assertion for this missing behavior.
A future compatible approach must preserve target/lifetime and consent checks;
changing this assertion or falling back to whole-desktop injection is not a fix.

Reproduce from the source checkout with the retained PBLang compiler:

```sh
pblang build-polyglot tests/native/desktop_target_x11_test.sapp --out-dir "$PB_TARGET_TEST_DIR"
python3 -I -B "$PB_TARGET_TEST_DIR/desktop_target_x11_test_unnamed.py" --base-release "$PB_DESKTOP_RELEASE" --pin "$PB_DESKTOP_PIN"
# Required before general application-control activation; currently fails:
python3 -I -B "$PB_TARGET_TEST_DIR/desktop_target_x11_test_unnamed.py" --base-release "$PB_DESKTOP_RELEASE" --pin "$PB_DESKTOP_PIN" --require-gtk
```

The base release is externally hash-checked and copied to a disposable workspace;
source files are overlaid there and its lock is republished with the PBLang-native
lock publisher. Personal screens, real enrollment, installed package contents,
other MCP profiles and unrelated source changes remain untouched. No performance
improvement, cross-platform compatibility or complete PB-MCP security claim is made.

## Review outcome

The source review covered the separate owner handle, stale-ID lifetime queue,
bounded key translation, focus/enqueue critical section, no-global-fallback rule,
disabled constructor and cleanup. Native compilation with warnings treated as
errors and GCC's static analyzer passed. Seven changed/new `.sapp` code/test
files linted without errors; the retained linter emits style/unused-variable
warnings for some exact-boolean checks and a byte variable used in expressions.
Two new pure PBLang suites and the existing six native desktop suites passed,
along with the stateful transport failure/cancellation tests. The strict GTK
acceptance command exited unsuccessfully as documented above. This remains an
activation blocker, not a waived test or a passing application-control result.

All 230 unrelated files matched the preservation baseline. The externally pinned
installed viewer release was reverified unchanged, and contains no experimental
target module/ABI. Test processes were stopped and the desktop service remained
inactive. Graphify refreshed its supported AST graph; `.sapp` semantic coverage
and the final project-wide security audit remain incomplete.
