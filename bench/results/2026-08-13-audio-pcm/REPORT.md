# PBLang PCM audio benchmark

Date: 2026-08-13

## Scope and results

This warm microbenchmark measures the PBLang-native PCM16 core over an
800-frame, 8 kHz mono fixture. Each sample performs ten validated operations;
nine samples are retained after one warm-up.

| Lane | Median | p95 | Stability |
|---|---:|---:|---|
| segment + volume + reverse | 1.9706 ms/operation | 2.0776 ms/operation | excellent, 3.35% CV |
| waveform + silence analysis | 2.7298 ms/operation | 2.7604 ms/operation | excellent, 0.70% CV |
| WAV decode/encode round trip | 3.0329 ms/operation | 3.2708 ms/operation | excellent, 3.87% CV |

The raw result is in `result.json`.

## Reproduction and limits

```sh
../pblang/target/release/pblang run bench/audio_pcm_bench.sapp --allow-all
```

No filesystem, MCP, ffmpeg, shell, or external process is measured. This is a
regression benchmark, not a production-throughput or cross-language claim.
The current host does not have a fixed ffmpeg executable, so compressed codec
and video extraction paths were verified fail-closed rather than live-success.
Native WAV PCM16 transformations and analysis are fully exercised by the
dedicated product and stdlib contracts.
