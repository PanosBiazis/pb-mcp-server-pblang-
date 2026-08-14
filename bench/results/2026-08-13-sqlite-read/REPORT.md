# SQLite Read Contract Benchmark

Date: 2026-08-13

## Scope

This benchmark measures the complete bounded PBLang SQLite read path. Every
sample includes a descriptor-confined stable source snapshot, private worker
startup, inherited directory-capability adoption, query-only SQLite setup,
unlink-before-query, bounded output, and process-group cleanup. It does not
represent in-process SQLite engine throughput.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- Memory: 15 GiB RAM, 15 GiB swap
- PBLang SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Samples: 1 warm-up and 7 retained iterations per operation

## Results

| Operation | Median | p95 | Min | Max | CV | Stability |
|---|---:|---:|---:|---:|---:|---|
| Query 100 rows | 320.999 ms | 325.412 ms | 319.756 ms | 325.927 ms | 0.689% | excellent |
| Schema | 320.991 ms | 327.975 ms | 319.396 ms | 328.265 ms | 1.082% | excellent |

Correctness gates passed: exactly 100 rows, explicit truncation, query-only
mode, and process isolation. The earlier local run before inherited-directory
adoption measured 296.078 ms query median and 298.625 ms schema median. The
new security postcondition therefore adds about 25 ms per isolated invocation;
future optimization should retain the descriptor and cleanup guarantees.

## Reproduce

```sh
cd products/pb-mcp-server
../pblang/target/release/pblang run \
  bench/sqlite_read_contract_bench.sapp --allow-all
```
