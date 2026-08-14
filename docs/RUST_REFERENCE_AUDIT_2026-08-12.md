# Rust Reference Audit Verification

Review date: 2026-08-12

Rust reference commit: `a915a1e325cc26461a2756552cb644e28d01685f`

Scope: the Rust reference under `library/tools/rust/pb-mcp-server` and the
corresponding security boundaries in this PBLang implementation. No Rust source
was changed. This is a bounded source/build/dependency review, not a penetration
test, formal verification, or independent cryptographic audit.

## Result

The supplied audit is substantially correct. Five implementation findings and
the status-page UX finding are confirmed. The dependency-audit finding is
outdated: RustSec is wired into CI and `cargo-audit` is available locally, but
the current lockfile fails that audit with two vulnerabilities.

The separate formatting/Clippy failure described in a broader PBLang review
does not reproduce for this Rust pb-mcp-server commit: `cargo fmt --all --
--check` and `cargo clippy --workspace --all-targets --locked --offline -- -D
warnings` both pass in the local checkout. This local success does not resolve
the clean-clone vendor failure below.

| Supplied finding | Verification | PBLang disposition |
|---|---|---|
| ignored local vendor patches break clean builds | Confirmed | Not applicable; the PBLang product has no Cargo dependency |
| `/exec` timeout leaves process/output risk | Confirmed | Already replaced by authenticated, fixed-argv, namespace-isolated `sandbox_exec` |
| `/read-file` loads the complete file before clipping | Confirmed | Fixed with descriptor-bound bounded prefix snapshots |
| control-plane auth/rate limiting defaults fail open | Confirmed | PBLang HTTP is loopback-only, requires a bearer token and now rate-limits authenticated requests with fail-closed configuration |
| `uptime_secs` is Unix epoch seconds | Confirmed | Fixed in the shared PBLang product runtime |
| three divergent gateway implementations | Confirmed | Not copied; PBLang has one server and one router |
| dependency audit is not enforceable | Partly outdated | Rust CI has RustSec, but its current result is failing |
| status UI lacks an accessible/admin workflow | Confirmed | No equivalent remote control-plane UI is exposed by the PBLang server |

## Evidence

### P0 - Clean Rust export cannot compile

`Cargo.toml` patches `libp2p` and `eframe` to `vendor/` paths. `vendor/` is
ignored and contains no tracked files. A `git archive HEAD` clean export followed
by `cargo check --lib` exits 101 because
`vendor/eframe-0.35.0-pb/Cargo.toml` does not exist. `cargo metadata --no-deps`
is not a valid build test because it does not resolve the patched source.

The local working checkout does contain ignored vendor copies, which explains
why local resolution can appear healthy. Release evidence must come from a clean
tracked checkout.

### P1 - Rust command execution is not bounded safely

All three Rust gateway implementations accept caller-controlled shell text,
run `sh -lc`, wrap `cmd.output()` in a Tokio timeout, and collect stdout/stderr
without a byte ceiling. They do not retain a child/process-group handle or set
`kill_on_drop(true)`. A timeout therefore does not prove descendant termination
and output can exhaust memory before the deadline.

The PBLang `sandbox_exec` route does not accept shell text. It allows only
`echo`, `true`, `false`, `pwd`, and bounded `uname` arguments; uses fixed
absolute executables; requires a trusted profile; mounts a descriptor-held
workspace read-only; creates user, PID, network, IPC, and UTS namespaces; drops
capabilities; clears the environment; applies memory/CPU/process/file limits;
and uses TERM followed by KILL. Its allowed commands have intrinsically bounded
output. A future general process API still needs streaming bounded output and
native process-tree cancellation before arbitrary executors can be added.

### P1 - Rust file reading allocates before enforcing its quota

Each Rust gateway calls `fs::read(path)` and only then clips to 512 KiB. The
PBLang path now opens every component with directory handles and `O_NOFOLLOW`,
copies no more than `4 * max_chars` through `sendfile` into a private memfd,
decodes only a valid UTF-8 boundary, and returns source size plus explicit
`truncated` metadata. Large sparse-file and split-UTF-8 regression tests pass.

### P1 - Rust control-plane defaults are fail open

`requireControlPlaneAuth` allows all calls when `CONTROL_PLANE_TOKEN` is absent.
The rate limiter is disabled by default, defaults to one million requests per
second when enabled, accepts invalid limits by allowing the request, and falls
back to caller-controlled `x-forwarded-for`. `/auth` can mint a token when the
admin token, join secret, and proof-of-work are all absent, provided only that
`AGENT_TOKEN_SECRET` exists. Shared-secret comparisons use ordinary string
equality.

