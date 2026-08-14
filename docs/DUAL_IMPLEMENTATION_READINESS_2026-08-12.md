# PB MCP Server Dual-Implementation Readiness

Review date: 2026-08-14

This document separates the release gates for the PBLang product and its Rust
reference. It does not assign a synthetic percentage. A gate is complete only
when its implementation and current reproducible evidence both exist.

## PBLang Product

### Completed in the current hardening slice

- Authenticated agent synchronization with server-owned per-agent keys,
  committed identities, transcript-bound HMAC-SHA256, expiry, replay and
  cross-identity negative tests.
- Fail-closed trust profiles and one explicit capability per effectful group.
- Descriptor-confined Linux project I/O, metadata, bounded locked append, and
  fail-closed non-Linux behavior. All 59 generic `FS.*` boundary calls found in
  the deeper audit were removed from product source.
- Process-group lifecycle, inherited address-space limits, independent child
  file ceiling, and bounded retained output through the PBLang Linux supervisor.
- Portable checked-in lock path plus content digest and executable lock gate.
- Clean generated-catalog UTF-8 and explicit functional status/evidence.
- Loopback HTTP request IDs, CSP, CORS variation, `nosniff`, `no-referrer`,
  authenticated request quota, and separate invalid-Bearer throttling.
- The current process-isolated semantic release matrix passes 235/235 with
  atomic checkpoints, exact runtime fingerprint, zero failures, and
  `production_gate_passed=true`. It binds 382 PBLang source, semantic-test,
  fixture, release-tool, and lock inputs to SHA-256
  `5ddefef6b1a3654637334ffce7a98da6ce06d58c2010d3c8e3ca9018dc0340ce`.
  Eight workers handled independent contracts while sockets, devices, nested
  VMs, and high-cost crypto tests ran exclusively. Duration was 2,915,441 ms
  and peak process-group RSS was 516,932 KiB.
- A 556-record Rust-to-PBLang parity manifest with one fail-closed state and
  actionable remaining-work record for every generated reference tool.
- `ide_detect` now uses a bounded descriptor-executed process snapshot, exact
  executable matching, explicit local capability, and no argv/environment leak.
- `ide_find_references` and `ide_goto_definition` now use bounded exact-symbol
  PBLang scans over race-resistant project snapshots, with strict schemas and
  dedicated negative tests.
- Native PBLang source diagnostics now back the editor-neutral, VS Code, and
  Zed diagnostic tools; formatter preview, atomic capability-gated formatting,
  IDE test execution, and Cargo/Pytest/PBLang project test execution have
  dedicated success and fail-closed contracts.
- `image_info` and `audio_info` now execute native PBLang bounded metadata
  parsing, and the PBLang-only `media_info` provides generic magic detection.
  They use same-inode descriptor snapshots, report complete versus prefix-only
  scope, and never launch `ffprobe`, ImageMagick, or a shell.
- `image_extract_exif` now executes bounded TIFF/JPEG APP1 parsing in PBLang.
  It rejects malformed/cyclic/duplicate structures and redacts GPS, timestamp,
  free-text identity, owner, serial and opaque vendor data before publication.
  Its focused contract and benchmark are current; HEIF/AVIF and XMP payload
  parsing remain explicit non-claims.
- The seven deterministic planning tools now match the reference field names,
  enforce exact schemas and bounded inputs/outputs, preserve compatible direct
  PBLang aliases, and carry focused regression evidence.
- Six additional MCP helpers now validate/generate bounded versioned manifests,
  tool specs, configs, templates and sampling plans; environment hints are
  complete but private-only. Three workflow tools now validate bounded DAGs,
  reject duplicate/dangling/cyclic graphs, and generate deterministic levels.
  The current parity manifest reports 556 complete and zero remaining generated
  tools (100% generated-reference functional completion, regenerated
  2026-08-14). The PBLang-native catalog separately contains 635 tools,
  including 30 bounded desktop/device/input/remote policy tools, 20 portable
  computer-use contracts, and 12 native MCP interoperability operations.
  Anonymous MCP clients see 363 public tools, while authenticated user or
  organization sessions see 670 unique catalog and
  router-native routes. Authenticated discovery does not
  bypass organization execution permission or per-tool capability gates.
  These 30 deterministic desktop/device contracts do not alter Rust-reference
  parity. The quick
  service scanner now provides native single-host TCP discovery and passive
  bounded banner identification without requiring `nmap`; full nmap OS/UDP/NSE
  behavior is not claimed. Two MQTT
  routes now use a native bounded PBLang MQTT 3.1.1 codec/client with QoS 0/1/2
  state machines, DNS pinning and private trusted-network/tunnel-only policy;
  public plaintext broker connections fail closed. Four
  Linux serial read/write aliases now share one binary-safe, descriptor-bound,
  deadline-bounded PBLang backend with exact baud policy, independent
  capabilities, explicit write confirmation and mandatory termios restoration.
  Three SSH/SFTP routes now use fixed system OpenSSH under PBLang-owned strict
  host-key, DNS-pinning, anonymous-credential, process-bound and no-replace
  publication policy; their real isolated-server contract includes verified
  cleanup. This is not a native SSH cryptographic stack claim.
  Six durable
  agent mutations are now fully bounded trusted-only operations: fan-out and
  pipeline batches preflight every record and commit once under one held lock,
  while handoff and subagent lifecycle messages preserve strict correlation
  metadata without mutating caller arguments.
