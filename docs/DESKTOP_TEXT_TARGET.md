# Experimental selected-field text insertion

**Disabled, excluded from the installed release, and not ready for activation.**
The native PBLang → MCP → locally approved PBRemote lease → AT-SPI path inserts
exact Unicode text into an owned GTK4 entry. However, the strict activation test
fails when that entry changes to password mode: the tested GTK still reports
the ordinary TEXT role. Reported role checks do not establish password safety.
The test records this failure instead of treating successful insertion as a
completed safety gate. The installed desktop package and its permissions are unchanged.

## PBLang implementation and retained code

`src/desktop_text_target.sapp` owns PID/path selection, strict input validation,
reference lifecycle, one-way failure closure and no-retry behavior. Its lazy
constructor uses `src/implementation_switch.sapp`; `open()` is disabled and only
the isolated maintainer fixture explicitly calls `open(true)`. The existing
X11 target remains in source and disabled. Neither is an installed MCP selection
option. This follows the [retain/disable/replace policy](IMPLEMENTATION_MIGRATION.md).

The temporary `transport/desktop_text_abi.sapp` boundary calls libatspi, GObject
and GLib. It is an OS/IPC adapter, not a replacement implementation of those
libraries. It exposes signed 64-bit numeric wrappers matching the retained
runtime's actual FFI dispatch. The retained runtime does not dispatch the mixed
four-argument signature of the original library call. The small adapter instead
receives the bound object and a string, queries its current caret, and makes the
library call. It does not stage mutable requests, copy text into a persistent
buffer, invoke a shell, read field contents or fall back to global keyboard input.

