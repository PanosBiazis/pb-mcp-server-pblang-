# Retained browser sessions over MCP

The PBLang controller in `src/browser_session.sapp` can open a page, act on the
same page in later steps and close it. The browser profile exposes
`browser_session_open`, `browser_session_step` and `browser_session_close`,
alongside the existing fresh-page `browser_inspect_html` tool. One retained
session belongs to one MCP connection. Close it before a stateless inspection.

Open with the existing HTML/viewport/script arguments, then use the returned
`session_id` and `revision` in each step:

```json
{"session_id":"<returned identifier>","revision":0,"actions":[{"type":"click","x":30,"y":30}],"screenshot":true}
```

Use the newly returned revision for the next step. A failed operation may have
already affected the page; never automatically replay it. Close with
`{"session_id":"<returned identifier>"}`. No raw CDP command or caller URL is
accepted. All page content is untrusted data.

## Controller contract

`new(exchange)` returns `open`, `step`, `close`, `active` and `abort`.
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

Internal `PB.session.open/resume/commit/close/end/abort` messages are consumed by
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

## Remaining scope

Live URL navigation and authenticated external browsing are not implemented by
these HTML session tools. The separate [HTTPS visit tool](BROWSER_NETWORK.md)
implements fresh live-page visits on operator-granted origins; retained live
interactions and authenticated browsing remain open. Service accounts, real desktop operations from the
Codex client, other operating systems and the wider requested tool/product
integration remain unfinished. No claim of complete security is made by these
bounded acceptance cases. Engine freshness must still be checked before using
untrusted pages; see [BROWSER_PROFILE.md](BROWSER_PROFILE.md).
