# Target lifetime history in PBLang

The disabled [selected-field backend](DESKTOP_TEXT_TARGET.md) now consumes a
bounded history of accessibility events. A current-state check alone cannot
detect a target that lost focus, was hidden, or was removed and restored between
requests. `src/desktop_target_lifetime.sapp` makes those reported changes revoke
the binding permanently, even when a later snapshot looks usable again.

This closes a specific lifecycle gap. The backend is still excluded from the
installed release: GTK password-mode detection still fails. Event history cannot
recover changes that a toolkit does not report, authenticate application code,
or make a query and a later insertion atomic.

## Contract and responsibilities

The native adapter returns an internal `pb_mcp.target-events.v2` snapshot with
an exact boolean `overflow` and at most 128 event tuples. Each tuple contains a
transient numeric object reference, an event kind and an integer detail. It
contains no field text, labels, names or event payload values. It is not an MCP
tool result or persistent audit record. Unknown fields, malformed tuples,
unsupported kinds, invalid boolean-state details and lost history are rejected.

PBLang compares these observations against the selected application and the
held path to the target:

| Kind | PBLang revocation decision |
| --- | --- |
| Children changed | Revoke if the source is a held path object |
| Defunct | Revoke when a held object becomes defunct |
| Showing | Revoke when a held object stops showing |
| Focused | Revoke when the selected field loses focus |
| Parent or role changed | Revoke if the source is a held path object |
| Editable | Revoke when the selected field loses editability |
| Sensitive or visible | Revoke when any held path object loses that state |
| Read-only, busy or stale | Revoke when any held path object gains that state |

Version 2 requires the expanded subscription set. Version 1 snapshots are
rejected even when empty; they cannot establish that the new state transitions
were observed. Rebuild the experimental policy and native boundary together.
This is an internal disabled-backend contract, not a change to public MCP tools.
The AT-SPI `sensitive` state means available for interaction; it does not mean
that the content is confidential or that password detection is reliable.

Subsequent restoration events do not undo rejection. The owning text backend
closes its references and listener, refuses later operations, and exposes cleanup
failure separately from stopped admission. Unknown/overflowed history closes
the binding rather than dropping events and continuing. A fresh binding is a
separate locally approved session; this module cannot grant that approval.

The temporary native boundary registers twelve event subscriptions before
binding begins. It translates the public event categories into tuples; it does
not decide which application/path is authorized. It uses a fixed 128-entry array
and an 8192-byte serialization buffer. Pending event dispatch is limited to 128
nonblocking main-context iterations per drain; continued pending work also marks
history unavailable. Overflow stays latched for that native instance.

