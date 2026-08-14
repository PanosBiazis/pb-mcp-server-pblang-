# Rootkit Indicator Correctness And Performance

Date: 2026-08-13

## Implemented slice

`protect_rootkit_check` is a private PBLang-native bounded Linux indicator
audit. One descriptor-held filesystem-root walk checks a fixed legacy
indicator set and reads `etc/ld.so.preload` without following symlinks. A
double-`/proc` process visibility check is included, but PID-number gaps are
never treated as evidence.

Optional `rkhunter`, `chkrootkit`, and `unhide` adapters use held executable
descriptors, literal argv, empty inherited environments, process-group
cancellation, and bounded output. Their raw output is never returned. Scanner
lines and static indicators remain heuristic: the tool does not claim either
a clean system or confirmed compromise.

## Verification

- Parser, registry, catalog, schema, and false-positive contracts: pass.
- Default-deny capability contract: pass.
- PBLang `linux_dirfs` held-root regression: pass.
- Live static/preload/double-proc lane: pass in 8.61 s with 62,092 KiB peak RSS.
- External scanners were deliberately not run in the default live lane; they
  remain separately opt-in through `PB_PROTECT_SCAN_ENABLE=1`.
- No Rust source was added.

## Benchmark

Fixture: 1,000 deterministic preload lines, ten active entries, one warm-up,
and seven in-process samples.

| Metric | Result |
|---|---:|
| Median | 0.422 ms |
| p95 | 0.454 ms |
| Minimum | 0.417 ms |
| Maximum | 0.457 ms |
| CV | 3.43% |
| Outliers | 0 |

This measures only parser/accounting cost. Cold PBLang imports, procfs access,
and external scanner runtime are intentionally excluded.

## Reproduce

```sh
../pblang/target/release/pblang run bench/rootkit_indicator_parser_bench.sapp

PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 PB_MCP_ROOTKIT_LIVE=1 \
  ../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_rootkit_check_contract_test.sapp --allow-all
```
