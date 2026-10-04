# Retained browser sessions over MCP

The PBLang controller in `src/browser_session.sapp` can open a page, act on the
same page in later steps and close it. The browser profile exposes
`browser_session_open`, `browser_session_step`, `browser_session_close` and
`browser_session_view`,
alongside the existing fresh-page `browser_inspect_html` tool. One retained
session belongs to one MCP connection. Close it before a stateless inspection.

## Read-only view of a retained page

`browser_session_view` accepts exactly `session_id`, `revision` and optional
`screenshot` (boolean, default false). It observes the current connection-owned
page without click/text/key input, navigation, reload or a new target. For example:

```json
{"session_id":"<returned identifier>","revision":0,"screenshot":false}
```

A successful view returns the existing normalized accessibility tree, selected
metrics, session status and optional viewport PNG, plus `observation_only:true`,
`actions_dispatched:0`, `atomic_snapshot:false` and `application_settled:false`.
It advances the session revision **exactly once**; use the returned revision for
the next view or action. This revision serializes admitted operations, not DOM
changes. Autonomous JavaScript, timers and already admitted background network
work may continue, and AX/metrics/PNG are sequential observations rather than one
atomic snapshot. `readOnlyHint:true` describes absence of dispatched user input,
not an inactive page or a stateless operation. Do not automatically replay errors.

Both the PBLang controller and independent owner reject `actions` (even empty),
URL, JavaScript policy and unknown fields. A forged internal nonempty action plan
cannot match the independently reconstructed empty plan. Stale, foreign, closed
or expired sessions cannot be observed. Invalid arguments/stale revisions are
rejected before observation; observation or commit failure reaches the existing
cleanup path, and unconfirmed cleanup blocks subsequent admission.

A view inherits the original viewport, script policy, origin grants and cumulative
resource quotas. It refreshes idle activity but does not extend the five-minute
absolute lease. No new network origin, credential, personal browser profile or
arbitrary CDP method becomes available. The HTML profile has five tools; with the
existing explicit live-origin configuration it has seven. The six older tool
descriptors retain their previous contents. Only the new view has a read-only hint;
its open-world hint follows the existing live capability.

The existing response bounds still apply: at most 2,048 AX nodes, 4,096 name
characters per node, 131,072 aggregate name characters, depth 128 and a bounded
4 MiB transport frame. Viewport limits remain 32..1920 by 32..1080, with optional
PNG validation. Screenshot and accessibility names can contain visible sensitive
page text even though raw form-value fields and browser handles are omitted.

## Acting and closing

Open with the existing HTML/viewport/script arguments, then use the returned
`session_id` and `revision` in each step:

```json
{"session_id":"<returned identifier>","revision":0,"actions":[{"type":"click","x":30,"y":30}],"screenshot":true}
```

Use the newly returned revision for the next step. A failed operation may have
already affected the page; never automatically replay it. Close with
`{"session_id":"<returned identifier>"}`. No raw CDP command or caller URL is
accepted by the HTML opening tool. The separately granted URL opening tool is described below. All page content is untrusted data.

## Failure and recovery at the MCP boundary

A tool-level failure uses `result.isError:true`. A page that closes itself during
an action can instead lose its CDP target and produce the sanitized transport
error `-32603` (`Worker failed or response exceeded limits`). This message does
not distinguish target closure, worker failure and response-budget failure.
Neither response proves that no action ran; never replay the failed action list
automatically. Accessibility content or request arguments are not echoed in it.

The tested self-closing synthetic page causes the owner to dispose of its browser
scope and worker. Later view/close calls with the old ID are refused, and an
explicit new open obtains a fresh session. This is distinct from successful
explicit close: only confirmed close supports the existing idempotent response.
Cancellation likewise invalidates the old session and does not promise an
operation result for the cancelled request. Confirmed scope cleanup and new
session admission are tested separately; no response is treated as successful
page interaction merely because resources were released.

During a page command, an observed `Target.detachedFromTarget` event matching
both the owned session and target now fails immediately into that cleanup path,
without waiting for a command reply from the detached page. Unrelated events
do not trigger this condition. Explicit `Target.closeTarget` still requires its
successful reply; a detach event alone does not confirm successful close. This
correction is inside the existing `@python` OS/browser boundary and adds no
browser commands, grants, retries or changed deadlines.

The acceptance helper includes three repeated open/action/view/close cycles
(counter 0→4 with stale-click rejection), three page-self-close cycles and three
admitted-request cancellation cycles. Cancellation uses a busy acknowledgement
as its synchronization point, not a fixed sleep; it does not assert that the
handler had already started. All fixtures are caller-owned HTML without external
origins. The earlier in-handler cancellation test remains separate.
See `examples/browser_session_failure_recovery.sapp` for client handling notes.

The stdio owner admits a burst of 16 requests and refills 8 requests per second.
Requests with IDs, including `initialize` and `tools/list`, consume this budget;
notifications do not. A rejected request returns `-32000` / `Request rate exceeded`
before worker dispatch. It is distinct from the same code with `One request is
already running`, which is checked before the rate budget.

