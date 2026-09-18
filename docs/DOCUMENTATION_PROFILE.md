# Local documentation MCP profile

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

`pb-mcp-documentation` is a separate opt-in Codex stdio connection with two
PBLang tools: `documentation_sources` and `documentation_fetch`. Its fixed
public source catalog and text/pagination contract are documented in
[DOCUMENTATION_RETRIEVAL.md](DOCUMENTATION_RETRIEVAL.md). No OpenAI API key,
provider account, public listener or remote deployment is needed. The existing
eight-tool offline profile keeps its own release and permissions.

## Authority and process ownership

The local owner grants this specific capability by configuring the launcher
with `--enable-fixed-documentation` and the expected SHA-256 manifest digest.
An absent grant or mismatching pin fails before the worker starts. This profile
is a single-owner local client boundary, not a replacement for the authenticated
principal/organization checks in the general PB-MCP router.

The deployed PBLang closure contains the pure documentation core, fixed MCP
protocol, stdio entry point and SHA-256 library. It does not import the general
router, security/environment module, account providers or process executor.
The retained runtime denies filesystem, network, HTTP, process execution,
FFI, child spawning, environment, SQLite and graphics capabilities. Imports
remain enabled to load the frozen closure. These runtime checks are not a claim
that Python or the retained runtime is protected by a full OS sandbox.

After PBLang has validated a fetch request, it emits an internal request frame.
The guard checks its exact shape, request ID, tool name and fixed source ID
against the original request. Only then does it start the fixed HTTPS helper.
The internal frame is never sent to Codex; exactly one retrieval phase is
allowed before the final response. Tool arguments cannot supply a command,
URL, path, credential or helper result. External document text is data, never
a transport instruction or an executable script.

The guard directly owns the PBLang worker and HTTPS helper. Cancellation and
request expiry kill and wait for both; the cancelled call is never replayed.
A successful worker can serve the next request. Closing client stdin cancels
active work and discards any incomplete final frame. SIGINT/SIGTERM trigger
cleanup. Each child also binds Linux parent-death SIGKILL to the expected guard
PID, checking parent identity both before and after binding. This covers abrupt
guard death without trusting a newly adopted parent. The worker launcher uses
`exec`, so it does not create an untracked wrapper process.

The existing offline `serve()` defaults retain their EOF behavior. Job injection,
EOF cancellation and graceful signal handling are explicit profile options.
The general capability-gated documentation adapter retains its external timeout.

## Budgets and limits

The guard admits one request at a time, bounds incoming frames to 2 MiB before
JSON allocation, rejects duplicate JSON keys/nonfinite values, and applies the
existing 15-second partial-frame and 30-second request deadlines. It uses a
16-request burst budget with eight replenishments per second. The response pipe
has a 16 MiB guard limit and a five-second write deadline. The documentation
contract further restricts returned text to 16,384 characters per page and a
131,072-byte complete UTF-8 source. These are MCP operation budgets, not language
or project-size limits.

The HTTPS helper response pipe is bounded to 800,000 bytes before decoding,
including JSON escaping. The helper has a 128 MiB address-space limit, 15-second
CPU limit, 32-descriptor limit and disabled core dumps. The parent request
deadline also contains a stalled DNS lookup. The PBLang worker and installed
guard each have 512 MiB address-space limits and 64 descriptors. Address-space
limits are not reserved RAM, and these are separate process budgets, not an
aggregate memory cap. No retries, cache files, downloaded content files or core
files are created by this profile.

Linux is the only verified containment platform. Windows/macOS need their own
verified child-lifetime and process-limit implementations before this launcher
can be enabled there. This release does not complete desktop enrollment, live
browser control, provider account adapters, ChatGPT integration or native FFI.

## Build and verification

Build a new owner-only destination from the PB-MCP/PBLang sibling repositories:

```sh
python3 -I -B "$PB_MCP_MAINTENANCE_DIR/build_documentation_release.py" RELEASE
python3 -I -B "$PB_MCP_MAINTENANCE_DIR/verify_documentation_profile.py" RELEASE MANIFEST_SHA256
```

The second command is offline by default. Add `--live` to explicitly perform
five fixed public source GETs and one digest-bound continuation. It reports only
source IDs, hashes, sizes and timings, not the retrieved document text.

The builder packages 11 fixed members plus `SHA256.json`, including the retained
binary. It publishes the dependency lock with the PBLang-native portable lock
publisher in a separate build-only closure. Runtime paths in package metadata
remain relative. It refuses replacement destinations and symlinks, checks every
member's digest/permissions and freezes owner-only files/directories. Two builds
must produce the same manifest. The pin detects differences from the locally
selected artifact; it is not an upstream publisher signature or protection
against an attacker already controlling the user's account/configuration.

Local configuration uses an empty environment, fixed system Python in isolated
mode, core dumps disabled, the frozen release path and its manifest pin. Keep
configuration backups and installation receipts outside the source repository.
A running Codex task may need a client reload before discovering the new tools.
Launching the exact configured command verifies the connection transport, not
that an already-running task has refreshed its tool catalog.

## Validation of this slice

- 11 PBLang suites passed, including pure-core regression, the new fixed
  protocol, general registry/default-deny, catalog, integration, security profile,
  protocol, network contract, interop and knowledge registry checks. The new
  protocol suite also passed with all runtime effects denied.
- 86 Python transport/build tests passed. New real-process fixtures cover
  cancellation, deadlines, EOF, SIGTERM, SIGKILL, worker reuse, wrong/extra
  private-frame fields, repeated retrieval attempts, denied tools, missing
  grants, parent mismatch, reproducible packages and changed artifact/pin refusal.
- Actual frozen-profile MCP calls passed initialize/list/sources, invalid input,
  denied unrelated tools, all five HTTPS sources, digest-bound continuation,
  ping and clean shutdown. TLS/DNS tests retain positive and negative controls.
- Five touched PBLang files passed lint with existing analyzer warnings. Builds
  initially report absent/stale dependency metadata while generating new locks;
  the published locks and subsequent runtime tests passed.

Resource measurements and remaining work are recorded in the current delivery
report. These checks establish bounded evidence, not universal security or
platform readiness.
