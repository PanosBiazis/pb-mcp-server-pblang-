# Security, Vulnerability, Bug, and Product-Quality Review

Review date: 2026-08-12  
Baseline commit: `2e7a9bc4920d810f825cf2a595c157515b108734`  
Scope: repository-local PBLang implementation, tests, examples, manifest,
lockfile, HTTP boundary, filesystem boundary, subprocess adapters, discovery,
and documentation.

## Review Boundary

This is a bounded source and runtime-contract review. It is not a penetration
test, formal verification, independent cryptographic audit, or evidence for a
production-ready claim. The Rust project is a read-only reference; this
hardening slice adds no Rust source.

Unlike the external review environment, this checkout has the current PBLang
compiler at `../pblang/target/release/pblang`. Focused semantic and live Linux
boundary tests listed below were therefore re-executed. A new full-suite claim
is intentionally withheld until the complete resource-aware run finishes.

## Executive Result

The eight reported findings were valid for the reviewed baseline or exposed a
real gap in its evidence. This slice resolves SQ-01, SQ-02, SQ-04, SQ-06,
SQ-07, and SQ-08, closes the caller-controlled portion of SQ-03, and verifies
that SQ-05 is already enforced by the current PBLang process supervisor.

Update verified 2026-08-14: all 556 generated-reference tools are now complete,
and the Rust manifest no longer depends on its retained 58-file vendor
snapshot. Production readiness remains false because the complete semantic
matrix is stale after the latest test additions and PBLang still lacks a
physically verified Windows root-relative handle backend. Security hardening
does not convert incomplete platform evidence into complete behavior.

## Finding Status

### SQ-01 - Resolved - Agent synchronization identity

Sync state is now versioned and each participant receives a server-generated
private key stored outside the project under the user's private configuration
directory. Confirmation requires an HMAC-SHA256 over `sync_id`, participant,
snapshot hash, and deadline. The public state stores only key commitments.
Identity is not accepted solely because a caller writes a participant name.

Negative tests cover missing, wrong-participant, wrong-transcript, replayed,
expired, and concurrent confirmations. Keyring roots and files are verified as
mode 0700 and 0600 respectively on Linux.

### SQ-02 - Resolved - Trust policy defaults

Unset and empty network profiles now resolve to `restricted`. Only exact
`local` and `lan` values may enter a trusted boundary, and every effectful
group also requires its own `PB_*_ENABLE=1` capability. Unknown or misspelled
profiles fail closed. Tests cover unset, empty, public, mixed-case, misspelled,
and explicit trusted configurations.

### SQ-03 - Resolved for caller-controlled project I/O

Linux project reads, directory listings, metadata/size checks, directory
creation, writes, bounded appends, and removals use descriptor-oriented
no-follow backends. Other platforms fail closed instead of silently
downgrading to lexical validation. The deeper wrapper audit found 59 calls
through `stdlib:fs.sapp`; caller-controlled and durable-state uses were moved to
the confined boundary and the generic wrapper import is now forbidden in
`src/`. A machine-enforced inventory also permits only five fixed-path/internal
self-test builtins in `sandbox_exec.sapp`.

Durable JSONL append uses a descriptor-held lock, a bounded snapshot, and an
atomic replacement. Negative tests prove a final-component symlink cannot
redirect an append, and two simultaneous PBLang processes preserve all 40
unique records without corruption or lost updates.

Portable directory-handle implementations for non-Linux systems remain future
platform work. Until then, mutation and secret-bearing reads are unavailable
there rather than weakly confined.

### SQ-04 - Resolved in the committed product lock

The checked-in lock uses `../pblang/stdlib` plus its content digest and no
workstation path. `tools/check_reproducible_lock.sapp` rejects Unix, UNC, home,
and Windows absolute dependency paths and dependencies without matching
digests. The current compiler still canonicalizes path dependencies during
`pblang build`; the release workflow must normalize and re-check the generated
lock until the package manager itself is self-hosted in PBLang.

### SQ-05 - Verified mitigated - Process output memory

Current terminal and sandbox execution route through
`stdlib:linux_process.sapp`. The generated supervisor captures stdout and
stderr in private no-follow files under an independent 64 MiB kernel file-size
ceiling. `finish` reads at most the caller's smaller aggregate output budget,
reports truncation, and never loads the complete transcript into the VM.
Timeout/cancellation targets the private process group and verifies descendant
termination. A regression test also proves that a 32-byte retained log budget
does not incorrectly prevent a legitimate 1 MiB child artifact. No command
allowlist was widened in this slice.

### SQ-06 - Resolved - Catalog UTF-8

The catalog contained 46 known double-decoded sequences. The PBLang-only
maintenance tool `tools/repair_generated_catalog_utf8.sapp` replaced only the
eight known signatures and atomically published the result. The catalog
quality contract rejects those signatures and Unicode replacement characters.

### SQ-07 - Resolved - Discovery semantics

Every generated tool now has one explicit status: `complete`, `plan-only`,
`blocked`, or `missing`, plus machine-readable evidence IDs. Public discovery
does not infer completion from routing. The new catalog quality test verifies
status coverage and evidence shape for every generated entry.

### SQ-08 - Resolved for the loopback HTTP product