The repeated healthy lifecycle test uses a conservative client token budget with
those same limits, including initialization. It waits only for calculated missing
credit and does not credit time spent in transit or awaiting a reply. Its 39 tool
calls and assertions remain unchanged; the three lifecycle cases still total 64
tool calls. A separate bounded unpaced burst tests actual rate rejection, then
waits for documented refill and observes the existing page/revision. The denied
click must not change the counter and is never replayed. These checks validate
admission and recovery, not runtime performance; production rate limits and
request/reply deadlines are unchanged.

## Controller contract

`new(exchange, live = nil)` returns `open`, `open_url`, `step`, `close`, `active` and `abort`.
`open_url` is available only with the trusted live driver supplied by the granted worker.
The exchange callback is supplied by the trusted connection owner. It must not
come from tool arguments or untrusted page content.

- `open(args)` accepts the existing inspection arguments. An active page cannot
  be replaced implicitly. The owner supplies a fresh random 32-character
  lowercase hexadecimal session ID. The initial revision is zero.
- `step({session_id, revision, actions?, screenshot?})` validates the whole
  request before invoking the owner. It preserves the initial HTML, viewport
  and script policy. The revision advances before effects; an old revision
  cannot replay a click. It does not reload the page.
- `close({session_id})` closes the target and always requests independent owner
  cleanup, including after a failed CDP close. Repeated confirmed closure is
  idempotent. An old ID cannot close the current page.
- Failures after admission trigger cleanup. Failed admission triggers an
  independent abort because acquisition may have partially succeeded.
  If cleanup is unconfirmed, the controller refuses further admissions and
  requires a new connection. Dropping an in-memory reference is not reported
  as confirmed cleanup. Errors after an action acknowledge possible effects.

Internal `PB.session.open/open_url/resume/commit/close/end/abort` messages are consumed by
the connection owner in `transport/browser_guard.sapp`. They are not public MCP
methods. The owner independently checks original arguments, session identity,
revision, complete CDP plans and final response state. IDs come from the OS
cryptographic random generator. Another MCP connection cannot acquire them.

## OS boundary

`transport/browser_scope.sapp` remains a PBLang polyglot boundary. Its internal
`retain=True` option omits the final close from an inspection plan.
`begin_step()` admits another exact action/observation plan only after the
previous inspection finishes. It refuses changed HTML, dimensions, script
policy and foreign sessions. All action parameters are checked again.

Per-step sequence numbers restart, but CDP wire IDs increase across steps.
Responses to old commands cannot satisfy a later step. A new step gets the
normal 20-second request deadline, bounded by the session's absolute expiry.
Cumulative receive/event budgets are not reset. Default idle expiry is 30
seconds; the absolute session lifetime is 300 seconds, also enforced by the
browser scope. Successful steps refresh idle time only. Ping, malformed requests
and rejected actions do not extend it. These are isolated-tool budgets, not
general PBLang program limits.

A watcher closes the scope and worker on idle expiry, absolute expiry or worker
death, without waiting for another client request. Cancellation, disconnect and
guard death also terminate owned processes. A persistent launch thread keeps
the parent-death binding alive across requests: on Linux, that binding follows
the creating thread, not merely the process ID. Shutdown joins that thread.

Stateful screenshots reuse the same bounded worker so the page/controller
survive. The allocator may therefore retain memory while the session is idle.
The worker retires on idle expiry, disconnect, cancellation or failure; its
768 MiB virtual-address limit remains. Explicit page close releases Chromium
immediately; the worker may remain until idle expiry to support idempotent
close. Stateless screenshot calls still retire their worker before success.

## Verification, 2026-09-18

The maintained transport runner also executes the native PBLang controller
suite in a private directory with execution, FFI, networking, filesystem,
environment, graphics and other effects denied. Imports remain allowed.
Tests cover stale revisions, validation before effects, cleanup failures,
late commit failures, admission ambiguity and refusal of unsafe reconnection.

`tools/verify_browser_mcp.sapp` tests actual MCP open/step/close through the
production connection manager using only test-owned HTML. It verifies page
state `0 -> 1 -> 2`, rejects stale revisions, preserves the page across images,
rejects implicit replacement, isolates clients and checks maximum action plans.
It also exercises cancellation during an infinite event handler, idle and
absolute expiry, client EOF, guard SIGKILL and worker death. Observed browser
PIDs and cgroups must disappear. Shortened timer tests override constants only
inside the acceptance harness; callers cannot supply those overrides.

The code closure now contains 18 files and 33,580,134 bytes; the existing pinned
engine is reused. The transport/packaging runner passed 164 tests. Twenty-one real
browser cases passed against the final candidate, including retained full-HD
image acceptance. Four PBLang browser semantic suites also passed in a private
package with effects denied. Lint completed for ten changed source/test files
with analyzer/style warnings; Graphify refreshed its AST graph without semantic
PBLang coverage.

After two retained full-HD image steps, the worker had 13,168 KiB RSS in each
sample and stayed under its 768 MiB virtual-address ceiling. These are two
post-operation observations, not peak or total session RAM, percentiles or a
before/after efficiency claim. Holding a page keeps its browser and state alive
until explicit close or expiry. No CPU/GPU/NPU speedup or zero overhead is claimed.

