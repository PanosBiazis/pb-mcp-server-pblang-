# Native PBLang Wake-on-LAN Report

Date: 2026-08-13

## Scope

This slice replaces the plan-only external `wakeonlan` command with a
PBLang-native packet builder and connected UDP sender. It adds no Rust code and
does not discover, probe, or wake a real device during automated verification.

## Correctness and security

- Exact MAC syntax: six two-digit hexadecimal octets separated by `:` or `-`.
- Canonical packet: six `0xff` bytes followed by the MAC repeated sixteen
  times, totaling 102 bytes.
- One explicit destination, one datagram, no retry and no guessed fallback.
- MCP targets are limited to private, link-local, or limited-broadcast IPv4
  literals. Loopback is accepted only under `PB_PROJECT_TEST_ENABLE`.
- The effect requires a trusted profile and `PB_NET_WAKE_ENABLE`.
- Sockets are nonblocking and close-on-exec; no shell or external WOL program
  is used.

## Verification

- `native_udp_contract_test.sapp`: pass.
- `wake_on_lan_contract_test.sapp`: pass.
- `pb_mcp_net_wake_contract_test.sapp`: pass, including a real binary loopback
  datagram, schema aliases, malformed inputs, non-local denial, capability
  denial, and public-profile denial.
- Focused release matrix: 1/1 pass in 6,569.220 ms; peak group RSS 111,796 KiB.
- No live LAN broadcast was emitted by the tests.

## Benchmark

Fifteen measured samples after two warmups, each constructing and validating
256 packets:

| Metric | Result |
|---|---:|
| Median per 256 packets | 10.374 ms |
| p95 per 256 packets | 11.272 ms |
| Median per packet | 40.524 us |
| Bytes per packet | 102 |

This is a deterministic packet-construction benchmark, not a claim about LAN
wake latency. Network I/O is verified separately by the semantic contract.

## Parity after publication

The canonical manifest reports 524 complete, 32 plan-only, 0 blocked and 0
missing tools out of 556, or 94.2446043165% measured completion.
