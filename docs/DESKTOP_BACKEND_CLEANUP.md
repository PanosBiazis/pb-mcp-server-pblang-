# Desktop backend ownership and shutdown

`Bridge.new(desktop, options)` now accepts an optional trusted-local
`input_cleanup` function. Existing constructors without it retain their public
tool catalog and argument schemas. This function is not an MCP argument and
cannot be selected, replaced or called directly by the remote client.

```pblang
let bridge = Bridge.new(Desktop, map{
    input_executor: target.execute,
    input_cleanup: fn() { return target.close().ok; }
});
```

This example is local composition, not authorization to activate the disabled
selected-field backend. The embedding owner must release a pre-created target
if bridge construction fails. A successfully constructed bridge owns its final
cleanup; ordinary lease expiry/denial does not by itself destroy the bridge.

## Stop ordering and failures

Stop first latches the closed state, refuses new admission, clears frame/context
state and revokes PBRemote capture/input authority. Only then can cleanup run.
If Stop occurs reentrantly while an operation is still executing, cleanup waits
until that synchronous operation returns. Freeing an executor's native resources
while its call is still on the stack would introduce a different lifetime bug.
The operation's result is discarded after Stop.

Cleanup is attempted once. Only exact boolean `true` confirms success. Exceptions,
`false`, numbers, strings, maps or missing results leave cleanup unconfirmed;
details of the callback error are not published. Repeated or reentrant Stop
cannot run cleanup again or convert a failure into success. During a pending
cleanup, `stopped` is true and `cleanup_confirmed` is false. The constructor
retains the selected function, so later changes to the options map cannot
replace it. The callback is trusted local code: its success declaration is not
independent proof that every external resource was released.

Normal protocol disconnect, public Stop and an input failure all reach the same
closure. Missing UI, request timeout, cancellation and independent operator Stop
are still enforced by the supervising process. A stuck executor or cleanup
function cannot delay that supervisor. Forced termination does not run PBLang
finally/cleanup code; the OS reclaims worker-local resources. It cannot undo an
effect already delivered to another application. No operation is replayed.

## Native AT-SPI library lifetime

A new native cleanup test exposed a separate defect: closing and reloading the
AT-SPI shared library in the same worker triggered duplicate GObject type
registration errors. Native type registration is not undone by ordinary library
unloading. The selected-text constructor now permits only one native open
attempt per module/worker lifetime and retains its ABI handle until worker exit.
Even an unsuccessful native open attempt cannot be silently retried.

Logical close still releases held objects, deregisters listeners and checks
`atspi_exit` for reported reference leaks. It does **not** unload the library's
code mapping. A new native session requires a fresh worker. This deliberately
retains one mapping for the remaining worker lifetime, rather than claiming
zero retained RAM. Normal worker exit or independent termination reclaims it.
The direct native ABI is a trusted boundary, not a separate authorization API.

The real fixture verifies that protocol disconnect closes a bound target,
repeated disconnect is harmless, a subsequent constructor is refused, and the
ABI mapping remains present until worker exit. It runs with core dumps disabled
on an owned authenticated Xvfb display and private D-Bus session. No personal
screen, accessibility bus, account code or external service is used.

## Verification boundaries

The PBLang cleanup suite covers exact results, exception privacy, constructor
validation, immutable callback selection, failed input, disconnect, public Stop,
reentrant admission refusal, deferred cleanup and persistent failure results.
The existing desktop transport fixture additionally blocks inside libc `pause`
from both an input executor and a cleanup callback. It checks the owned worker's
native thread wait state, existing memory/file/core limits, independent Stop,
cancellation and deadline handling, worker reaping and absence of late replies.
These are actual native calls, not interpreter sleeps or mocked timeouts.

The current GTK test still fails password-mode classification. Neither library
pinning nor worker termination fixes that gap, authenticates application behavior
or supplies the missing exact-target consent UI. The experimental selected-field
backend remains excluded from the installed desktop package. Its independent
production IPC containment and live model-issued acceptance remain unfinished.

