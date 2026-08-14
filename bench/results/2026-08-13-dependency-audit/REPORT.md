# PBLang dependency-audit benchmark

Date: 2026-08-13

## Scope

One warm in-process call discovers and reads one descriptor-confined Cargo
manifest and lockfile, parses 50 deterministic components, applies the native
dependency policy, and matches the components against an explicit empty,
versioned advisory snapshot. Each sample repeats the filesystem snapshot and
parsing work. No subprocess, package manager, network service, or external
advisory database is involved.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- PBLang executable SHA-256:
  `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- PBLang executable size: 33,226,888 bytes
- Warm-up: 1 call
- Samples: 7

## Result

| Workload | Median | p95 | Min | Max | CV |
|---|---:|---:|---:|---:|---:|
| 50-component Cargo policy + snapshot audit | 4.277 ms | 5.089 ms | 3.615 ms | 5.282 ms | 13.09% |

All samples passed the correctness checks: 50 unique components, two scanned
files, no policy finding, no advisory match, and a complete clean verdict tied
to the named snapshot.

The distribution is marked noisy because its coefficient of variation exceeds
10%. Treat this as a local regression baseline. It is not an online RustSec/npm/
PyPI comparison and cannot support a claim that no known vulnerabilities exist
outside the supplied snapshot.

## Reproduce

```sh
PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/dependency_audit_contract_bench.sapp --allow-all
```
