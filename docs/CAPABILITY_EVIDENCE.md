# Capability evidence, not a single tool total

This snapshot distinguishes declarations, discovery, routing and actual execution.
The source basis is `5c941be5d1dfd2f6c42329d3263c81812b7ecfc7`
(2026-10-08). Full-catalogue source files are unchanged by offline 0.17.0.

| Scope / IDs | Status | Evidence and limitation |
|---|---|---|
| Generated reference catalogue | 556 distinct names | Static source inventory and registry declarations; historical parity evidence does not replay every tool today |
| Full catalogue | 715 distinct names | Assembly in `src/catalog.sapp`; all occur in declared implementation names, which does not prove runtime success |
| Declared implementation union | 724 names | Includes nine outside the catalogue; aliases and metadata names prevent treating this as a semantic capability total |
| Dispatcher | 70 callbacks | One callback can dispatch many names; not a tool count |
| `pblang_machine_code_plan`, `pblang_execution_plan` | Plan-only | Explicit `src/runtime_status_contract.sapp` classification; no execution-completion claim |
| `documentation_fetch` | External adapter boundary | PBLang facade delegates HTTPS to a Python adapter; declaration is not end-to-end native proof |
| Offline baseline 0.16.0 | 68 descriptors / 74 payload files | Accepted content-addressed profile; 647 catalogue names outside it are not thereby unimplemented |
| Offline candidate 0.17.0 | 70 descriptors / 75 payload files | Exact old-68 descriptor equality; separately qualified package, not automatic client activation |
| `summarize_top_terms`, `summarize_identifier_frequency` | Qualified bounded offline routes | Native full/offline parity and 109 real guarded calls: 41 positive, 68 negative; independent lexical oracle, source hidden, private-token/error tests |
| Three existing line-analysis routes | Regression exercised | 129 real guarded calls on candidate; not a replay of all 70 descriptors |
| Full public/authenticated discovery | Unverified current total | Depends on principal, platform and policy; old README counts are not current evidence |
| All working tools / all end-to-end PBLang tools | Unknown | No complete runtime/adapter matrix was run in this cycle; no 1000+ claim |

The qualified candidate's manifest SHA-256 is
`219588343da33a22d3f7c300f5951365931c2d55e9bed60466c54eff48c3c503`.
Its frequency contract is documented in [OFFLINE_FREQUENCY.md](OFFLINE_FREQUENCY.md).
Tests are `tests/semantics/pb_mcp_offline_frequency_test.sapp` and
`OfflineFrequencyTests` / `OfflineLineAnalysisTests` in
`tests/transport/test_offline_release.sapp`. Counts identify the bounded tests
performed; they do not establish GUI reload or another platform's containment.

A future machine-readable per-tool evidence table should retain source revision,
platform/principal, status, evidence date and hashes; reject duplicate IDs; keep
missing evidence unverified; and group explicit aliases without inventing semantic
equivalence. This document incorporates the evidence-table idea as a concise
snapshot. It does not implement that future generator or claim exhaustive per-ID
execution coverage. No external or corporate source content is embedded here.
