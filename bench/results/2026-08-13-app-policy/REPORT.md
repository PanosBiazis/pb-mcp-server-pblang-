# App Policy Benchmark

Date: 2026-08-13

## Scope

This benchmark measures deterministic, bounded validation of 64 hook
declarations and a fail-closed permission decision. It performs no filesystem,
process, network, authentication, or external-product action.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- PBLang SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Hook warm-up: 20 iterations
- Retained samples: 200 hook validations and 500 permission evaluations

## Results

| Operation | Median | p95 | Max | Stability |
|---|---:|---:|---:|---|
| Validate 64 hooks | 1.0667 ms | 1.3759 ms | 1.8813 ms | noisy, 10.98% CV |
| Permission decision | 0.0239 ms | 0.0342 ms | 0.0608 ms | noisy, 15.84% CV |

Both lanes are below or near the timer's reliable range, so the primary gate is
correctness: eight risky hooks were detected, strict schemas rejected malformed
input, the public-safe execution decision failed closed, and no external effect
occurred. These figures are regression observations, not cross-language claims.

## Reproduce

```sh
cd products/pb-mcp-server
../pblang/target/release/pblang run bench/app_policy_bench.sapp
```
