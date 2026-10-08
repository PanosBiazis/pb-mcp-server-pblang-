# Guarded local MCP transport

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

The Linux guarded offline profile exposes the versioned PBLang tool catalog
(see [OFFLINE_MCP.md](OFFLINE_MCP.md)) through the `@python` boundary in `transport/stdio_guard.sapp`. The Python standard-library adapter
is a temporary OS boundary: the retained PBLang `read_line()` currently takes
no arguments and allocates a complete line before returning it. No Rust was
added. PBLang owns the tool catalog, argument contracts, dispatch and results.

The adapter reads at most 64 KiB at once and never extends a pending frame
beyond 2 MiB **of bytes**, before UTF-8 decoding or JSON parsing. This replaces
the direct entrypoint's post-allocation character check in the installed path.
The direct `tools/offline_stdio.sapp` entrypoint still has its old limitation
when invoked without the guard. These are deployment admission rules, not
compiler/language limits or restrictions on ordinary PBLang programs.

| Boundary | Behavior |
| --- | --- |
| Incomplete input frame | Absolute 15-second deadline from its first byte; oversized or expired input closes the connection |
| Accepted request | One active request; concurrent distinct IDs receive a busy error; duplicate active IDs close the connection |
| Request deadline | 30 seconds elapsed; terminate the worker and return a fixed error |
| Cancellation | Matching `notifications/cancelled` stops the active non-initialize request and frees its process; no response/replay for a cancelled request |
| Worker output | Read one line with a 16 MiB allocation bound; validate JSON and matching request ID, and encode envelope IDs/error codes as integers before forwarding |
| Slow output consumer | Five-second write deadline, then disconnect; a partially transmitted frame cannot be recovered |
| Worker lifetime | Reuse after success; destroy on cancellation, deadline, malformed output or worker failure; a later distinct request can start a fresh worker |
| Process admission | Token bucket: initial burst 16, refill 8 accepted requests/second |
| Environment | Worker receives an empty environment and fixed argv/cwd; no shell |
| Linux containment | 512 MiB address-space ceiling per guard/worker, 64 descriptors, core dumps disabled |

The cancellation behavior follows the [MCP cancellation specification](https://modelcontextprotocol.io/specification/2025-06-18/basic/utilities/cancellation).
Already-completed and unknown requests are ignored; cancellation cannot undo a
completed result. No automatic retry is performed. Pure computation routes coexist
with explicit process-local session-memory routes. Cancellation or worker failure
discards that session state; it is not durable storage or automatic replay.
Additional effectful routes require their own review and capability admission.

There is no cumulative CPU-lifetime limit in this guarded profile; the parent
enforces the per-request elapsed deadline, including worker pipe reads/writes.
An idle guard blocks waiting for input/completion, without periodic polling.
The worker retains the existing denied fs/net/http/sqlite/exec/ffi/spawn/gfx/env
capabilities and permits imports only for its fixed package. The Python guard
itself can access OS pipes/processes and the installed release; this is not a
claim that its interpreter has an OS-enforced filesystem sandbox.

Deployment uses an owner-only frozen release, exact relative SHA-256 inventory,
no symlinks and one fixed compiler dependency in its minimal manifest. Each
startup verifies the release-specific file inventory (including runtime, guard,
portable lock and self-hosted compiler modules); counts change between releases. `tools/build_offline_release.sapp` constructs
this closure; build-only lock-publisher modules are not deployed. The source
graph parser and explicit training module load lazily. See [SOURCE_GRAPH.md](SOURCE_GRAPH.md). This
detects changes relative to that local manifest; it is not a publisher signature
or protection from a compromised owning user/kernel. Python and `prlimit` are
trusted system dependencies, not bundled or covered by that release manifest.

The launcher shape is one argv command:

```text
/usr/bin/env -i --chdir=<release-root>
  /usr/bin/prlimit --as=536870912 --nofile=64 --core=0 --
  /usr/bin/python3 -I -B <release-root>/transport/stdio_guard.py
```

The guard then launches the fixed retained PBLang runtime with denied effects.
The installed Codex entry changed only its PB-MCP table, with a private local
backup; other configured tools/settings were preserved. Existing conversations
may still require a client reload to refresh discovery.

The retained runtime emits integral values as JSON doubles, including request
IDs such as `0.0`. The guard now emits integer ID/error-code tokens accepted by
strict MCP clients, while preserving numeric types inside tool results. Normal
sorted success envelopes use a scalar splice instead of re-encoding payloads.
Other envelope layouts use the general serializer and remain bounded.
See [actual Codex client acceptance and measurements](CODEX_MCP_INTEROPERABILITY.md).

## Historical seven-tool validation and measurements

Seven selected PBLang suites passed in an isolated dependency snapshot: neural
preprocessing, knowledge computation, normal registry integration, interop,
computer-use contracts, security profile and protocol. Package build/portable
lock publication passed. The public catalog and private offline path both
accept the three new neural tools and reject invalid schemas/shapes.

The guard tests cover byte boundaries, fragmented UTF-8, duplicate/nonfinite
JSON, incomplete-frame expiry, request deadline, output limit/backpressure,
cancellation, ignored initialize cancellation, wrong response IDs, active ID
collisions, release tampering, clean EOF and worker reuse/replacement. Tests
use only test-owned subprocess programs. Real PBLang calls verified discovery
and all seven tools, including 65,536 softmax inputs. Twenty sequential ping
calls reused the same worker with seven stable guard descriptors.

Benchmark: eight sequential 256x256 sigmoid requests per process, identical
input/results, two warmups and five samples. Includes process startup, release
hash verification and test-driver overhead. Times in seconds; RSS in KiB:

| Profile | Elapsed median / p95 | User CPU median / p95 | Largest process peak RSS median / p95 |
| --- | --- | --- | --- |
| Previous direct stdio | 0.39 / 0.52 | 0.38 / 0.51 | 16244 / 16452 |
| Guard with worker reuse | 0.52 / 0.52 | 0.49 / 0.50 | 22100 / 22160 |

Elapsed samples were 0.39, 0.52, 0.37, 0.39, 0.37 before and
0.52, 0.52, 0.51, 0.52, 0.51 after. RSS is the largest individual process's
high-water measurement, **not combined guard+worker memory**. Five samples are
not a reliable tail-latency characterization. The guard adds about 33% median
elapsed time and 29% user CPU on this workload; no speedup or RAM saving is
claimed. Worker reuse improved on the initial disposable-per-request design
(0.59-second median), while preserving cancellation by termination.

## Remaining work

This is a tested local Linux transport, not Windows/macOS/Android containment
or a completed ChatGPT connection. No network listener or tunnel was opened.
The [OpenAI tunnel setup](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels)
is separate from local Codex stdio. The user deferred ChatGPT integration in
favor of local Codex without an OpenAI API key. Browser sign-in does not connect
this server. Credentials must not be sent in chat or committed.

Desktop/master control has a separate contained local implementation and enabled
installation with personal enrollment present. Catalog discovery does not grant
capture/input permission; the local approval and Stop controls still apply.
Browser/service adapters, broader idea migration, automatic project indexing,
resolved call graphs and actual multi-platform verification remain separate
work. Supplied PBLang source now has an AST structure graph tool; its current
validation and measurements are in [SOURCE_GRAPH.md](SOURCE_GRAPH.md). No EnterpriseOrg server or read-only source tree was used
for execution or modified. The primary agent performed the scoped review under
the user's instruction to proceed; Daybreak was not called again. Neither
these tests nor that review establish general production readiness.
