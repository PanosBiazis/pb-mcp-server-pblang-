# SQLite Mutation Contract Benchmark

Date: 2026-08-13

## Scope

The benchmark measures one safe parameterized insert from initial read through
verified publication. Every sample includes a descriptor-confined stable input
snapshot, process-isolated transaction, expected-digest precondition, second
conflict snapshot, atomic replacement, and post-publication digest check.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- Memory: 15 GiB RAM, 15 GiB swap
- PBLang SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Samples: 1 warm-up and 7 retained iterations

## Results

| Operation | Median | p95 | Min | Max | CV | Stability |
|---|---:|---:|---:|---:|---:|---|
| Isolated atomic insert | 1,314.417 ms | 1,329.780 ms | 1,297.974 ms | 1,333.294 ms | 0.800% | excellent |

The correctness gate ended with exactly nine rows after one warm-up and seven
measured commits. Transaction commit, optimistic concurrency, and atomic
publication assertions all passed. The latency is not a competitive SQLite
throughput result; process startup and four full bounded snapshots dominate and
are the next measured optimization target.

## Reproduce

```sh
cd products/pb-mcp-server
PB_NETWORK_PROFILE=local PB_DB_WRITE_ENABLE=1 \
  ../pblang/target/release/pblang run \
  bench/sqlite_exec_contract_bench.sapp --allow-all
```
