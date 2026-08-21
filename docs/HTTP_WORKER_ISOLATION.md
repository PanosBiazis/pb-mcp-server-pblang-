# Frozen HTTP Worker Isolation

## Current scope

PB-MCP can opt into one PBLang-native, frozen, process-isolated worker shard on
Linux x86-64. The shard owns 13 read-only core tools. Every other tool remains
on the explicit parent fallback path, so this is **partial isolation**, not a
claim that the whole server is process-isolated or production-ready.

The parent performs transport authentication, request admission, exact tool
identity parsing, schema validation, permission classification, and static
tool-to-shard routing. The worker receives a canonical envelope rather than raw
HTTP headers or bearer credentials, re-reads current IAM authority, verifies
the shard identity and generation, and returns a bounded response. Unknown,
expired, malformed, unowned, or mismatched work fails closed.

At server startup the parent validates the externally anchored worker index,
opens each fixed launcher without following its final path component, copies it
once into a sealed kernel-backed snapshot, verifies the complete launcher
digest from that immutable descriptor, and retains it. Requests reuse the
sealed descriptor and never reopen the namespace path or hash the 23+ MiB
launcher inside the HTTP event loop. This also prevents in-place mutation of
the originally opened inode between verification and execution. Normal
bounded-listener shutdown
closes the descriptors only after every worker job has completed, been
cancelled, and been reaped. Descriptor ownership is consumed after the first
close attempt, including an error, so cleanup never retries a stale numeric file
descriptor that the kernel may already have reassigned.

Each deferred launch uses a generated session launcher with a close-on-exec
pipe handshake. The child creates its session and atomically publishes the
process-group id before the parent launch call returns. This lets startup
timeout and immediate cancellation target the real process group even before
the supervisor publishes normal readiness. After readiness, normal polling is
status-file-only; process probes run only during cancellation, startup failure,
or finalization rather than on every event-loop cycle. Probe results are
tri-state: only kernel `ESRCH` confirms absence; probe execution or permission
errors retain lifecycle state and defer cleanup.

## Build and publish

Use the current absolute PBLang compiler, never an implicit system
installation. Release packaging should provide a separate stripped,
path-remapped runtime and pass it through the PBLang privacy transformer before
embedding it:

```sh
export PBLANG_BIN="$(realpath ../pblang/target/release/pblang)"
export PB_MCP_WORKER_RUNTIME_PATH="<absolute privacy-checked runtime>"
"$PBLANG_BIN" run tools/build_http_worker_core.sapp --allow-all
"$PBLANG_BIN" run tools/build_http_worker_core_bundle.sapp --allow-all
```

`tools/sanitize_runtime_build_paths.sapp` performs the final length-preserving
redaction of an operator-supplied build prefix. It requires the absolute
`PBLANG_RUNTIME_INPUT`, `PBLANG_RUNTIME_OUTPUT`, and
`PBLANG_PRIVATE_BUILD_PREFIX` variables, publishes atomically, protects the
output executable through a directory handle, and never writes the private
prefix to its report. A release gate must additionally scan the resulting
runtime and launcher for private build/home paths before publication.

When only the frozen PBCK changes, `tools/recover_http_worker_runtime.sapp` can
recover the exact privacy-checked runtime from the previous launcher without a
bootstrap rebuild. It requires the previous external index anchor and an
absolute, nonexistent temporary output path inside one dedicated child directly
below verified sticky `/tmp`. The child must be owned by the current UID with
exact mode 0700. This protects both its contents and its directory entry from
other UIDs; recovery fails closed for other parent layouts.
For a new output parent, the wrapper can create it exclusively without
modifying any existing directory:

```sh
export PB_MCP_RECOVERED_RUNTIME_OUTPUT="/tmp/pb-mcp-recovery-<random>/runtime"
export PB_MCP_CREATE_PRIVATE_RECOVERY_PARENT=1
"$PBLANG_BIN" run tools/recover_http_worker_runtime.sapp --allow-all
```

The flag accepts only empty, `0`, or `1`; creation fails if the parent already
exists. Without the flag, the caller must provide an existing current-UID-owned
mode-0700 child directly below sticky `/tmp`.
Recovery verifies the index, full launcher,
embedded old core, and runtime digests. Current v2 indexes authenticate exact
runtime/core offsets and lengths. Anchored v1 indexes remain recoverable through
a fixed-native-buffer magic scan with bounded candidate/hash budgets. Hashing,
magic probes, and extraction all use one sealed launcher snapshot. Publication
uses an anonymous `O_TMPFILE` inode, exact bounded copy, file sync, and a
PBLang-generated `linkat` helper that links the exact held inode with
no-replace semantics, followed by parent-directory sync. No mutable source
stage name exists. The temporary runtime must be removed after re-bundling and
release verification, followed by removal of its dedicated private directory.

One-time migration of an anchored v1 index does not rewrite the launcher:

```sh
export PB_MCP_PREVIOUS_WORKER_INDEX_SHA256="<trusted-v1-index-anchor>"
"$PBLANG_BIN" run tools/migrate_http_worker_index_v2.sapp --allow-all
```

The tool prints a new v2 `index_sha256`. Replace the operator-managed anchor
only after recording and independently checking that output.

The publisher and migrator hold the same descriptor-bound release lock from
anchor verification through durable publication and read-back. They reject a
group- or world-writable release directory. Launcher/index staging files are
synced before atomic rename and the held release directory is synced after it,
so a success report includes both serialization and crash-durability
postconditions.

