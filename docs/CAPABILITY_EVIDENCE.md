# Capability evidence, not a single tool total

Cycle23 source basis: `7fb8896e539dfed8bfa2e78569a4911f48ef5140` (2026-10-09).
Two genuinely new PBLang comparison tools are added. These totals describe separate
surfaces; they are not an exhaustive count of proven working capabilities.

| Scope | Observed count/status | Evidence and limits |
|---|---|---|
| Generated reference catalogue | 556.0 | Existing generated names unchanged |
| Full catalogue | 717.0 | Runtime source inventory; two new metadata entries, no aliases |
| Declared implementation names | 726.0 | Historical field native_handler_count reports the name union, not callback functions or successful execution |
| Router callbacks | 71 | One new shared comparison callback; callbacks can handle many names |
| Public full-MCP discovery | 427.0 | Fresh source inventory, pagination complete: True; principal/policy context matters |
| Authenticated full-MCP discovery | 753.0 | Synthetic catalog-auditor principal, no identity store, pagination complete: True; not deployed multi-user acceptance |
| Active offline baseline 0.18.0 | 72 descriptors /76 payloads | Owner makes no installed/config changes |
| Qualified workspace candidate 0.19.0 | 74 descriptors /77 payloads | Previous72 descriptors identical; source-hidden execution; root staging and activation still separate |
| data_compare_json / data_compare_numeric | 142 real guarded calls | 90 positive/52 negative; independent typed-path and numeric tolerance oracles, caps/privacy/recovery |
| Existing structural previews | 134 regression calls | Not an execution replay of all74 descriptors |
| New full-MCP routes | Real native parity and stdio tested | Registry/schema/router/read permission/privacy, separate from offline package tests |
| All working / all end-to-end PBLang tools | Unknown | No whole-catalogue execution/adapter matrix; no1000+ completion claim |

Workspace candidate manifest: `961d6e7f840b404e5bcf67071616ac6db5d9ef273c2161c0bcbf9730d37f92e3`.
Contracts: [DATA_COMPARISON.md](DATA_COMPARISON.md). New computation is PBLang;
existing Python guard/build/test boundaries remain. Numerical comparisons use
binary64, not exact decimal or semantic/statistical equivalence. JSON paths and
derived numeric errors may be private despite excluding original scalar values.

`data_diff_jsonl` already compares keyed records. New tools provide typed nested
paths and numeric tolerance, rather than renaming that existing functionality.
Plan-only runtime tools, aliases and external adapters remain distinct categories.
Current inventory does not prove GUI reload, deployed authentication, all-platform
containment or measured hardware efficiency. A complete per-ID runtime evidence
generator remains future work.
