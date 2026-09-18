# Stateful desktop transport and local approval boundary

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

Status: implemented and tested with the real PBLang worker in a disposable Linux
workspace. This is an embedding component, **not an installed desktop plugin**.
The visible operator window now passes isolated end-to-end tests; see
[operator evidence](DESKTOP_OPERATOR.md). The [verified launcher](DESKTOP_LAUNCHER.md)
also passes whole-process tests; local enrollment and installation remain required. The existing
seven offline Codex tools are unchanged; no OpenAI API key or tunnel is needed.

## Components

- `src/desktop_worker.sapp` owns the serialized PBLang MCP/bridge session. Only
  the trusted host supplies private channel envelopes. `tools/desktop_worker.sapp`
  is its private process entry and requires a bundle declaring the PBRemote and
  stdlib dependencies, as assembled by the integration supervisor. It is not a
  public, independently safe stdin server.
- `transport/desktop_guard.sapp` temporarily supplies Linux pipes, process lifetime,
  resource limits and independent cancellation. It has no network listener or
  arbitrary-command MCP tool. The embedding host supplies a fixed, verified worker
  command, environment and a distinct inherited Unix operator socket. Product
  tool policy, approvals and response construction remain PBLang.
- `bridge.local.review()` returns a detached display snapshot, including scopes,
  requested duration, remaining events and a private review token.
  `approve_review(token, nonce)` consumes only the exact pending request shown in
  that snapshot. An old/replayed token cannot approve a replacement request or
  mutate its authority. The synchronous local `approve(nonce)` API remains for
  existing trusted callers; asynchronous/operator integrations must use review
  binding. Neither token nor approval nonce belongs on MCP.

## Channel and lifetime contract

MCP inputs are always wrapped as MCP by the supervisor. A remote `channel:local`
envelope is rejected. Only the inherited operator socket can deliver review,
foreground sharing consent and exact-request approval. The socket is separate
from both MCP pipes; descriptor aliases and network sockets are rejected.
Unknown JSON properties at the MCP envelope boundary, duplicate properties,
invalid UTF-8, nonfinite numbers and malformed identifiers fail closed.

The operator sends `{"action":"heartbeat"}` at intervals shorter than five
seconds. Heartbeats are processed while the worker is blocked. Missing heartbeat,
operator close, MCP EOF, a malformed frame, output backpressure or an operation
deadline destroys the session. The UI must send Stop on close/visibility loss;
a heartbeat alone does not prove that a human or a visible window is present.

Only one worker operation runs at a time. Approvals are never queued behind an
effect. A busy UI must acquire a fresh review before retrying. One MCP request can
wait behind worker startup, a local review or a notification acknowledgment to
support normal initialization and periodic UI refresh. Other busy requests return an explicit non-execution error;
their IDs remain consumed. Duplicate IDs cannot replay an effect.

Local Stop and valid MCP `pbremote_desktop_stop` calls terminate the worker group
immediately, including when a native call blocks. Cancellation of the active MCP
request has the same terminal behavior. Revocation during a blocked operation
also terminates; idle revocation goes through the ordinary bridge API. The guard
never restarts or retries. On return the embedding host must close its MCP pipes
and operator socket; the guard borrows those descriptors and never closes the
caller's unrelated descriptors. Stop ends the session instead of inventing a
successful tool response. It cannot undo an event already delivered.

The worker leader is kept unreaped until its process group is killed, avoiding
identifier reuse before cleanup. Queued successful results/images are discarded
on termination. Stderr is not forwarded. Partial capture files under the private
session temporary directory are removed after termination. The final best-effort
operator event explicitly says an effect may already have occurred.

## Resource profile

| Boundary | Default |
| --- | --- |
| MCP / operator input frame | 32 KiB / 4 KiB, before decoding |
| Worker output frame / queued MCP output | 256 KiB / 256 KiB |
| Private outbound queues | 64 KiB each |
| Partial frame / output stall deadline | 5 s / 2 s |
| Worker operation / missing operator heartbeat | 30 s / 5 s |
| Worker address space / open descriptors | 768 MiB / 64 |
| Worker and inherited child regular-file size | 8 MiB per file |
| Core dumps / automatic restarts | disabled / none |
| Remembered MCP request identifiers | 4,096, then session closes |

These bounds describe this desktop session, not general PBLang program or compiler
limits. Address-space reservation is not physical RAM consumption. The regular-file
limit is not an aggregate filesystem quota or a sandbox: trusted drivers can still
access files/devices their OS account permits, and deliberately escaping the process
group is not contained. A stronger OS isolation profile and aggregate temporary-disk
quota remain open. This supervisor does not retrofit bounds onto other direct users
of PBRemote APIs. Unsupported operating systems are not silently enabled.

## Evidence and reproducibility

```sh
python3 -B -m unittest discover -s "$PB_MCP_MAINTENANCE_DIR/tests" -p 'test_desktop_guard.py'
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_transport.py"
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_transport.py" --idle-measurements
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --x11
```

The real-worker test uses only synthetic providers. It covers initialization
pipelining, private approval, stale review rejection, one real provider invocation,
duplicate-ID rejection and valid image output. Seven termination cases exercise
blocked input, a blocked child process, partial-file cleanup, active cancellation,
MCP Stop, local input revocation and capture-consent withdrawal. Additional cases
cover a 9 MiB producer stopped at exactly 8 MiB, request deadline, lost heartbeat,
EOF, private-channel spoofing, oversized input and duplicate JSON keys. Stop cases
check no replay and no late successful output. The bridge suite separately checks
detached review snapshots and stale/replayed approvals.

In the final clean-checkout run, those seven termination cases completed in
approximately 3.7–7.9 ms. These are individual observed test times, not a latency guarantee.
With a synthetic UI heartbeat every 200 ms, two one-second warmups and five
one-second samples measured supervisor-thread idle CPU at median 0.947 ms and
p95 0.968 ms per sample. Kernel scheduler accounting excludes the UI heartbeat
thread, PBLang worker, startup and active image validation. No before/after speedup,
whole-application CPU saving or RAM saving is established.

## Remaining activation gates

The local window must display scopes/duration/quota, clear the nonce immediately
after use, disable grant controls while agent input is active, and keep Stop
responsive. Otherwise synthetic agent input could interact with the approval UI.
Renewal must require a new, visible pending review after previous input authority
has ended. Window close/visibility loss must revoke authority independently of the
worker, and the launcher must verify its fixed release before granting capabilities.

The Linux GUI-to-supervisor end-to-end test now passes on a disposable display.
Actual Codex desktop installation, local enrollment and real
Windows/macOS/Android equivalents remain incomplete. Browser/documentation/service
adapters, additional AI/Graphify integration and other original PB-MCP requirements
are separate unfinished work. No complete-implementation or absolute-safety claim
is made.