The [AT-SPI insertion contract](https://gnome.pages.gitlab.gnome.org/at-spi2-core/libatspi/method.EditableText.insert_text.html)
uses a character offset and a UTF-8 byte length. The adapter keeps these distinct.
PBLang and the boundary both reject empty or oversized text; PBLang also rejects
NUL and other unsupported controls. The 4096-byte limit bounds a remote input
operation, not a PBLang program, compiler or library allocation.

## Current checks

- One explicitly supplied local Unix accessibility bus, with a constrained path
  and optional hexadecimal GUID. No automatic personal session-bus discovery.
  An unavailable explicit address does not fall back to a working ambient bus
  in the native test.
- One application matching the selected local PID, an explicit bounded path,
  and the same held object at every path position before each insertion.
  Selection makes no explicit label/text queries and does not log those values.
  libatspi can maintain its own metadata caches; this is not a guarantee that
  library internals never receive unrelated accessibility metadata.
- Supported reported TEXT/ENTRY roles; editable, visible, sensitive, showing and
  focused states; rejection of reported defunct, read-only, busy or stale states.
  The [state definitions](https://gnome.pages.gitlab.gnome.org/at-spi2-core/libatspi/enum.StateType.html)
  allow SENSITIVE without ENABLED. The tested GTK entry has that combination.
- Rechecking the path is necessary: the native hidden-field test demonstrated
  that toolkit state flags alone can continue to report a hidden field as shown.
  The changed path now closes the target instead of writing to the hidden field
  or the different field occupying its index.
- No target switching, automatic retry or global input fallback after failure.
  A second constructor cannot close the active backend. Only one native open
  attempt is permitted per worker; its ABI mapping remains loaded until worker
  exit because GObject type registrations outlive ordinary library unloading.
  Already initialized
  libatspi state is not taken over. Reference releases precede native shutdown.
  Cleanup failures are reported separately from stopped admission; the native
  test also checks libatspi's shutdown result for reported reference leaks.
- [PBLang lifetime history](DESKTOP_TARGET_LIFETIME.md) now latches reported
  focus, visibility, tree and identity changes. Restoring the old snapshot does
  not restore authority; event overflow also closes the binding.

All checks are observations of a cooperating application and OS library, not
authenticated application code or an application sandbox. The binding API belongs
to trusted local composition; it is not an independent permission system. Real
MCP effects still pass through PBRemote's owner-bound, locally approved lease.
Production integration must also bind the selected target to that approval.

## Reproduction and results

```sh
pblang run tests/integration/desktop_text_target_test.sapp
pblang build-polyglot tests/native/desktop_accessibility_probe.sapp --out-dir "$PB_TEXT_TEST_DIR"
# Required activation gate. Currently exits unsuccessfully on password mode:
python3 -I -B "$PB_TEXT_TEST_DIR/desktop_accessibility_probe_unnamed.py" --base-release "$PB_DESKTOP_RELEASE" --pin "$PB_DESKTOP_PIN"
# Explicit diagnostic mode reports every result, including failed_safety_gates.
# Exit zero here is NOT activation approval:
python3 -I -B "$PB_TEXT_TEST_DIR/desktop_accessibility_probe_unnamed.py" --base-release "$PB_DESKTOP_RELEASE" --pin "$PB_DESKTOP_PIN" --diagnostic
```

The fixture verifies the externally pinned base inventory, refuses extra or
linked artifacts, and copies it to a disposable package. It overlays the new
PBLang modules, compiles only the reviewed ABI, builds and republishes the copied
lock with PBLang's lock publisher. It creates a fresh cookie-authenticated Xvfb
display with TCP disabled and a private D-Bus session. No personal screen,
personal accessibility bus or real unlock code is used. Test supervision retains
process identity until group cleanup; it does not signal a PID after reaping it.

Observed native results:

| Case | Result |
| --- | --- |
| MCP input before local fixture approval | Rejected; absent from resulting field text |
| Approved `PBLang α42` insertion | Exact GTK changed-signal text; other field unchanged |
| Unsupported named key | Bridge and target closed; no fallback |
| Invalid explicit bus with working ambient session | No fallback/binding |
| Field becomes read-only, hidden, unfocused or removed after binding | Input rejected and target closed |
| Focus/visibility/editability loss followed by restoration of the same object | Old binding remains revoked |
| Remove/reinsert with a changed object path | Old binding remains revoked |
| Native event history overflows | Overflow stays latched; no partial history accepted |
| Field becomes password input after binding | **Failed: GTK reports TEXT and insertion is accepted** |

The pure PBLang suite covers malformed addresses, invalid paths/PIDs, duplicate
matches, unsupported roles/states, replacement objects at the same index,
Unicode/byte bounds, provider exceptions, strict results, reference cleanup and
no replay. These mock role checks do not supersede the real password-mode failure.

## Remaining admission work

Reliable password-field exclusion needs an independently enforceable application
contract or another supported backend; trusting this GTK role is insufficient.
Reported lifetime events are now latched, including tested restore transitions;
destroyed-object path reuse still needs a real regression test. Native library message
allocation and total request time still require a reviewed worker containment
boundary; per-call timeouts and bounded traversal do not prove whole-process
resource bounds. The UI must show and approve the exact target, and Stop must
terminate in-flight work independently of a blocked native call.

There is no pointer support, window-only capture, live target-selection UI,
application-behavior isolation, multi-platform acceptance or performance improvement claim
for this experimental backend. Status explicitly reports the missing password
guarantee and limits lifetime history to reported AT-SPI events. Further library replacement remains open;
this is PBLang policy plus a temporary native boundary, not pure-PBLang AT-SPI.

## Initial selected-field review (0abd70d)

The Astra review covered input/address admission, pointer/reference ownership,
actual retained-FFI signatures, no-fallback behavior, exact local lease composition,
failure cleanup and the gap between toolkit flags and observed GTK behavior.
The password-mode defect remains an explicit release blocker. This is not the
final project-wide security review or a finding that the entire product is safe.

Nine pure/existing desktop suites passed (the six existing desktop suites,
retained implementation-switch/window suites and the new text-policy suite).
Real stateful transport tests also passed initialization, duplicate rejection,
private approval, independent Stop/cancellation during blocked operations,
file quotas and malformed framing. The new native fixture passed exact Unicode
delivery, unavailable-bus refusal and four post-binding denial cases; its full
activation gate **failed** the password case. Seven new source/test modules
linted without errors, with retained linter style/unused-variable warnings.
The C boundary compiled with warnings as errors and GCC static analysis.

The copied package built with a repository-relative republished lock. All 230
unrelated files matched their preservation hashes. The installed stable manifest
still verifies all 82 files and excludes both experimental backends. No personal
desktop, EnterpriseOrg server or protected reference project was used. There is no
new before/after performance measurement or overhead-free claim for this slice.

The subsequent lifetime-history changes and their current measurements, tests
and remaining limits are documented in [DESKTOP_TARGET_LIFETIME.md](DESKTOP_TARGET_LIFETIME.md).

The [v2 state-history extension](DESKTOP_TARGET_LIFETIME.md#state-transition-extension-2026-09-18)
also rejects editability loss/restoration. Policy and ABI must be rebuilt as a
matched pair; a v1 observer is refused rather than assumed to observe all newly
required events. This does not resolve password classification or activate the
experimental backend.

[Backend ownership and shutdown](DESKTOP_BACKEND_CLEANUP.md) now connect protocol
disconnect to native target closure in the isolated fixture. The bridge has an
optional PBLang cleanup function, with one attempt and explicit failure status.
Independent guard tests also terminate native-blocked execution and cleanup.
Production selected-target containment and consent integration are still open.
