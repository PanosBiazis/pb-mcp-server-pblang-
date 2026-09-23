# Desktop stream cleanup after backend failure

`src/desktop_stream.sapp` now drops the local full-frame string and digest
before asking PBRemote to close a stream. A thrown backend error no longer
keeps those image references cached. The private stream identifier remains
available for an explicit retry if the call throws. The existing best-effort
handling of returned responses is retained: PBRemote may have pruned an
exhausted stream before resolving the close request. A normally returning call
clears the local identifier; it does not independently prove backend cleanup.

The backend exception itself is not caught or replaced by `close`. The MCP
bridge's existing operation-failure path still stops the bridge, and successful
close remains idempotent. No automatic retry, grant, reconnection, screenshot,
input action or change to saved approvals is added.

## Example

Run `examples/desktop_stream_cleanup.sapp` with PBLang in a desktop-source
package that declares the PBRemote and stdlib dependencies. The example uses
synthetic callbacks only. Its first close fails visibly, an explicit second
close succeeds, and a third close does not invoke the backend again. It does
not connect to a real desktop or change sharing settings.

For real clients, local cache cleanup is not evidence that a remote stream
stopped. Treat cleanup errors as failures and use the enclosing bridge's Stop
and service lifecycle. The retained identifier is a retry handle, not an image
or a new permission.

## Verification, 2026-09-23

The new regression fails on baseline `93067e5` because the old cached frame
remains usable after a throwing close. The candidate passes synthetic tests
for a throwing backend, a false response and a malformed response, including
explicit retry, idempotence and rejection of unchanged-frame reuse after
throwing cleanup. Returned responses retain the prior local-close behavior.
The largest permitted cached-frame string is exercised.

Eight integration suites passed: stream cleanup, streaming, bridge cleanup,
desktop bridge, context, identity, snapshot and memory. The example, three
touched-file lint checks and the isolated desktop test-package build passed.
The test package explicitly declares stdlib and PBRemote; nested dependency
locks were refreshed and made portable before the affected integration suites
were rerun. This is desktop dependency-closure validation, not a full build of
every PB-MCP tool. Exact results are in the
[evidence record](evidence/desktop-stream-cleanup-2026-09-23.json).

All screen/input providers used synthetic fixtures, and test consent files
were confined to an owned temporary home. No live display was captured and
no keyboard/mouse event was sent. The installed desktop package was not
replaced or restarted. No live-view speedup or physical RAM reduction was
measured: dropping these references does not guarantee immediate host memory
return. General runtime cycles, FFI cleanup, platform coverage, shared desktop
broker and remaining Rust/polyglot migration work are still outstanding.

## Subsequent installation

The cleanup fix is now included in the locally selected desktop package; see
the [desktop update and activation instructions](DESKTOP_FRAME_DELTA_UPDATE.md).
The pre-existing personal session remains on its already running version until
it is stopped and reconnected locally.
