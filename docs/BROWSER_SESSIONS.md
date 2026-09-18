# Retained browser sessions: implementation and remaining integration

The PBLang controller in `src/browser_session.sapp` can open a page, act on the
same page in later steps and close it. A real isolated Chromium acceptance
fixture verifies this behavior. **These operations are internal APIs; the
installed MCP profile still exposes only `browser_inspect_html`.**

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

Internal `PB.session.open/resume/commit/close/end/abort` messages are a contract
for the future connection owner, not existing MCP methods. The owner must bind
them independently to the original request, session identity and revision.

## OS boundary

`transport/browser_scope.sapp` remains a PBLang polyglot boundary. Its internal
`retain=True` option omits the final close from an inspection plan.
`begin_step()` admits another exact action/observation plan only after the
previous inspection finishes. It refuses changed HTML, dimensions, script
policy and foreign sessions. All action parameters are checked again.

Per-step sequence numbers restart, but CDP wire IDs increase across steps.
Responses to old commands cannot satisfy a later step. Retention never extends
the supplied deadline or resets cumulative receive/event budgets. The existing
25-second contained-browser lifetime remains in effect. This is not yet a
long-running browser session policy and does not add general PBLang limits.

## Verification, 2026-09-18

The maintained transport runner also executes the native PBLang controller
suite in a private directory with execution, FFI, networking, filesystem,
environment, graphics and other effects denied. Imports remain allowed.
Tests cover stale revisions, validation before effects, cleanup failures,
late commit failures, admission ambiguity and refusal of unsafe reconnection.

`tools/verify_browser_mcp.sapp` adds one internal-controller acceptance case to
the existing real MCP tests. It uses only test-owned HTML, starts one isolated
browser, verifies button state `0 -> 1 -> 2`, rejects an old revision before
dispatch and confirms scope cleanup. The fixture uses the real PBLang
controller and independently checked `BrowserScope`; its small owner adapter
is test code, not the production connection manager.

The candidate browser package built with 17 files and 33,559,260 bytes. Fourteen
real-browser cases passed, including the retained-page fixture and the existing
MCP cancellation, disconnect, signal, screenshot and input cases. No browser
engine download was needed. The maintained transport/packaging runner passed
157 tests, including the native controller suite. Lint passed for seven touched
PBLang sources with analyzer/style warnings. Graphify refreshed its graph, but
does not supply semantic coverage for these PBLang modules.
This is functional Linux evidence, not a claim of
speedup, zero overhead, universal compatibility or overall completion.

## Still required before exposing session tools

Implement the production connection manager and MCP catalog/dispatch; issue
random IDs; bind owner handshakes to client requests; coordinate cancellation,
worker death, disconnect, idle/absolute expiry and cleanup races. Retaining
state across screenshots also needs an explicit worker-memory lifecycle.
Test these paths through actual MCP calls, then update the installed profile.
Live URL navigation, service accounts and other operating systems remain
separate unfinished requirements.
