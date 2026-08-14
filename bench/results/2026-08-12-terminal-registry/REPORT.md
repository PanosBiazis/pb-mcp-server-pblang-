# Trusted terminal registry benchmark

Date: 2026-08-12

This slice migrated the terminal, GitHub, GitLab and Ollama inventory tools
from plan/blanket-blocked behavior to bounded PBLang implementations. The
tools are complete but private: public MCP discovery remains disabled and live
execution requires an explicit enable flag plus an exact program allowlist.

## Correctness and security contracts

- Literal argv is passed without a shell.
- Executable and cwd are inherited through held descriptors.
- Optional text or binary-file stdin is limited to 512 KiB.
- stdout and stderr are separate and bounded.
- timeout completion verifies termination of the private process group.
- public-profile execution and missing allowlists fail closed.

## Functional registry results

The benchmark used `bench/functional_registry_bench.sapp` with the current
PBLang release executable. The registry contains 556 generated tools:

| State | Count |
|---|---:|
| complete | 110 |
| plan-only | 133 |
| blocked | 13 |
| missing | 300 |

`production_ready` remains `false`; this slice does not hide the remaining
unimplemented catalog surface.

These counts are the terminal-slice snapshot. The later privacy-scoped system
probe slice raises the current complete count to 116 and lowers blocked to 7;
see `../2026-08-12-system-probes/REPORT.md`.

| Stage | Iterations | Median | p95 |
|---|---:|---:|---:|
| cached classify | 2500 | 0.000732 ms | 0.000732 ms |
| argument validation | 2500 | 0.007813 ms | 0.008789 ms |
| catalog status | 25 | 0.015381 ms | 0.024561 ms |
| first MCP tools page | 25 | 0.260254 ms | 0.318457 ms |
| MCP `text_stats` call | 250 | 0.217773 ms | 0.235645 ms |

The first catalog-status sample was a cold outlier, so its average and CV are
not representative of the warm path. Medians and percentiles are reported
instead of using the outlier to claim a regression.

Strict entry security scans report zero findings for both changed production
modules. A dependency-wide scan resolves the complete eight-module terminal
graph and reports zero findings, but the linked taint phase reaches its bounded
200,005 AST-step limit. It remains fail-closed and is not counted as a complete
whole-program audit.

## Reproduction

```sh
../pblang/target/release/pblang run bench/functional_registry_bench.sapp --allow-all
../pblang/target/release/pblang test tests/semantics --filter pb_mcp_terminal_contract --allow-all --quiet --jobs 1
../pblang/target/release/pblang test tests/semantics --filter pb_mcp_functional_registry --allow-all --quiet --jobs 1
```
