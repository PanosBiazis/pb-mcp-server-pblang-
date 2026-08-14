# App Plugin and Skill Benchmark

Date: 2026-08-13

## Scope

This benchmark measures deterministic matching across 128 local skill
manifests and capability summarization across 64 local plugin manifests. Both
operations are bounded and perform no filesystem, process, network,
authentication, plugin-loading, or external-product effect.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- PBLang SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Skill warm-up: 10 iterations
- Retained samples: 100 per operation

## Results

| Operation | Median | p95 | Max | Stability |
|---|---:|---:|---:|---|
| Match 128 skills | 2.8788 ms | 3.0072 ms | 3.5742 ms | excellent, 3.17% CV |
| Summarize 64 plugins | 1.0419 ms | 1.0899 ms | 2.3748 ms | noisy, 12.72% CV |

The correctness gate found all 16 security-review skills with score 2,
preserved deterministic order, summarized all 64 plugins, and confirmed that
neither operation reported or performed external effects. These values are
local regression measurements, not cross-language performance claims.

## Reproduce

```sh
cd products/pb-mcp-server
../pblang/target/release/pblang run bench/app_plugin_skill_bench.sapp --allow-all
```
