# App Task Queue and Worktree Planning Benchmark

Date: 2026-08-13

## Scope

This benchmark measures deterministic topological planning of a 256-task DAG
and generation of an effect-free worktree session plan. The correctness gate
requires all tasks to be scheduled, stable level ordering, a confined branch
name, and zero filesystem, process, git, or network effects.

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- PBLang SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Task warm-up: 2 iterations
- Retained samples: 20 task plans and 200 worktree plans

## Results

| Operation | Median | p95 | Max | Stability |
|---|---:|---:|---:|---|
| Plan 256-task DAG | 4.4952 ms | 4.9491 ms | 5.0488 ms | excellent, 4.18% CV |
| Worktree session plan | 0.0684 ms | 0.0713 ms | 0.1189 ms | stable, 6.78% CV |

The first implementation delegated to the generic workflow planner and
measured `1068.5853 ms` median for the same DAG. Replacing the repeated
node/edge scans with bounded indegree and adjacency scheduling reduced median
latency by `99.58%`, a `237.71x` speedup. This is a local before/after
regression comparison, not a cross-language claim.

## Reproduce

```sh
cd products/pb-mcp-server
../pblang/target/release/pblang run bench/app_task_worktree_bench.sapp --allow-all
```
