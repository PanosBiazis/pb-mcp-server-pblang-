# Capability evidence, not a single tool total

This snapshot distinguishes declarations, discovery, routing and actual execution.
The source basis is `fbb9d1f53a6efc1a4dfaf1924c700579c5cbc884`
(2026-10-08). Catalogue and declaration inventories are unchanged by offline 0.18.0; the shared JSON shape implementation fixes real dot-key collisions.

| Scope / IDs | Status | Evidence and limitation |
|---|---|---|
| Generated reference catalogue | 556 distinct names | Static source inventory and registry declarations; historical parity evidence does not replay every tool today |
| Full catalogue | 715 distinct names | Assembly in `src/catalog.sapp`; all occur in declared implementation names, which does not prove runtime success |
| Declared implementation union | 724 names | Includes nine outside the catalogue; aliases and metadata names prevent treating this as a semantic capability total |
| Dispatcher | 70 callbacks | One callback can dispatch many names; not a tool count |
| `pblang_machine_code_plan`, `pblang_execution_plan` | Plan-only | Explicit `src/runtime_status_contract.sapp` classification; no execution-completion claim |
| `documentation_fetch` | External adapter boundary | PBLang facade delegates HTTPS to a Python adapter; declaration is not end-to-end native proof |
| Offline baseline 0.17.0 | 70 descriptors / 75 payload files | Accepted content-addressed profile; catalogue names outside it are not thereby unimplemented |
| Offline candidate 0.18.0 | 72 descriptors / 76 payload files | Exact old-70 descriptor equality; separately qualified package, not automatic client activation |
| `summarize_json_structure`, `summarize_delimited_header` | Qualified bounded offline routes | Native full/offline parity and 134 real guarded calls: 65 positive, 69 negative; independent shape/header oracles, source hidden, private-key/error tests |
| Shared JSON shape omission marker | Correctness fix | Failing-before/passing-after regression plus four collision cases; genuine dot keys survive even when synthetic marker collides |
| Existing term/identifier frequencies | Regression exercised | 109 real guarded calls on candidate; not a replay of all 72 descriptors |
| Full public/authenticated discovery | Unverified current total | Depends on principal, platform and policy; old README counts are not current evidence |
| All working tools / all end-to-end PBLang tools | Unknown | No complete runtime/adapter matrix was run in this cycle; no 1000+ claim |

The qualified candidate's manifest SHA-256 is
`f0e219bb87a8a2bb7dbcaf8039dc9d31bf8a5f639589110a27dbc38ee6edb2de`.
Its structure contracts are documented in [OFFLINE_STRUCTURE.md](OFFLINE_STRUCTURE.md).
Tests are `tests/semantics/pb_mcp_offline_structure_test.sapp` and
`OfflineStructureTests` / `OfflineFrequencyTests` in
`tests/transport/test_offline_release.sapp`. Counts identify the bounded tests
performed; they do not establish GUI reload or another platform's containment.

A future machine-readable per-tool evidence table should retain source revision,
platform/principal, status, evidence date and hashes; reject duplicate IDs; keep
missing evidence unverified; and group explicit aliases without inventing semantic
equivalence. This document incorporates the evidence-table idea as a concise
snapshot. It does not implement that future generator or claim exhaustive per-ID
execution coverage. No external or corporate source content is embedded here.
