# Desktop startup, local preferences and AI context intake

This delivery is a verified slice, not completion of Rust retirement or PBLang
1.0.0. Security review was performed by the coordinating assistant under the
user's explicit replacement of the unavailable security agent.

## Implemented

- Local on-demand window presentation: discovery does not present the operator;
  the first desktop operation presents it once. Hidden discovery still runs the
  contained process and heartbeat. Separate connections are not yet reattached
  to a durable shared UI. Existing fixed-unit protection prevents competing
  launches from replacing an active personal session.
- A foreground local dialog can change saved confirmation cadence after input
  revocation. Cancellation preserves the record; scopes and limits do not grow.
  Saved finite allowances still require confirmation on reconnection. The
  installer does not grant input, read enrollment secrets or rewrite approvals.
- `gtk_window_present` and `gtk_window_destroy` use the supported one-pointer
  void ABI directly from PBLang. Old C wrappers remain retained and inactive for
  these symbols. Other GTK ABI shapes and operating-system transports still
  use temporary foreign boundaries. This is not a PBLang-only desktop runtime.
- `ai_context_budget` is an original PBLang implementation of required-first,
  caller-prioritized context selection, available through the offline MCP
  profile. See [CONTEXT_BUDGET.md](CONTEXT_BUDGET.md).

## Read-only intake and parity limits

A bounded metadata traversal visited 8,239 directories through depth six,
excluding dependencies, caches and build-output directories. It identified 24
candidate AI-related directories; 52 selected source files no larger than
150 KB were read for concepts. Their content hashes were retained locally to
check that this work left them unchanged. No unknown source was executed and
no provider settings, weights or credentials were loaded. This was not a full
semantic review of every project or drive.

Useful concepts included prompt budgeting, history compaction, document
retrieval/ranking, model routing and explicit memory. Context budgeting is the
implemented result here; the remaining concepts are candidates, not delivered
features. No external source was copied into the new algorithm.

The old Rust catalog contains 277 literal name declarations, which are not a
reliable count of unique working tools. A checked-in PBLang parity manifest
reports 556 complete entries but still declares production/retirement readiness
false; this older manifest does not establish current end-to-end parity. Both
reviewed Rust dashboard entrypoints contain demo data and explicitly unwired
live gateway polling/control. Recreating their appearance would not establish
working live control. A source scan found 71 PBLang files containing foreign
blocks, including tests/build helpers. Full replacement remains unfinished.

## Validation and installed artifacts

- 242 boundary regression tests passed, including malformed requests, fixed
  error behavior, service startup settings and real offline context requests.
- Synthetic X11 operator checks passed: hidden discovery remains alive, one
  window after actual activity, cancel/save/reconnect preference behavior,
  revocation, minimize/close, overlays and dashboard behavior. The tested Stop
  during blocked input completed in 309.4 ms.
- Frozen desktop checks passed: real synthetic capture/input, one-event quota,
  redacted audit, stream limits, Stop and process cleanup. Launcher Stop took
  125.8 ms; viewer exit/parent-loss cases removed all three owned children.
  Tests of the fixed personal user service were intentionally skipped to keep
  the active personal session intact. No personal display or enrollment was used.
- Stateful transport checks passed, including hanging effects, deadline,
  cancellation, heartbeat loss, malformed/oversized frames, native child cleanup
  and file quota failures; uncertain effects were not replayed.
- Four offline PBLang suites and 25 independently generated source-reference
  cases passed, with actual ten-tool MCP discovery and filesystem denial checked.
  Context boundary tests, its direct example and two PBLang runtime/resource
  suites passed separately. Lint passed for 20 touched source/example/test files
  with existing style/foreign-block unused-variable warnings.

Desktop manifest SHA-256:
`36715d0dfe981cba514ea05b92647045a0926397e6900853a85bd99d351b99db`
(91 files, 34,746,662 bytes). Offline manifest SHA-256:
`375e18ac9f909897ef4a68e4612ac4c9d2b37a7e7ac50b66c20fcd5ab7f9c636`
(13 files, 33,598,971 bytes). Both were installed and verified; actual calls to
the installed offline artifact passed positive, negative and recovery checks.
Already-running clients may need reconnection to load the new snapshots.

## Resource observations and remaining work

At two synthetic X11 frames per second, five one-second samples after two
warmups measured median summed CPU 710 ms and summed RSS 314,048 KiB, with
nearest-rank p95 940 ms / 348,816 KiB. Scope: viewer, operator and worker;
shared RSS is counted repeatedly, and supervisor/X server are excluded. These
are absolute observations, not a before/after speedup or physical-memory claim.
Live viewing still has substantial overhead and needs further work.

The retained runtime's weak registries can retain metadata from short-lived
allocations; allocation counters are not current live RAM. Nested same-thread
VM collection also lacks complete suspended-caller root knowledge. This delivery
adds explicit library diagnostics; it does not solve general ownership or
arbitrary out-of-memory failures. The previously delivered specialized desktop
event-loop maintenance must not be applied globally to untrusted/nested VMs.

Remaining: durable multi-client UI lifecycle, complete Rust feature verification,
remaining foreign-block replacements, lower live-view resource use, full
runtime/FFI ownership and platform parity, broader AI/DL capabilities and real
guest-OS validation. Model labels remain client declarations, not authenticated
proof of which model is acting. No EnterpriseOrg server was used.
