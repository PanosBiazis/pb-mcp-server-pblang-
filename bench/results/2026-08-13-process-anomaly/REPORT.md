# Process Anomaly Correctness And Performance

Date: 2026-08-13

## Implemented slice

`protect_process_anomaly` is now a complete private PBLang-native Linux tool.
It executes one held `ps` image through a bounded process group with literal
arguments, no shell, no inherited environment, a 15-second maximum timeout,
bounded output, and a fixed 64 MiB address-space limit.

The returned contract deliberately excludes command lines, environments, raw
command output, and full executable paths. It retains only PID, PPID, UID,
process basename, resource counters, and an executable-location category.
Zombie, ephemeral/deleted executable, CPU, and memory findings are explicitly
heuristic and set `malware_confirmed=false`.

Two bounded `/proc` inventories surround the `ps` snapshot. A PID present in
both inventories but absent from `ps` is reported only as a visibility-mismatch
candidate. The tool sets `hidden_processes_confirmed=0`; this observation is
not proof of a hidden process or rootkit.

## Verification

- Pure parser and privacy contract: pass.
- PPID zero and executable paths containing spaces: pass.
- Stable/transient double-`/proc` visibility rules: pass.
- Default-deny capability contract: pass.
- Live host adapter: pass in 7.95 s, 61,020 KiB peak RSS.
- Registry, catalog, and parity regression contracts: pass.
- Functional parity: 296 complete, 260 remaining out of 556 reference tools.
- No Rust source was added.

The live contract is opt-in through `PB_MCP_PROCESS_LIVE=1`. Cold module and
catalog initialization dominate its process time; the benchmark below isolates
the in-process parser and policy hot path.

## Benchmark

Fixture: 1,000 deterministic process rows, including paths with spaces and
zombie, ephemeral/deleted executable, CPU, and memory conditions. One warm-up
and seven measured parser samples; no subprocess was started.

| Metric | Result |
|---|---:|
| Median | 42.188 ms |
| p95 | 42.351 ms |
| Minimum | 41.924 ms |
| Maximum | 42.360 ms |
| CV | 0.32% |
| Outliers | 0 |

The harness classified the sample set as excellent. This is a deterministic
parser regression baseline, not a process-launch or cross-language benchmark.

## Reproduce

```sh
../pblang/target/release/pblang bench/process_anomaly_parser_bench.sapp

PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 \
  PB_MCP_PROCESS_LIVE=1 \
  ../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_process_anomaly_contract_test.sapp --allow-all
```