References inspected as contracts include GTK's
[AT-SPI context implementation](https://github.com/GNOME/gtk/blob/main/gtk/a11y/gtkatspicontext.c)
and [editable-text implementation](https://github.com/GNOME/gtk/blob/main/gtk/a11y/gtkatspieditabletext.c).
No external source was copied. The insertion API's acceptance is not treated as
proof that a field is non-secret.

## Delivery and resource observations, 2026-09-18

The stable package was updated locally with manifest pin
`2c90ea8af7bfe77264bd54b963b807cdf9328948e5d85331fa68eeaa34d4b7c6`.
Of its 82 members, only `pb-mcp-server/src/pbremote_desktop_bridge.sapp` changed.
Payload size is 34,656,068 bytes, an increase of 1,241 bytes. Portable locks were
rebuilt/published and remained identical. The previous installed release and a
private installation backup remain available. Codex's desktop profile and the
viewer launcher point to the new pin; other profile settings are unchanged.
The personal enrollment file was neither read nor modified.

All 238 declared transport/packaging tests passed. Seven desktop integration
suites passed, including the new cleanup suite, followed by real stateful failure
checks. Four native-blocking Stop/cancel cases terminated and reaped the worker
in approximately 3.5–3.7 ms in this run; both native-blocking deadline cases also
passed. These timings are individual observations, not latency guarantees.

Exact frozen-package acceptance passed real synthetic X11 input/capture, local
fixture consent/enrollment, event quotas, GTK viewer operation, independent
termination and existing service restrictions. It verified denied IP sockets,
hidden user bus, read-only root/cgroups and bounded temporary mounts. The
installed byte inventory was rechecked. This does not prove a model issued a
PB-MCP call or that selected-field AT-SPI is contained by that production profile.

A separate native comparison used exact baseline commit
`db926b27e82220d05253abb5605cea0ca7cbfe53`, three warmups and seven alternating
samples per version. Both versions use the **same current bridge** and the new
shared `desktop_text_roundtrip_benchmark.sapp` workload. The comparison changes
only the target implementation, its matching event policy and ABI. Both insert
exactly the same Unicode text into an initially empty field and leave the other
field untouched. Reopen-refusal acceptance is kept outside this workload so a
legacy target is not required to implement the new lifecycle contract.

| Native target roundtrip | Before median / p95 | After median / p95 |
| --- | --- | --- |
| Wall time, ms | 160.775 / 162.860 | 160.329 / 162.181 |
| Client CPU, ms | 150.902 / 153.788 | 151.429 / 152.367 |
| Client peak RSS, KiB | 31,988 / 32,184 | 31,984 / 32,192 |

CPU differs by about +0.35%, wall time by about −0.28%, and peak RSS is effectively
unchanged in this short-lived workload. These differences do not establish a
speedup or zero overhead. The retained mapping's post-close residence in a
long-lived worker is **not** measured by peak RSS here. CPU covers the client
and timing wrapper, not the accessibility daemon/GTK app. With seven samples,
nearest-rank p95 is the maximum. The new cleanup callback's general overhead,
GPU/NPU and total-system resources are not measured by this comparison.
[Evidence and individual samples](DESKTOP_BACKEND_CLEANUP_EVIDENCE.json) include
source hashes. Reproduce using the native probe command with `--diagnostic
--baseline-ref db926b27e82220d05253abb5605cea0ca7cbfe53`. Historical measurements
using the previous combined acceptance workload are not directly comparable.

The strict selected-field activation gate still fails on password mode. Astra
self-review covered callback authority and lifetime, reentrancy, error privacy,
no replay/retry, native library residency, actual thread termination and package
scope. This is scoped review, not completion of the final security audit. Exact
target consent, reliable sensitive-field handling, live model tools, remaining
service/library migration and cross-platform acceptance remain incomplete.
