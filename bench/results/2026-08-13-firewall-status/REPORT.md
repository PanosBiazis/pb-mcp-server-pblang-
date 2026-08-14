# Firewall Status Correctness And Performance

Date: 2026-08-13

## Implemented slice

`protect_firewall_status` is now a complete PBLang-native orchestration tool.
It independently probes nftables, iptables-save and UFW through held executable
descriptors, literal argv, private bounded process groups, a 15-second maximum
per probe, bounded output and a fixed 64 MiB address-space limit. No shell or
inherited environment is used.

Unlike the Rust reference, the implementation checks every exit code, does not
prefer iptables merely because its binary exists, and never treats permission
denial as an inactive or empty firewall. Raw privileged rules are omitted by
default. Extracted ports are explicitly named `firewall-policy-allowed` and
carry `listening_socket_verified=false`.

## Verification

- Pure nftables, iptables-save and UFW parser contract: pass.
- Default-deny capability contract: pass.
- Live host adapter lane: pass in 7.67 s, 60,144 KiB peak RSS.
- The host has nftables, iptables-save and UFW installed; all three denied
  unprivileged inspection. The tool correctly returned `permission-denied`,
  `ok=false`, `complete=false`, and no raw output.
- Functional registry and catalog metadata are private and schema-bounded.
- No Rust source was added.

The live lane is opt-in through `PB_MCP_FIREWALL_LIVE=1`; the normal semantic
contract is pure and deterministic, avoiding repeated slow privileged probes.
On this checkout, both fast and live contract processes took approximately
7.8 seconds because cold import/catalog initialization dominates the process.
The 22.792 ms in-process parser median below isolates the implemented hot path;
the cold PBLang module-loader path remains a separate suite-wide bottleneck.

## Benchmark

Fixture: 1,000 deterministic nftables allow rules, 500 unique ports, one
warm-up, seven measured pure parser samples.

| Metric | Result |
|---|---:|
| Median | 22.792 ms |
| p95 | 23.752 ms |
| Minimum | 22.445 ms |
| Maximum | 23.882 ms |
| CV | 2.12% |
| Outliers | 0 |

The harness classified the sample set as excellent. This is a parser regression
baseline, not a firewall-command or cross-language benchmark.

## Reproduce

```sh
../pblang/target/release/pblang bench/firewall_parser_bench.sapp
```
