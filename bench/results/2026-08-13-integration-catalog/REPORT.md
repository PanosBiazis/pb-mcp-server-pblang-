# Integration Catalog Benchmark

Date: 2026-08-13

## Scope

This benchmark measures the deterministic GitKraken hosted-tool catalog,
redirect lookup, and AI integration guide. These operations perform no
filesystem access, subprocess execution, network request, authentication, or
external-product action. The separate AI stack probe is intentionally excluded
because its live mode measures external executable startup rather than catalog
construction.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- PBLang SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Warm-up: 20 iterations
- Retained samples: 200 per operation

## Results

| Operation | Median | p95 | p99 | Max |
|---|---:|---:|---:|---:|
| GitKraken 11-entry catalog | 0.0112 ms | 0.0183 ms | 0.0247 ms | 0.0313 ms |
| Known hosted-tool redirect | 0.0404 ms | 0.0489 ms | 0.0621 ms | 0.1511 ms |
| AI integration guide | 0.0054 ms | 0.0071 ms | 0.0113 ms | 0.0967 ms |

Relative CV is high because these operations are below the timer's reliable
sub-millisecond range. The correctness gate verified deterministic output and
zero external effects. These values are regression observations, not claims
about hosted Git or model-provider latency.

## Reproduce

```sh
cd products/pb-mcp-server
../pblang/target/release/pblang run \
  bench/integration_catalog_bench.sapp --allow-all
```