- Local Ollama generation and embedding are now complete private PBLang
  operations rather than command plans. They use a bounded loopback-only HTTP
  transport, strict model/request/response/vector validation, default-deny
  capability admission, deterministic injected-transport tests, and a live
  local generation smoke. This does not expose Ollama through public MCP.
- `coding_agent_toolchains_catalog` preserves the Rust empty-argument catalog
  contract while adding bounded deterministic filtering, stable IDs,
  compatibility aliases, and explicit zero-effect/external-control boundaries.
- The GitKraken hosted catalog/redirect and AI integration/probe group now has
  strict public schemas and named regression evidence. Hosted operations remain
  redirect-only, while live stack probing requires a trusted profile, explicit
  terminal enablement, and an exact executable allowlist.
- `db_sqlite_query` and `db_sqlite_schema` now use a descriptor-confined stable
  source snapshot and a process-isolated query-only worker. The worker adopts a
  parent-held mode-0700 directory descriptor without changing cwd or reopening
  a namespace path, unlinks its private database before querying, and applies
  bounded input, output, time, row, and virtual-memory limits. SQLite mutation
  now runs only under explicit `PB_DB_WRITE_ENABLE=1` local trust, applies one
  parameterized statement in a private transaction, rechecks source identity,
  publishes atomically, and verifies the resulting digest. It remains private
  MCP behavior and explicitly does not claim that unrelated external writers
  obey its advisory lock.
- A PBLang-native readiness dashboard reports the canonical registry through
  bounded filters. Its immutable readiness index reduced repeated warm query
  median from 884.34 us to 261.86 us without changing results.
- The ten image transformation/analysis tools now use a bounded PBLang RGBA
  pipeline with native PNG paths, independent default-deny read/write/codec
  capabilities, race-resistant snapshots, atomic publication, exact schemas,
  negative tests, an example, and retained microbenchmark evidence. Optional
  non-PNG formats use a fixed byte-stream codec boundary; caller paths and
  environment data are never exposed to the codec.
- The thirteen audio transformation/analysis tools now share a bounded PBLang
  PCM16 core. Native WAV tests cover exact frames, channels, saturation,
  transformations, merge/mix, waveform and silence analysis. Compressed/video
  adapters retain a fixed byte-stream ffmpeg boundary and fail closed when the
  fixed codec is absent; live codec success is not claimed on the current host.
- PBLang now exposes `stdlib:linux_device_handle.sapp`, a descriptor-confined
  Linux character-device boundary with exact I2C/GPIO namespaces, no-follow,
  nonblocking bounded I/O, deadlines, and per-class ioctl allowlists. Its real
  PTY lifecycle test passes. GPIO read/write now use a stricter provisioned-pin
  sysfs adapter with separate capabilities and no implicit export. Classic CAN
  receive now uses a bounded native `PF_CAN` socket and typed frame parser.
  Active I2C probing and confirmed modem SMS now use bounded protocol-level
  adapters with focused positive and negative tests. Physical-device
  compatibility remains deployment evidence, not an inferred universal claim.

### Remaining release gates

1. **Functional depth:** the generated 556-tool parity manifest now has no
   plan-only, blocked, or missing entry. Product readiness remains separate from
   generated-reference parity and still requires current release evidence and
   every declared platform security backend.
