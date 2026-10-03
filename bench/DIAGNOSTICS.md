# Diagnostic comparison allocations (offline 0.11.1)

The public diagnostics contract is unchanged. Both complete snapshots are validated before classification. Unchanged records no longer allocate temporary changed-field arrays; changed records build only the returned ordered array. Caller-owned maps never escape through result records.

The baseline is main `81a4a965`. Run `PB_DIAGNOSTICS_CASE=small|unchanged|mixed|changed pblang run bench/agent_diagnostics.sapp --allow-all` from the product checkout, one case value at a time. For before/after use identical pinned runtime/dependencies and the benchmark on each source version. Build fixtures before timing, warm each process three times, and alternate baseline/candidate order for nine samples. The committed JSON contains all samples and the rejected first variant. CPU and peak RSS include process initialization; allocation deltas and elapsed time cover the comparison loop.

| Workload | CPU median before → after (s) | Peak RSS median before → after (KiB) | Array allocations before → after |
|---|---:|---:|---:|
| small | 0.13 → 0.13 | 10620 → 10364 | 3700 → 2100 |
| unchanged | 2.01 → 1.87 | 14984 → 14496 | 41060 → 20580 |
| mixed | 2.09 → 1.93 | 17812 → 17316 | 41060 → 25700 |
| changed | 2.25 → 2.10 | 20172 → 19360 | 41060 → 30820 |

The repeated unchanged workload removes 20,480 temporary arrays (512 rows ×20 comparisons ×2 arrays), not that many live objects. All-changed removes10,240 arrays. Counts include unchanged validation/output overhead. These measurements do not establish general RAM savings, universal acceleration, or an improvement in desktop Live View. The laptop was shared with other work; a heavy-test lock serialized the controlled runs but did not isolate the OS. Nine samples provide limited tail evidence, and wall-clock time is not monotonic. See every median/p95 and individual sample in [the measurement record](results/diagnostics-0.11.1.json).

Correctness coverage includes every subset of changed fields, reversed maximum unchanged snapshots, invalid/duplicate final rows in either snapshot, detached results and subsequent recovery. No validation bounds, authorization rules or network/file capabilities changed.
