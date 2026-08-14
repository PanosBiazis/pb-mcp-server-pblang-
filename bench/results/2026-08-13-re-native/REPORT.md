# Native PBLang Reverse-Engineering Benchmark

Date: 2026-08-13

## Environment

- OS: Linux 7.0.0-28-generic x86_64
- CPU: Intel Core i7-1195G7, 4 cores / 8 threads
- Runtime: `products/pblang/target/release/pblang`
- Runtime SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`
- Implementation language: PBLang

## Commands

```sh
PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_binary_contract_bench.sapp --allow-all

PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_content_contract_bench.sapp --allow-all

PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 PB_RE_WRITE_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_carve_contract_bench.sapp --allow-all

PB_NETWORK_PROFILE=local PB_RE_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run bench/re_struct_contract_bench.sapp --allow-all
```

## Results

| Lane | Input | Iterations | Median | p95 | CV | Stability |
|---|---:|---:|---:|---:|---:|---|
| Random-access hexdump | 4 KiB at offset 900,000 in 1 MiB | 11 | 10.0283 ms | 10.3474 ms | 1.94% | excellent |
| Byte entropy | 256 KiB, 64 blocks | 7 | 106.9116 ms | 112.4611 ms | 2.95% | excellent |
| KMP overlapping pattern | 64 KiB, 64-byte needle | 3 | 48.3452 ms | 48.5151 ms | 0.22% | excellent |
| Binary diff, no hash | two 64 KiB files | 5 | 16.3916 ms | 25.4913 ms | 21.72% | unstable |
| Carve preview | 64 KiB at offset 900,000 in 1 MiB | 7 | 1.6602 ms | 1.7400 ms | 2.40% | excellent |
| Carve atomic publication | 64 KiB at offset 500,000 in 1 MiB | 7 | 33.1272 ms | 35.1021 ms | 2.82% | excellent |
| Structure decode | 128 fields / 512 bytes | 11 | 7.7888 ms | 8.2399 ms | 3.25% | excellent |

All successful lanes verified their expected output during every timed sample.
The hexdump did not load the 900,000-byte skipped prefix. Pattern search counted
all 65,473 overlapping matches while publishing eight bounded results. The
structure lane decoded and validated every integer and raw-byte field.

## Rejected Variants

- A single-pass entropy implementation with mutable overall/block count arrays
  measured `139.2688 ms` median, `30.27%` slower than the retained baseline.
- Implicit pure-PBLang SHA-256 for both 64 KiB diff inputs measured about
  `1,614.17 ms` median. Hashing is now explicit with `include_hash=true`; exact
  byte comparison remains the default.
- The original 1 MiB, five-iteration adversarial content benchmark was stopped
  after 90 seconds. It was oversized for a routine thermal-safe gate and no
  result from the interrupted run is reported as benchmark evidence.

## Scope

These are local warm in-process measurements. They do not measure MCP transport,
remote filesystems, cold compiler startup, or non-Linux directory-handle
backends. The unstable diff distribution must be rerun under controlled host
load before setting a regression threshold.