The frozen candidate was installed locally with a private configuration backup
and external manifest pin. All other profile settings were preserved. The exact
configured command then completed discovery of all four tools, two steps on one
page and explicit close with clean exit. The current model tool inventory still
does not expose this server; a Codex reload may be needed before actual model
tool calls. Direct launcher acceptance is not substituted for that client check.

This is functional Linux evidence,
not a claim of speedup, zero overhead, universal compatibility or completion of
the overall PB-MCP project.

## Retained HTTPS pages

With explicit operator origin grants, the profile also exposes
`browser_session_open_url`. It accepts the same URL, viewport, JavaScript and
screenshot options as `browser_visit_url`. It returns a session identity and
revision; use the existing step and close tools afterwards. It shares the
one-session-per-connection rule with HTML sessions. Without grants the catalog
has five HTML tools including view. The granted catalog has seven tools.

`transport/browser_live_session.sapp` provides one persistent CDP reader per
live session. It handles background resource events even between MCP calls,
serializes commands, and keeps the resource child owner thread alive. Commands
have a bounded queue; cancellation and teardown bypass that queue. The guard
revokes the session on idle-reader failure, worker loss or expiry without
waiting for a new client request. A closed target with unread events waits for
owner teardown instead of spinning on its abandoned buffer.

Background requests and subsequent steps share the original exact HTTPS origin
policy and cumulative budgets: 64 resource events, 8 MiB body allowance plus
one overflow probe, bounded CDP events/bytes and the original 5-minute absolute
lifetime. They do not reset the 30-second client-idle timer. Each resource has
at most 15 seconds and each MCP operation at most 20 seconds. No personal
browser, cookies, POST, uploads or raw CDP authority is added.
Optional operator-only [bearer authentication](BROWSER_AUTHENTICATION.md) now
applies to the same mediated resource boundary and original session lifetime.
These are limits of this isolated MCP profile, not language/compiler limits.

The network summary is cumulative. `body_bytes` counts decoded successful
bodies and `transfer_bytes` counts their encoded body bytes; metadata and failed
transfers are excluded. The shared allowance charges the larger representation
for each resource. `load_observed` refers to the initial URL
load; a later click can navigate, and observations do not assert that its
resulting application has settled. Actions are not retried after uncertain
results. A graceful close may wait for an already active resource operation;
MCP cancellation or disconnect interrupts the resource owner immediately.

The persistent browser consumes resources between calls. This implementation
uses blocking I/O/wakeup pipes rather than polling the page continuously. No
CPU, RAM, executable-size or universal-platform improvement is claimed.

## Retained HTTPS delivery evidence, 2026-09-18

The final 24-file artifact is 33,626,096 bytes, 10,117 bytes larger than the
preceding HTTPS-visit artifact; the browser engine is unchanged. The operator
installation preserves all existing origin grants and other MCP profiles.
The prior release and a private configuration backup remain available locally.

- The final transport/packaging run passed all 198 declared tests. New checks
  cover persistent reader ownership, nonblocking step admission, deadlines,
  unexpected failures, cleanup, exact origin admission, idle failure revocation
  and blocking after target close with buffered events. Twelve touched sources
  passed lint with analyzer warnings.
- Thirty real Chromium cases passed on the candidate before the final
  closed-target idle-wait correction. All nine live cases then passed against
  the final artifact. They include real TLS background work with no MCP call,
  persistent clicks, stale revisions, close/repeated close, cancellation during
  an infinite event handler, EOF during a background fetch, and idle/absolute
  expiry. Test-owned browser cgroups and observed processes were checked empty.
- The exact installed Codex command discovered six tools, opened `example.org`
  with public DNS/system TLS, stepped the retained page, closed it, then opened
  and closed an HTML session. It exited cleanly on client EOF. No API key or
  public server was needed. Model-issued tool invocation remains unverified;
  the current model tool inventory did not expose PB-MCP.
- Fresh official Chrome-for-Testing Stable metadata matched the installed
  engine version 153.0.8010.52. This is a freshness observation, not a claim that
  no browser vulnerabilities exist.

Self-review checked connection ownership, exact grants, cumulative quotas,
command/revision ordering, background teardown and absence of automatic action
replay. No private desktop content or credential was used. All 18 unrelated
PB-MCP files and 212 unrelated PBLang files remained unchanged by content hash.
No EnterpriseOrg server or `sw` source was used. These tests do not establish
all-platform support or full PB-MCP readiness.

## Remaining scope

Authenticated browsing and broader HTTP/header/protocol compatibility remain
unfinished. Service accounts, real desktop operations from the Codex client,
other operating systems and the wider requested tool/product integration also
remain unfinished. Direct configured-launcher acceptance does not prove actual
model-issued tool discovery. No claim of complete security is made by bounded
acceptance cases. Engine freshness must still be checked before using untrusted
pages; see [BROWSER_PROFILE.md](BROWSER_PROFILE.md).
