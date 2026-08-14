# PBLang image pipeline benchmark

Date: 2026-08-13

## Scope

This is a bounded warm microbenchmark of the PBLang-native RGBA transform and
PNG codec paths. The 16x16 fixture has 256 pixels. Each sample executes three
validated operations and every timed result is checked for correct dimensions.
No shell, ImageMagick, ffmpeg, filesystem I/O, MCP transport, or external
process is included.

## Results

| Lane | Median | p95 | Stability |
|---|---:|---:|---|
| RGBA transform | 3.0225 ms/operation | 3.1293 ms/operation | excellent, 1.57% CV |
| PNG encode/decode | 27.8309 ms/round trip | 28.2688 ms/round trip | excellent, 1.10% CV |

The complete machine-readable sample is in `result.json`. Seven samples were
retained after one warm-up.

## Reproduction

```sh
../pblang/target/release/pblang run bench/image_pipeline_bench.sapp --allow-all
```

The focused semantic release lane also passed the complete image-tool contract:
10 transformed/analyzed MCP tools, strict schemas, default-deny read/write/codec
capabilities, race-resistant snapshots, atomic publication, PNG-native paths,
and the fixed byte-stream JPEG codec boundary.

## Limits and rejected measurement

An initial 64x64 tree-interpreter benchmark was stopped after exceeding 628 MiB
RSS and one minute. It was rejected rather than reported as a successful
production workload. The retained 16x16 result is useful for deterministic
regression tracking only; it does not establish production image throughput.
The immutable nested-array pixel representation and interpreter allocation
path remain measured optimization targets before larger images can be claimed
efficient.

Native transformations currently use nearest-neighbor sampling. Inputs are
bounded to 4 MiB, dimensions to 4096x4096, and decoded images to 4,194,304
pixels. Optional non-PNG decoding/encoding uses only fixed ImageMagick binaries,
fixed arguments, byte-stream I/O, process groups, and explicit resource limits
under a separate private capability on supported Linux hosts.