The [AT-SPI callback contract](https://gnome.pages.gitlab.gnome.org/at-spi2-core/libatspi/callback.EventListenerCB.html)
transfers ownership of each event to the callback. The adapter frees every event,
including ignored or overflowing observations, and releases subscriptions before
shutdown. It reads only the documented leading event fields, without retaining
the event's `GValue` payload. Registration failures close the partial listener;
no input is admitted from a partly registered instance. Runtime calls still
require the dedicated serialized worker.

These array/dispatch bounds do not bound libatspi's internal IPC allocation or
the execution time of each dispatched library callback. Event metadata comes
from the explicitly supplied accessibility bus, whose access is broader than
the selected field. Worker containment and production bus admission remain open.
Conservative rejection can also require reselection after a sibling-tree change.

## Actual native verification

The owned GTK fixture now restores focus, visibility and membership before
asking PBLang to inspect or use the target. It independently verifies the
resulting object's path, process and current usable state.

- Focus loss/restoration: the same object identity was restored; input was refused.
- Hide/show: the same object identity was restored; input was refused.
- Remove/reinsert: GTK supplied a different object path; input was refused.
  This is not evidence of destroyed-object path reuse.
- A burst of 256 focus round trips overflowed the native snapshot queue. Two
  successive reads both reported unavailable history, with no retained tuples;
  native shutdown reported no reference leaks.
- Exact Unicode insertion through an approved MCP/PBRemote lease still worked.
- Read-only, hidden, unfocused and removed targets were still refused.
- Password-mode transition still failed the strict safety gate. The backend
  remains disabled and is not installed.

The pure PBLang tests cover malformed snapshots, missing/unknown keys, bounds,
unrelated events, restoration after a revoking event, exact boolean-state values,
overflow closure and refusal after the queue has been drained. Native tests
verify producer overflow separately from the policy consumer. Together these
checks establish the stated event contract, not universal lifecycle coverage.

## Earlier resource measurements (six subscriptions)

The optional native fixture benchmark compares the retained target at commit
`0abd70d626ee818f32c70e1ce39383387c91a194` with the changed source, using the same
retained runtime, private display/bus, payload, lease sequence and compilation
flags. Each timed execution starts from an empty field and caret zero; reset is
outside the timed interval. Exact resulting text and an untouched second field
are asserted for every run. Three warmups per version precede seven alternating
samples per version; order reverses on successive pairs. The final measured run
was made after the other test processes had finished.

| Measure | Before median / p95 | After median / p95 |
| --- | --- | --- |
| Wall time, ms | 303.718 / 319.529 | 312.496 / 329.455 |
| Client process CPU, ms | 289.135 / 300.577 | 295.203 / 302.703 |
| Client peak RSS, KiB | 31,916 / 32,140 | 31,784 / 32,080 |

Median wall time increased about 2.9%, and CPU about 2.1%. RAM was approximately
unchanged; the small difference is not evidence of a general saving. p95 uses
nearest rank and is the maximum with only seven samples. Absolute timings varied
between runs; no acceleration or zero-overhead claim is made. CPU includes the
short-lived timing wrapper and PBLang client process, not the GTK application,
accessibility daemon or total machine consumption. Disk/GPU/NPU savings were not
measured. The installed runtime is unchanged and does not pay this experimental
observer cost.

Reproduce after extracting the native fixture as documented in
[DESKTOP_TEXT_TARGET.md](DESKTOP_TEXT_TARGET.md):

```sh
python3 -I -B "$PB_TEXT_TEST_DIR/desktop_accessibility_probe_unnamed.py" --base-release "$PB_DESKTOP_RELEASE" --pin "$PB_DESKTOP_PIN" --diagnostic --baseline-ref 0abd70d626ee818f32c70e1ce39383387c91a194
```

Diagnostic exit zero reports measurements and failures; it is not activation
approval. Omitting `--diagnostic` retains the failing password-mode assertion.
The fixture owns and removes its display, private bus, GTK app, copied packages
and measurement files. Personal screen/session/unlock data are not used.

Remaining admission work includes reliable sensitive-field handling, destroyed
object-path reuse, a reviewed worker/IPC boundary, exact-target consent UI,
independent Stop for a blocked native call, pointer/capture scope, real client
acceptance and other operating systems. Full library replacement and language-wide
code-disable support are separate unfinished requirements; retained code is preserved.

## Review scope

The Astra review covered callback ownership, bounded serialization, malformed
event rejection, overflow persistence, strict event-source matching, registration
cleanup, one-way closure and the distinction between current state and history.
The pure policy and text-target suites passed, as did the six existing desktop
suites and retained implementation-switch/window suites. Stateful transport
regressions passed local approval, duplicate refusal, independent termination,
file quotas and malformed-frame handling. The strict native activation command
still exited unsuccessfully on the documented password-mode case.

Changed source/test modules linted without errors; the retained linter emits
style and unused-variable warnings. C warnings-as-errors and GCC static analysis
passed. The private fixture built and republished portable copied locks. This
review does not complete the project-wide security audit or authorize activation.

## State-transition extension, 2026-09-18

The new fixture reproduced a missing revocation before the fix: an owned GTK4
entry could become read-only, then editable again with the same path, PID and
focus, and the old binding accepted text. Current-state checks all succeeded.
The expanded PBLang policy now permanently closes that binding after the native
observer reports loss of editability. This is original policy code; the ABI
only translates public event names into bounded numeric tuples.

The fixture additionally restores sensitivity and verifies the current role,
focus, editability and sensitivity plus absence of read-only state before
attempting input. Same-object read-only restoration now refuses input without
changing either field. Sensitivity restoration is also refused, but it already
caused refusal in the baseline (for example via focus events); this does not
isolate proof of a newly subscribed sensitive event. Read-only/busy/stale and
visible-event branches have deterministic policy coverage, not native acceptance
for every toolkit/state combination. No event payload or field text is read by
the product observer.

The twelve subscription names are held in one array. Registration and event
classification derive their count from that array; deregistration tracks the
registered prefix. Existing 128-event storage, 8192-byte serialization and
128-dispatch limits remain. More event categories may cause earlier overflow;
this closes the binding and requires a new local selection, never silent loss.
The [AT-SPI state contract](https://gnome.pages.gitlab.gnome.org/at-spi2-core/libatspi/enum.StateType.html)
informs these categories. Unreported changes and the interval between checking
and writing remain outside the guarantee.

The strict native gate still fails **only the password-mode case** in this
fixture. The experimental backend remains disabled and excluded from the stable
installed package. This improvement does not activate selected-app control,
complete exact-target consent or claim an application sandbox.

### Current measurement

Compared against exact commit `fd95827a67687ca1d750b0346d93c0c72543e39e`, the same
fixture ran three warmups then seven alternating samples per version, each from
an empty field, using the same Unicode payload and exact output checks. The
baseline now copies its matching lifetime policy together with the native ABI;
otherwise a v1/v2 mismatch would invalidate comparison. Reproduce with the
existing command above, substituting that baseline commit.

| Measure | Before median / p95 | After median / p95 |
| --- | --- | --- |
| Wall time, ms | 165.616 / 166.991 | 166.687 / 169.586 |
| Client process CPU, ms | 152.274 / 153.642 | 152.318 / 155.208 |
| Client peak RSS, KiB | 31,968 / 32,116 | 32,140 / 32,264 |

Median wall time is about +0.6%, CPU approximately unchanged and client peak
RSS about +0.5%. No speedup or zero-overhead claim follows. The scope and p95
limitations of the preceding measurement still apply. Additional listener
registration has real cost; daemon-wide resources were not measured. The stable
installed desktop profile incurs none of this disabled candidate's added cost.
[Machine-readable observations](DESKTOP_STATE_TRANSITIONS_MEASUREMENTS.json)
record the source hashes, benchmark summary and native result. Individual raw
sample values were not emitted by this existing fixture.

### Validation and Astra self-review

Four focused capability-denied PBLang suites passed (lifetime policy, text
binding, implementation selection and retained window policy). Six existing
viewer/stream/context/identity/operator/bridge suites passed in the disposable
transport workspace. Real stateful process checks passed startup framing,
private fixture approval, duplicate refusal, independent Stop/cancellation,
disconnection, file quota enforcement and cleanup. The native GTK probe passed
exact Unicode input, nine post-binding refusal cases and persistent overflow;
the strict activation command correctly remained unsuccessful on password mode.

Five touched source/test files passed PBLang lint with retained conservative
style/unused-variable warnings. The C adapter built with warnings as errors and
GCC static analysis. Both native and transport copied workspaces built and
republished repository-relative locks. Review covered version mismatch refusal,
event classification/count consistency, prefix deregistration, callback ownership,
bounded serialization, one-way revocation and unchanged no-retry behavior.
This is scoped evidence; it does not close the final project-wide security review.

The installed 82-file desktop manifest was reverified unchanged and excludes
the experimental selected-field implementation. The 230 unrelated PB-MCP and
PBLang files still matched preservation hashes. No personal accessibility bus,
personal unlock code, actual desktop contents, EnterpriseOrg server or protected reference
tree was accessed. Actual model-issued PB-MCP actions remain unverified because
this conversation's tool inventory still contains none of those tools.
