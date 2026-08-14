# PBLang MCP interoperability benchmark

Date: 2026-08-14

## Scope

This benchmark measures two PBLang-native, deterministic interoperability
operations over 256 synthetic MCP tool descriptors:

- catalog diff with one changed and one added descriptor;
- bounded top-10 tool ranking for a three-term query.

It performs no subprocess, filesystem, network, model, or foreign-language
operation. Five warm-up iterations precede 31 measured samples. Results are
reported as median and p95 wall-clock latency on this host.

## Command

```sh
../pblang/target/release/pblang run \
  bench/mcp_interop_bench.sapp --allow-all
```

## Results

| Operation | Median | p95 |
|---|---:|---:|
| Catalog diff, 256 tools | 3.6840 ms | 4.0553 ms |
| Tool rank, 256 tools, top 10 | 2.5792 ms | 2.6495 ms |

The initial ranking implementation sorted all 256 candidates and measured
21.9517 ms median. Replacing it with a stable bounded top-k insertion reduced
the measured median to 2.5792 ms, an 8.51x speedup and an 88.25% latency
reduction for this workload.

## Interpretation

The benchmark verifies the local algorithmic path only. It does not measure
remote server discovery, transport latency, JSON parsing from the wire, model
selection, or host effects. Correctness, strict input bounds, fail-closed
schemas, and discovery integration are covered by
`tests/semantics/pb_mcp_interop_contract_test.sapp` and
`tests/semantics/pb_mcp_protocol_test.sapp`.
