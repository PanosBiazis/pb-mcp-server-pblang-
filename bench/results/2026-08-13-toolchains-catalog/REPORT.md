# Coding-Agent Toolchains Catalog Benchmark

Date: 2026-08-13

## Scope

This benchmark measures deterministic in-process catalog construction and
filtering. The implementation performs no installation detection, subprocess,
filesystem access, network request, authentication, or external-product action.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- PBLang SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Warm-up: 20 iterations
- Retained samples: 200 per operation

## Results

| Operation | Median | p95 | p99 | Max | CV |
|---|---:|---:|---:|---:|---:|
| Full 8-entry catalog | 0.0662 ms | 0.0703 ms | 0.1009 ms | 0.1326 ms | 11.05% |
| Filtered catalog | 0.0674 ms | 0.0928 ms | 0.2100 ms | 0.2305 ms | 30.10% |

The correctness gate verified deterministic results, exact MCP-server matching,
and zero effects. Relative variability is noisy at this sub-millisecond scale;
the absolute p95 values remained below 0.1 ms in this run.

## Reproduce

```sh
cd products/pb-mcp-server
../pblang/target/release/pblang run \
  bench/toolchains_catalog_bench.sapp --allow-all
```