All responses now include a server-generated request ID, `Vary: Origin`,
`X-Content-Type-Options: nosniff`, a restrictive CSP, and
`Referrer-Policy: no-referrer`. Invalid Bearer attempts use a separate bounded
failure budget; a valid token bypasses that failure budget and is still subject
to the authenticated request quota. Counters contain no token or body data.
Loopback-only binding and exact constant-time Bearer validation remain
mandatory.

## Additional Correctness Findings Fixed

- Thirty-four semantic files declared `main` without invoking it. All are now
  executable contracts, and a meta-test rejects future missing entrypoints or
  non-executing pass markers.
- Stratified split used an affine seeded hash that often preserved selection
  order. It now uses a seeded universal permutation.
- N-gram similarity discarded its non-empty result because a trailing block
  semicolon evaluated to `nil`.
- Agent aggregate tie ordering, integer timestamps, prime-factor validation,
  exact combination saturation, import classification, outline map typing,
  context marker budgeting, array MCP wrapping, and several brittle numeric
  assertions were corrected as the dormant tests became real.

## Current Verification

- A historical complete 73-file semantic matrix passes with zero failures. It
  is retained as baseline evidence, not presented as current after new tests.
- The current focused dual-readiness matrix passes 6/6 in 67,624 ms with
  96,212 KiB peak process-group RSS. It correctly does not satisfy the full
  production gate.
- PBLang-supervised reference checks pass 4/4: Cargo gateway check/test and
  control-plane security/typecheck. All use fixed executables, descriptor cwd,
  bounded output, process-group deadlines, and memory ceilings.
- Agent synchronization and concurrent confirmation tests pass.
- Security profile/path, symlink-append, concurrent-append, and complete generic
  filesystem-wrapper inventory tests pass.
- Sandbox execution, network, file watcher, diff, file crypto, file signature,
  bounded scan, terminal, and system-probe contracts pass.
- HTTP admission/security-header/auth-throttling contract passes.
- Catalog UTF-8/status contract and portable lock contract pass.
- Exact-symbol IDE reference/definition contracts and strict path/schema
  negative tests pass.
- Native source diagnostics, format preview, capability-gated atomic formatting,
  IDE test execution, and project test-runner contracts pass, including public
  profile, missing-capability, allowlist, traversal, option-shape, and schema
  negative cases.
- Bounded metadata survey, project gap audit, and before/after progress-gate
  contracts pass with strict nested-record and aggregate text limits.
- Native image/audio/generic media metadata contracts pass for PNG, WAV, PDF,
  wrong-kind content, traversal, alias conflicts, unknown arguments, 2 MiB
  bounded-prefix inspection, and symlink rejection. The warm benchmark measured
  107.6 us median per PNG inspection and 119.5 us per WAV inspection.
- Native EXIF parsing now covers little-/big-endian TIFF and JPEG APP1 with
  bounded offsets, cycle/duplicate rejection, exact schemas, symlink rejection,
  same-inode source accounting, and mandatory privacy redaction. Current warm
  medians are 41.02 us for a pure parse and 150.87 us for the complete confined
  MCP file call; no external process is involved.
- Seven deterministic planning handlers now have strict canonical schemas,
  bounded strings/arrays, exact output clipping, Rust-compatible field names,
  and negative contract tests. The readiness dashboard derives its counts from
  the canonical registry and serves bounded cached projections without storing
  caller data.
- The current focused process-isolated planning/readiness/agent/JSON/protocol
  gate completed in 44,613 ms with 9/9 passed and 144,064 KiB peak sampled
  worker-process-group RSS. It remains focused evidence, not a production gate.
- The focused process-isolated 8-test gate completed in 43,218 ms with 8/8
  passed and 143,528 KiB peak sampled worker-process-group RSS.
- MCP protocol contract passes with the repository-relative lock.
- The historical process-isolated release baseline completed in 783,667 ms with 510,380 KiB
  peak sampled worker-process-group RSS and 453,652 KiB peak coordinator RSS.
  Each worker had a 768 MiB inherited address-space limit, aggregate memory
  monitoring, bounded retained output, timeout/cancellation, and an atomic
  checkpoint. The runtime SHA-256 is
  `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`.
- The current focused EXIF/media/security matrix is published separately and correctly reports
  `production_gate_passed=false`; filtered runs cannot replace full evidence.
- `git diff --check` passes.
- The generated parity manifest covers all 556 generated tools exactly once;
  use `release/PB-MCP-rust-pblang-parity.json` for the current counts rather
  than retaining another stale manual copy.

## Remaining Release Work

1. Run bounded dependency-wide security analysis without claiming completeness
   if its AST/taint budget is reached.
2. Continue moving coherent groups from missing/blocked/plan-only to complete
   only with strict schemas, implementation, examples, tests, and benchmarks.
3. Add native non-Linux directory-handle backends before enabling sensitive
   filesystem tools on those platforms.
4. Track or pin all 58 byte-verified Rust-reference vendor source files and
   prove the build from a clean checkout.
5. Rerun the full bounded semantic matrix after the current source/test graph
   is stable.
6. Perform independent review of cryptographic protocols and OS-native process,
   network, and filesystem boundaries before a production-security claim.

## Release Position

The current tree has materially stronger integrity, reproducibility, and
operational HTTP controls than the reviewed baseline. It must still report
`production_ready=false` while the canonical functional registry contains any
plan-only, blocked, or missing product behavior.