2. **Cross-platform secure backends:** Linux and macOS now have PBLang-native,
   component-by-component `openat`/`O_NOFOLLOW` confinement for bounded reads,
   listing, metadata, atomic replacement, removal and serialized append/update.
   The shared implementation is live-tested on Linux and the Darwin ABI is
   contract-tested; physical macOS release verification is still required.
   Windows now has a PBLang-native root-relative `NtCreateFile` backend and a
   generated packed Win64 ABI bridge with bounded native memory. Exact, prefix,
   and non-zero-offset range reads, reparse refusal, replacement, exclusive
   create, listing, metadata, locks, rename, and removal are contract-tested.
   The remaining gate is a physical Windows x86-64 run of
   `tools/run_windows_dirfs_matrix.sapp` using the current stdlib, runtime,
   bridge, and canonical test source. The classifier rejects emulated, stale,
   incomplete, pathname-fallback, or wrong-digest evidence.
3. **Package-manager reproducibility:** `stdlib:portable_lock.sapp` and
   `tools/pblock.sapp` now publish bootstrap-generated local dependencies using
   their validated manifest-relative paths without changing content hashes;
   relocation contracts pass in a sibling checkout. The retained bootstrap
   resolver still resolves nested locked relative paths from the caller CWD,
   so source dependency packages must omit their own nested bootstrap lock or
   use the documented sibling-compatible path until the PBLang package loader
   fully replaces it.
4. **Independent assurance:** cryptographic protocol, native FFI, process,
   filesystem, and network boundaries still require an independent audit and
   release threat model.

## Rust Reference

### Current verified state and blockers

1. **Clean-clone reproducibility:** the current `Cargo.toml` uses locked
   registry dependencies and has no active `[patch.crates-io]` or `vendor/`
   path dependency. The retained optional provenance snapshot contains 58
   reviewed source files and reproduces aggregate SHA-256
   `b5c9517dd61d1256351f35428fde79fdf61650ef04c6d4c6185b5994a4f6e653`.
   Its files remain absent from the Git index, but this no longer blocks a
   clean checkout because the active dependency policy does not reference it.
2. **Gateway implementation is unified:** both gateway binaries are six-line
   bootstrap wrappers around the canonical `src/gateway` library. The current
   focused gateway suite passes 22/22.
3. **Execution lifecycle is bounded:** `/exec` drains stdout/stderr through
   byte-capped readers, uses `kill_on_drop`, starts a private process group, and
   has timeout/descendant and high-output regression tests.
4. **File reads are bounded while reading:** `/read-file` uses `Read::take`,
   returns truncation metadata, and includes a sparse-file regression test.
5. **Control-plane defaults fail closed:** production secret/rate policy is
   startup-validated and the current control-plane suite passes 7/7.
6. **Focused reference checks pass:** the PBLang supervisor runs fixed Cargo and
   Node executables with descriptor-held cwd, process-group deadlines, bounded
   output, and memory ceilings. Cargo gateway check/test and control-plane
   security/typecheck pass 4/4. Node's measured peak RSS is 80,948 KiB; its
   64 GiB ceiling is a sparse virtual-address allowance required by V8/wasm,
   not measured physical usage.
7. **Release evidence remains incomplete:** a clean checkout must pass
   formatting, Clippy, workspace tests, dependency audit, secret scan, and exact
   gateway integration tests on the supported platforms. The current manifest
   uses locked registry dependencies and no longer requires local path patches.

Current local evidence is deliberately split. The focused Rust runtime checks
above pass 4/4, and the fresh bounded PBLang semantic matrix passes 235/235 with
zero failures. The Windows root-relative handle implementation is complete, but
its current physical Windows x86-64 evidence remains open. Earlier formatting/Clippy evidence
passed, while the latest recorded dependency audit still reports
RUSTSEC-2026-0204 and RUSTSEC-2026-0257 plus four allowed warnings. The current
Cargo manifest no longer references `[patch.crates-io]` or `vendor/`; the
bounded dependency-policy check therefore treats the retained 58-file vendor
snapshot as optional provenance rather than a clean-checkout dependency.

`release/PB-MCP-dual-implementation-readiness.json` is the source of truth. It
currently reports one blocker: the missing PBLang-native Windows root-relative
handle physical verification report. The Rust reference checks pass, its
active dependency policy is clean-checkout ready, and the PBLang full semantic
matrix is current.

## Migration Exit Gate

The Rust reference can be retired only when every required Rust tool has a
PBLang implementation with an equivalent or stricter schema, equivalent or
better behavior, matching negative/security tests, and supported-platform
evidence. Catalog routing alone is not parity. Until that gate passes, keep the
Rust tree read-only as a reference and do not call either implementation fully
production-ready.
