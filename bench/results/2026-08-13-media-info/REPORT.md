# Native Media Inspection Benchmark

Date: 2026-08-13  
Runtime SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`  
Host: Linux 7.0.0-28-generic, x86-64, Intel Core i7-1195G7, 8 logical CPUs,
15 GiB RAM.

Command:

```sh
../pblang/target/release/pblang run bench/media_info_contract_bench.sapp --allow-all
```

Each of 20 measured samples performs 100 descriptor-held reads and native
PBLang metadata parses after two warmup batches. The operation includes the
component-no-follow path walk, bounded memfd snapshot, magic detection and
metadata result construction. It launches no external process.

| Workload | Median/op | p95/op | CV | Stability |
|---|---:|---:|---:|---|
| PNG info, 24-byte fixture | 107.6 us | 118.4 us | 4.62% | excellent |
| WAV info, 44-byte fixture | 119.5 us | 131.0 us | 5.45% | stable |

The correctness gate checks PNG dimensions and WAV channels, sample rate and
duration on every batch. These are warm implementation-regression measurements,
not cold-start results and not a comparison with `ffprobe`, ImageMagick or deep
codec decoding. Files larger than 1 MiB use a bounded prefix and report the
same-inode source size plus `prefix_truncated=true`.
