# PBLang integrity benchmark

Date: 2026-08-13

## Scope

The fixture contains 16 deterministic binary files of 1,024 bytes each. The
benchmark separates descriptor-confined snapshots, pure PBLang binary SHA-256,
complete manifest generation, and exact manifest verification. Every timed
sample validates its result. There is no subprocess or network request.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- PBLang executable SHA-256:
  `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- PBLang executable size: 33,226,888 bytes
- Warm-up: one call per stage
- Samples: 7 per stage

## Results

| Stage | Median | p95 | CV |
|---|---:|---:|---:|
| Descriptor snapshots, 16 x 1 KiB | 1.341 ms | 1.551 ms | 7.37% |
| Pure PBLang binary SHA-256, 16 x 1 KiB | 194.538 ms | 195.154 ms | 0.21% |
| Complete manifest generation | 202.271 ms | 202.901 ms | 0.26% |
| Exact manifest verification | 205.639 ms | 206.420 ms | 0.31% |

The stage evidence identifies binary SHA-256 as the dominant cost. Descriptor
snapshotting accounts for less than 1% of complete generation median, while the
portable hash accounts for more than 96%. The current host builtin `sha256()`
accepts UTF-8 strings only; encoding bytes as text or base64 would change the
standard file digest. The implementation therefore keeps the correct portable
PBLang algorithm. A future optimization must preserve exact raw-byte semantics,
for example through a verified PBLang byte-array intrinsic or generated C99
worker with parity tests.

## Reproduce

```sh
PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/integrity_contract_bench.sapp --allow-all
```
