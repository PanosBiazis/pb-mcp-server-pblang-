# Network Anomaly Correctness And Performance

Date: 2026-08-13

## Implemented slice

`protect_network_anomaly` is now a complete private PBLang-native Linux socket
policy audit. It holds the current process network namespace through
`/proc/<libc-getpid>/net`, avoiding the `/proc/self` magic symlink, and snapshots
`tcp`, `tcp6`, `udp`, and `udp6` with hard per-file byte limits. No external
program or shell is used.

The parser distinguishes TCP listeners, established connections, UDP binds,
and other states. Results contain protocol, family, local/remote port, and
coarse address scope only. Raw local/remote addresses, inode ownership, and
process identity are omitted.

Unlike the Rust reference, a high remote port alone is not classified as C2.
Findings are limited to wildcard exposure review and violations of explicit
caller-supplied expected-listener or denied-remote-port policies. Every finding
is heuristic and `malicious_connections_confirmed=0`.

## Verification

- IPv4/IPv6 procfs endian and scope decoding: pass.
- TCP listener/established and UDP bind semantics: pass.
- Explicit listener/remote-port policy and high-port false-positive test: pass.
- Address/process/raw-table redaction: pass.
- Default-deny capability contract: pass.
- PBLang `linux_dirfs` non-seekable bounded stream contract: pass.
- Live four-table host lane: pass in 8.20 s, 61,832 KiB peak RSS.
- No Rust source was added.

## Benchmark

Fixture: 1,000 deterministic TCP procfs rows with ten expected wildcard
listeners. One warm-up and seven in-process parser samples.

| Metric | Result |
|---|---:|
| Median | 45.877 ms |
| p95 | 47.871 ms |
| Minimum | 45.131 ms |
| Maximum | 48.264 ms |
| CV | 2.17% |
| Outliers | 1 |

This is a parser/policy regression benchmark. It excludes cold module loading
and live procfs reads.

## Reproduce

```sh
../pblang/target/release/pblang bench/network_anomaly_parser_bench.sapp

PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 PB_MCP_NETWORK_LIVE=1 \
  ../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_network_anomaly_contract_test.sapp --allow-all
```
