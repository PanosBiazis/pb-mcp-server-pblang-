# MCP idea intake, 2026-09-17

This is a bounded functional-idea review, not a complete migration of external
products. No external source was copied into product modules, installed, built
or executed. No EnterpriseOrg or Hetzner server was used. The source software tree
was read-only; the four selected source files were hashed before/after reading.

The metadata survey examined 41,501 entries in the requested software tree and
31,212 entries in a separate shallow external-drive survey. These overlap and
must not be added as a unique-file count. Depth, excluded build/cache trees and
time budgets make both surveys partial. Filename matching produced false
positives as well as neural-network candidates. Four selected source files were
read for structure/declarations; this is not a review of all AI implementations.
Available Codex metadata contained 988 tools; metadata access is not access to
their source code, trained models, hosted services or the user's account data.

| Inspiration | Implemented/reused here | Still absent from this deployment |
| --- | --- | --- |
| [Context7](https://github.com/upstash/context7) | Independent exact-version documentation ranking over supplied records | Hosted documentation fetch, full documentation corpus, semantic retrieval |
| [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Independent numeric request summary | Browser attachment, live traces, screenshots and actions |
| Graphify | Native iterative path search over projected graph exports | Source indexing, AST support for PBLang, automatically opening graph files |
| Local neural projects | Independent dense forward calculation with explicit shapes and stable sigmoid | Training, LSTM migration, automatic dataset normalization, loading arbitrary weights/files |
| [Supabase MCP](https://github.com/supabase/mcp) | Existing broader PB-MCP data/SQLite tools were identified as the local foundation | Supabase account/API/OAuth adapter; no database connected |
| [Vercel MCP](https://vercel.com/docs/agent-resources/vercel-mcp) | Project-scoped tool groups inform the fixed deployment design | Vercel account/API adapter or any deployment |
| [Windows-MCP](https://github.com/CursorTouch/Windows-MCP), [MacOS-MCP](https://github.com/CursorTouch/MacOS-MCP) | Existing PB-MCP computer-use validation/planning modules reviewed | Windows/macOS device actuation and OS-specific tests |
| Retained master-control design | Human consent, short-lived authority and Stop retained as requirements | A secure effectful MCP-to-PBRemote session bridge |

The macOS name is ambiguous across several projects; the two CursorTouch
repositories above are reviewed examples, not a claim that they are the exact
repositories intended by the user. Their platform claims are not PBLang test
evidence.

The existing `watcher_tools.sapp` exposes read-only master-control status; it
intentionally does not expose unlock/approve/execute. String command filters
and a local nonce file are insufficient to authorize broad MCP actions. The
desktop follow-up needs server-owned sessions, fresh foreground consent,
generation-based revocation, bounded capture/input and an effective Stop.

Next work in dependency order: bounded portable stdin and cancellation; complete
the ChatGPT account/tunnel setup after transport review; implement and test the
PBRemote effect bridge; add explicit provider adapters with separately scoped
credentials; extend independently implemented neural/data helpers; validate
Windows/macOS/Android hosts. Existing broad PB-MCP availability must continue
to distinguish complete, planning-only, blocked and missing functionality.
No claim of PBLang 1.0.0 readiness or universal platform support is made.


## 2026-09-18: supplied PBLang AST graphs implemented

The Graphify idea now has an independently implemented `pblang_source_graph`
tool in PBLang. It reuses the self-hosted parser and emits structural containment
and exact supplied-module import links without executing source, following
imports or inventing resolved dynamic calls. The Graphify node/link export was
queried by the installed Graphify tool against synthetic source. This does not
replace Graphify's built-in analyzer or complete automatic whole-project indexing.
See [SOURCE_GRAPH.md](SOURCE_GRAPH.md) for contracts, privacy, tested bounds and
measured cost. No additional disk sweep or marketplace intake was performed in
this slice; the earlier inventory remains partial.

Desktop/master control now has a separate contained implementation, synthetic
tests and an installed but disabled client entry; personal enrollment has not
completed. ChatGPT integration is deferred in favor of local Codex without an
OpenAI API key. These updates supersede older status observations above.


## 2026-09-18: live text documentation retrieval

`documentation_sources` and `documentation_fetch` now provide a fixed official
source catalog and real authenticated/capability-gated retrieval in the normal
PB-MCP router. Five real HTTPS sources were verified, including MCP, Supabase
and Vercel documentation; digest-bound continuation was checked against Python
documentation. This converts the earlier documentation-fetch idea into working
PBLang behavior, with a narrow Python HTTPS boundary and no copied provider code.
See [DOCUMENTATION_RETRIEVAL.md](DOCUMENTATION_RETRIEVAL.md).

The general network adapter's current FFI availability gate remains closed. It
was not relaxed. The new read-only adapter does not connect provider accounts,
query databases, deploy projects or attach a browser. Network-enabled Codex
installation with independently verified cancellation is still open; the
eight-tool offline deployment remains unchanged. No additional disk inventory
was performed in this slice.

## Documentation connection: owned cancellation scope

The fixed-source documentation idea now has a distinct local MCP profile. Its
PBLang core makes the validated retrieval request, while a narrow OS adapter
owns both worker and HTTPS lifetimes. Internal frames are never client results;
one fetch phase is allowed and cancellation cannot replay it. This is an
original implementation derived from the existing process-lifecycle contracts,
not copied provider/MCP code. See DOCUMENTATION_PROFILE.md for verified scope.
No additional disk scan, external project execution or plugin installation is
claimed for this slice. Browser/account adapters and broader migration remain.

## Real-browser core acceptance

The Chrome DevTools idea now has a pure PBLang command/normalization core and
three real Linux browser acceptance cases, including script-disabled rendering,
explicit script execution and infinite-loop cleanup. The fixed test harness uses
private CDP pipes and verified namespace/cgroup containment. It is not an
installed MCP tool or an engine provenance/update system. See
[BROWSER_INSPECTION.md](BROWSER_INSPECTION.md). Live-page navigation, browser
permissions, screenshots/actions and production client integration remain work.
No new broad disk scan or marketplace migration is claimed in this slice.


## Isolated browser tool installed in Codex

The real-browser core now has a separate MCP profile with fixed command
admission, a pinned current-Stable engine candidate, bounded private CDP pipes
and tested request/parent lifetimes. This turns the earlier DevTools-inspired
inspection idea into a usable local tool in original PBLang plus a narrow OS
boundary. It renders supplied HTML; live browsing, screenshots/actions and
provider accounts remain distinct unfinished work. See
[BROWSER_PROFILE.md](BROWSER_PROFILE.md) for installation, costs and limits.
No additional disk scan, marketplace inventory or third-party source migration
is claimed in this slice. The downloaded browser is a third-party runtime,
not a claim of a PBLang-native browser engine.


## Browser images and polyglot migration

The screenshot idea now returns a real MCP image, using the existing PBLang PNG
validator and explicit viewport capture. Image workers retire automatically to
release validation memory. Six browser OS modules moved from standalone Python
source into PBLang polyglot blocks, with byte-identical generated runtime
artifacts. This reuses our own functionality rather than copying foreign project
code. The broader foreign-source conversion and live navigation/actions remain
open. See [BROWSER_IMAGES.md](BROWSER_IMAGES.md). No additional disk inventory or
marketplace scan was performed in this slice.


## 2026-09-18: explicit neural training step

The earlier neural-training idea now has an original PBLang mini-batch SGD
implementation for one dense layer, with linear/ReLU/sigmoid activation and
half mean squared loss. It is exposed as `neural_dense_train_step` and returns
new parameters without mutating inputs, persisting a model or collecting data.
Forty-eight finite-difference reference cases, protocol checks and malformed
input/budget tests support this specific capability. See
[NEURAL_TRAINING.md](NEURAL_TRAINING.md). This is not full neural-framework,
LSTM, automatic dataset intake or GPU/NPU parity. No new disk scan, marketplace
inventory, third-party source execution or model training on user content was
performed. The supplied numerical fixtures are synthetic.