The second command prints `index_sha256`. Store that digest in operator-managed
configuration outside the repository. It is the external trust anchor for the
worker index; an index stored beside its own digest is not independently
trusted.

For a warm publication, provide the previous externally stored anchor:

```sh
export PB_MCP_PREVIOUS_WORKER_INDEX_SHA256="<previous index_sha256>"
export PB_MCP_WORKER_WARM_ONLY=1
"$PBLANG_BIN" run tools/build_http_worker_core_bundle.sapp --allow-all
```

Warm reuse requires the anchored index, current core/runtime digests, shard
identity, generation, tool ownership, no-follow launcher metadata, size, and
mode to agree. Both anchored v1 and v2 indexes remain valid warm inputs; v2
adds authenticated payload geometry and remains the preferred publication
format. Full launcher digest verification occurs once when the executor
starts, before the listener accepts requests. Each request receives a
short-lived inheritable duplicate of that exact verified descriptor; the
canonical descriptor remains close-on-exec. A startup mismatch prevents the
service from listening.
`PB_MCP_WORKER_WARM_ONLY=1` turns a cache miss into a refusal instead of a cold
publication, which keeps verification jobs from unexpectedly replacing release
artifacts.

## Start the loopback service

```sh
export PB_MCP_HTTP_TOKEN="<32-512 character secret>"
export PB_MCP_PRINCIPAL="<canonical principal id>"
export PB_MCP_WORKER_INDEX_SHA256="<externally stored index_sha256>"
export PB_MCP_HTTP_PARTIAL_ISOLATION=1
"$PBLANG_BIN" run main.sapp --allow-all -- serve 8090
```

The listener remains loopback-only. Partial isolation refuses startup unless
both the explicit opt-in and the external index anchor are present. Do not put
tokens, private identity state, or operator secrets in the release directory.

## Verification

```sh
"$PBLANG_BIN" run tests/semantics/pb_mcp_http_worker_core_artifact_test.sapp --allow-all
"$PBLANG_BIN" run tests/semantics/pb_mcp_http_executor_test.sapp --allow-all
"$PBLANG_BIN" run tests/semantics/pb_mcp_http_executor_concurrency_test.sapp --allow-all
"$PBLANG_BIN" run tests/semantics/pb_mcp_http_worker_recovery_test.sapp --allow-all
"$PBLANG_BIN" run tests/semantics/pb_mcp_http_worker_bundle_cache_test.sapp --allow-all
"$PBLANG_BIN" run tests/semantics/pb_mcp_router_worker_preflight_test.sapp --allow-all
"$PBLANG_BIN" run tests/semantics/pb_mcp_release_privacy_test.sapp --allow-all
```

The tests cover artifact execution, wrong shard/tool/fingerprint/deadline
refusal, anchored index loading, verified launcher execution, warm reuse,
wrong-anchor refusal, parent admission, explicit fallback for unowned tools,
startup-held descriptor reuse, two-client progress with one real worker, and
descriptor cleanup after all jobs are reaped. Recovery testing independently
reconstructs the embedded runtime from the current anchored launcher, verifies
its bounded size and exact digest, and removes the temporary payload.

## Security boundary and limitations

- The index digest must come from a trusted source outside the release tree.
- Verification and execution use the same held, no-follow file descriptor,
  removing the normal path check-then-exec race.
- Recovery publication links the exact synchronized anonymous inode into the
  destination namespace. A final-name collision cannot substitute or replace
  either the verified source or the existing destination.
- Publication, migration, and execution enforce one shared 256 MiB launcher
  ceiling; each embedded runtime/core payload remains separately capped at
  64 MiB.
- Full launcher hashing occurs once during startup rather than synchronously in
  each request. Startup therefore fails closed before listening if the release
  digest does not match.
- Wall time, CPU time, address space, open files, processes, stdin, stdout,
  stderr, child file output, response size, and cancellation are bounded.
- Direct launcher invocation by another process with the same Unix identity is
  outside the authenticated worker boundary. Protect the operator account and
  invoke tools through the parent service.
- The current worker launcher is Linux x86-64 only.
- The current shard is read-only. Effectful shards still require category and
  tenant concurrency limits, durable audit state transitions, and separate
  review before they can be enabled.
- Parent startup remains dominated by interpreter/module loading. The live
  isolated request path is functional, but further startup optimization is
  still needed.
- Worker execution can still reach roughly 1 GiB peak RSS for the complete
  process tree on this host. Sealed descriptor reuse fixes request-loop digest
  starvation and launcher-verification memory; it is not evidence that the
  worker runtime itself is memory-optimized.
  Partial-isolation service mode therefore caps concurrent worker requests at
  two. Higher concurrency requires measured memory scaling and an aggregate
  process-group or cgroup memory boundary rather than per-process limits alone.
- The previous whole-array recovery test measured about `2,015,668 KiB` peak
  RSS. The anchored v1-to-v2 migration now completes in about `1.69 s` at
  `24,452 KiB`. After exact-inode publication and durable release locking, the
  v2 recovery test (including a second collision attempt and output digest
  verification) completed in `1.95-2.14 s` at `24,608-25,456 KiB` across the
  current focused runs. The complete warm cache test reached
  `25,704-26,044 KiB`, with successful warm validation taking
  `1.809-1.819 s`, on the same host. These are focused local
  measurements, not universal platform guarantees.
