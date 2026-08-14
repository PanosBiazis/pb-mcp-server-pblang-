# PBLang PB MCP log-tool verification

Date: 2026-08-13  
Host: Linux 7.0.0-28-generic, x86-64  
CPU: Intel Core i7-1195G7, 4 cores / 8 threads  
Compiler SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`

## Scope

This slice replaced ten incomplete log routes with bounded native-PBLang
implementations. File reads use one descriptor-held no-follow snapshot. Public
MCP dispatch remains fail-closed; trusted direct routing requires explicit
capabilities. Exports are confined, bounded, escaped, and no-replace by default.

## Verification

- `pb_mcp_log_contract_test.sapp`: pass.
- `pb_mcp_functional_registry_test.sapp`: pass.
- `pb_mcp_port_test.sapp`: pass.
- `pb_mcp_parity_manifest_contract_test.sapp`: pass.
- Parity after publication: 270 complete, 145 missing, 120 plan-only, 21
  blocked; 286 remain out of 556 generated Rust-reference tools.

## Warm benchmark

Fixture: 3,000 deterministic lines, including 300 error lines. Seven measured
samples after one warm-up; each sample includes a fresh descriptor-held file
snapshot and starts no external process.

| Workload | Baseline median | Optimized median | Speedup | Optimized p95 |
|---|---:|---:|---:|---:|
| Level summary | 732.6846 ms | 91.9048 ms | 7.97x | 94.0397 ms |
| Regex search | 85.9373 ms | 60.3726 ms | 1.42x | 61.0596 ms |
| Error clustering | 757.3979 ms | 113.5618 ms | 6.67x | 114.7885 ms |

All optimized distributions were rated `excellent` by
`stdlib:benchmark.sapp`. The main optimization replaced four regular-expression
level probes per line with one bounded ASCII token scan while preserving level
priority and word-boundary behavior.

## Boundaries

This benchmark is not a cold-start, concurrent-writer, filesystem-cache, or
cross-language comparison. `private_mode_verified` remains false on the current
exFAT workspace because Unix ownership/mode guarantees cannot be established;
path confinement and no-replace namespace admission remain enforced.
