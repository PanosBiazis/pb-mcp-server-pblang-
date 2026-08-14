# PBLang quantum tool benchmark

Date: 2026-08-13
Runtime: repository-local `../pblang/target/release/pblang`
Command: `pblang run bench/quantum_contract_bench.sapp --allow-all`
Warmup: 2 state-vector runs
Measured samples: 11 per workload

| Workload | Median | p95 | Result |
|---|---:|---:|---|
| 8-qubit state vector, 4 gates, 4096 deterministic shots | 3.187 ms | 3.364 ms | 256 states, 4 non-zero counts |
| Analytic Grover search, 1024 states | 0.030 ms | 0.044 ms | target 777 |
| Prime check/factor contract, n=999983 | 0.097 ms | 0.103 ms | bounded prime result |

This is a within-PBLang regression measurement, not a cross-language claim.
The state-vector lane was stable (`cv=3.91%`); sub-0.1 ms lanes are reported
but are too short for strong comparative conclusions.