The PBLang server refuses non-loopback binds and refuses HTTP startup without a
32-512-character `PB_MCP_HTTP_TOKEN`. All routes use constant-time bearer
comparison. Authenticated requests then pass through a bounded default-on
admission layer. It accepts only validated rate/window configuration, caps
identity state, rejects clock regression, and uses a server-owned identity
rather than forwarded client headers. Invalid production configuration refuses
startup. Stdio remains the local subprocess transport. No public Netlify
control plane is part of this PBLang product.

### P2 - Uptime and gateway duplication

The Rust metric returns `now_ms() / 1000`, which is epoch time. Shared PBLang
`product_runtime` now records `started_ms` once and reports non-negative
`uptime_ms` and `uptime_secs` from elapsed time.

Rust duplicates gateway behavior across 1,278 lines in `src/gateway/routes.rs`,
1,467 lines in `src/bin/pb-gateway.rs`, and 1,749 lines in
`crates/pb-gateway/src/main.rs`; the files differ. The PBLang implementation has
one `src/server.sapp` transport boundary and one `src/router.sapp` dispatcher.

### P1 - Current Rust dependency state

`cargo audit` reports two vulnerabilities:

- `RUSTSEC-2026-0204`: `crossbeam-epoch 0.9.18`, fixed in 0.9.20.
- `RUSTSEC-2026-0257`: `webbrowser 1.2.1` argument injection, fixed in 1.2.2.

It also reports unmaintained `paste 1.0.15` and unsoundness advisories for
`anyhow 1.0.102`, `event-listener 5.4.1`, and `memmap2 0.9.10`. CI contains a
RustSec audit job, so the problem is not absence of enforcement but a currently
failing dependency state. These findings belong to the read-only Rust reference
and were not hidden by changing PBLang code.

### P3 - Rust status-page UX

The Netlify page is a basic JSON viewer. It automatically fetches status without
an auth workflow, assumes every response is JSON, has no `aria-live` region,
does not disable its button while loading, and lacks latency, last-updated,
retry guidance, dark mode, and constrained responsive layout. It does use
`textContent`, which is a positive XSS control.

Copying this page would widen the PBLang attack surface without completing an
operator workflow. Any future PBLang admin UI must use a server-managed session,
native controls, live status semantics, robust content-type handling, keyboard
navigation, and a narrow authenticated loopback boundary.

## Verification

- PBLang `linux_dirfs` test: descriptor locks, bounded whole reads, bounded
  prefix reads, UTF-8 boundary handling, symlink rejection, and cleanup pass.
- PBLang PB-MCP security test: path confinement, secret redaction, symlink
  rejection, and a 1 MiB sparse-source bounded preview pass.
- PBLang runtime guard test: real elapsed uptime, bounded request admission,
  request-body rejection, CORS boundary, and dispatch cache accounting pass.
- PBLang HTTP admission test: invalid environment configuration refuses
  startup; unauthenticated traffic is rejected before quota consumption;
  authenticated quota, reset, clock regression, identity cardinality and
  `Retry-After` behavior pass without trusting forwarding headers.
- Strict entry scans report zero unsuppressed findings in `secure_file`,
  `product_runtime`, `security`, and `server`. The server report retains one
  audited medium suppression for its loopback-only HTTP diagnostic URL; the
  bind guard and mandatory bearer authentication remain enforced in code.
- The 21-iteration 4 KiB preview benchmark over a 256 MiB sparse source measured
  `0.2473 ms` median, `0.3010 ms` p95, zero outliers, and a stable `8.45%` CV.
- The earlier complete baseline covered 59 semantic files. The current tree has
  61 files after the terminal and HTTP-admission contracts; focused terminal,
  functional-registry, HTTP-admission, protocol and central-router regressions
  pass. A new full 61-file run is not claimed.

The current ignored-vendor checkout passes
`cargo check --workspace --all-targets --locked --offline` in 59.95 seconds and
`cargo fmt --all -- --check`; current Clippy with `-D warnings` also passes in
15.46 seconds. A clean `git archive HEAD` fails the Cargo check with exit 101 at
the missing patched `vendor/eframe-0.35.0-pb/Cargo.toml`, confirming that local
success is not reproducible release evidence.

## Remaining Limits

- Non-Linux project filesystem backends now fail closed for sensitive project
  reads, listings, writes, and removals until a race-resistant handle backend
  exists; they no longer downgrade to lexical confinement.
- `proc_spawn_wait` remains the backward-compatible host primitive, but new
  Linux workloads can use the PBLang-native `linux_process` layer. It provides
  direct argv execution, separate bounded stdout/stderr snapshots, asynchronous
  lifecycle methods and verified process-group cancellation. `sandbox_exec`
  now uses that layer in addition to its fixed command policy and namespaces.
- The dependency-wide semantic security scan remains fail-closed/incomplete on
  recursive JSON and secure-file paths under its bounded AST budget.
- Functional status remains `production_ready=false`; routed catalog coverage
  is not equivalent to implementation completeness.
