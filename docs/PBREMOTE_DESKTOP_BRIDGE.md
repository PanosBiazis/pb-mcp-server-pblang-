# Local PBRemote desktop bridge

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

Current status: the contained Linux desktop profile is installed locally and its
catalog is discoverable by Codex. See the [service](DESKTOP_SERVICE.md),
[context indicator](DESKTOP_CONTEXT.md) and [pull streaming](DESKTOP_STREAMING.md)
for current functionality and acceptance limits. Personal-desktop model-issued
control and other operating systems remain unverified. The independent offline
profile requires no OpenAI API key; ChatGPT tunnel setup remains inactive by choice.

The following original bridge validation describes the earlier baseline.
The strict PBRemote API is committed as `515e5fb`; its portable stdlib lock matches
PBLang `0bd3767`. Tests also passed against clean tracked sibling sources with
only the bridge changes overlaid. Lint reported no errors; its existing parser
emitted some unused-variable warnings for variables actually used in expressions.
Graphify updated both repositories; its AST update does not provide semantic
coverage of `.sapp` modules.

## Composition and authority

`src/pbremote_desktop_bridge.sapp` accepts the trusted PBRemote desktop module and
constructs a private service. The embedding host retains `bridge.local` for visible
operator controls: share, approve, deny/revoke, status and Stop. Only `bridge.call`
and its fixed catalog belong to the MCP surface:

- `pbremote_desktop_status`
- `pbremote_desktop_capture`
- `pbremote_control_request`
- `pbremote_control_status`
- `pbremote_desktop_input`
- `pbremote_desktop_stop`
- `pbremote_desktop_context`
- `pbremote_stream_open`
- `pbremote_stream_next`
- `pbremote_stream_feedback`
- `pbremote_stream_close`

Requests never carry approval credentials. Input requires the bridge's exact
owner-bound PBRemote lease. Deny closes pending or active authority. Capture needs
foreground local consent independently of input approval. Stop latches admission
closed first, revokes capture and input, and suppresses results completed after
Stop. Restart requires a new bridge and new consent. Since PBRemote master-control
state is process-wide, this bridge belongs in its own dedicated process.

An input failure closes the bridge; it never automatically retries an uncertain
effect. Unexpected/malformed operation arguments also close it. Unknown tools and
requests made before consent fail without an effect. Local approval failure closes
any still-pending request before dropping its private identifier.

## MCP session

`src/desktop_protocol.sapp` creates a serialized session with `handle(message)` and
`disconnect()`. Initialization must finish before tools dispatch. A notification
cannot call a tool. Reused request IDs are rejected before dispatch; numeric and
string IDs are distinct. The default history capacity is 4,096 requests, configurable
by the trusted host from 4 to 65,536. At capacity the session closes instead of
forgetting IDs and permitting replay. This is a desktop-session bound, not a
PBLang compiler/project size limit.

Capture returns an MCP image without duplicating its data in text. Cancellation
of the active request and disconnection close authority and suppress late success.
The transport must bound incoming bytes **before JSON decoding**, deliver
cancellation independently of blocked workers, and call disconnect on EOF,
timeouts and protocol failures. There is deliberately no unbounded `serve()` entry.
The disposable offline-worker guard must not be reused unchanged for effectful
desktop sessions: killing and silently restarting a worker could repeat an effect.

## Validation

From this repository with sibling PBLang/PBRemote checkouts:

```sh
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --x11
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --benchmark-only
```

The Python file only supervises tests, process groups and temporary directories.
Product policy, lease orchestration and MCP dispatch are PBLang. The supervisor
copies sources into temporary projects, builds and publishes repository-relative
locks there, and preserves the original working trees. X11 needs the system Xvfb,
xauth, xev, xdotool, stdbuf, ImageMagick import and xwininfo programs. It allocates
a separate cookie-protected display with TCP disabled, clears the inherited desktop
environment, and focuses only its synthetic observer window. No personal desktop,
remote host or EnterpriseOrg server is used.

Nine suites passed: original/strict PBRemote leases, capture provider, pointer
stream, local consent, PNG stream contract, X11 backend, MCP session and bridge
integration. A separate real X11 run verified MCP image delivery, pointer position,
one click, the exact `pbmcptest` key press/release sequence, duplicate rejection,
and revocation on disconnect. It does not establish Windows/macOS/Android parity.

Resource comparison: 16,384 identical synthetic clicks per process, two warmups
per mode, seven alternating measured samples, same binary and libraries:

| Measurement | Existing lease API median / p95 | Strict API median / p95 |
| --- | --- | --- |
| Work loop (ms) | 485.39 / 890.09 | 577.94 / 607.32 |
| Process CPU (s) | 1.77 / 2.40 | 1.88 / 1.98 |
| Process elapsed (s) | 1.78 / 2.42 | 1.89 / 1.99 |
| Peak RSS (KiB) | 47,732 / 48,060 | 46,612 / 46,804 |

The stricter path cost about 19% more loop time and 6% more total CPU in these
medians. Timing varied substantially. The observed RSS difference is not evidence
of a general memory optimization. No zero-overhead, storage-saving, GPU or NPU
claim is made. These are Linux retained-runtime measurements, not self-hosted or
cross-platform performance results.

## Remaining installation gates and limitations

- A visible local operator window, foreground lifecycle and a Stop control that
  stays responsive while an OS driver blocks now pass isolated Linux tests;
  see [operator evidence](DESKTOP_OPERATOR.md). The [verified launcher](DESKTOP_LAUNCHER.md)
  also passes whole-process tests; see the current local installation evidence above.
- A dedicated bounded transport/supervisor for stateful effects, with independently
  delivered cancellation, deadlines, process-group cleanup and no automatic replay,
  is implemented, tested and installed locally on Linux; personal-desktop
  model-issued acceptance remains open. See [stateful transport](STATEFUL_DESKTOP_TRANSPORT.md).
- PNG validation, metadata removal, bounded native file reads and consent-bound
  last-frame reuse are implemented; see [capture evidence](DESKTOP_CAPTURE_VALIDATION.md).
  Large new images still have significant validation CPU/RAM cost. The stateful
  supervisor adds operation deadlines and inherited per-file limits; the contained service adds aggregate temporary-filesystem quotas. Bounds for
  other direct callers remain open.
- Exact lease checks do not make every permitted GUI action safe. The local
  operator must see what is being approved; pattern filtering is not a sandbox.
- A Stop cannot undo an event already delivered. Direct in-process cancellation
  relies on serialized/reentrant delivery. The separately tested Linux supervisor
  terminates blocked workers through its independent channel; this does not prove
  the safety of arbitrary direct or cross-thread callers.
- Actual model-issued Codex desktop operation, additional operating
  systems, browser/docs/service adapters, further AI/Graphify integration and the
  rest of the original PB-MCP scope remain open.

No claim of complete implementation or production readiness is made.
