# Bounded packet-capture slice

Date: 2026-08-13

`net_packet_capture` now performs a real bounded Linux capture through fixed
system `tcpdump`, while PBLang owns interface/filter validation, capability and
confirmation policy, process/file/output ceilings, classic-PCAP parsing,
response minimization and cleanup. Raw PCAP bytes, packet payloads and network
addresses are never returned by the MCP route.

The capture stream uses the child's already-open stdout and the PBLang
supervisor's private descriptor-held spool. This preserves normal tcpdump
privilege dropping; no public pathname or caller-selected BPF program is used.

## Verification

- Strict classic-PCAP parser, endian/version/snaplen/record bounds: passed.
- Malformed/truncated/oversized records and arbitrary filter text: rejected.
- Real two-packet loopback TCP capture in an isolated user/network namespace:
  passed, with exact process-group and private-spool cleanup.
- Focused isolated release gate: 1/1 passed in `22,665.022 ms`, peak aggregate
  process-group RSS `116,340 KiB`.
- Default-disabled capability, public profile, missing confirmation, duplicate
  timeout aliases and exact schema limits: rejected.
- Host Wi-Fi/Ethernet traffic was not captured.

The current host does not grant its normal user `CAP_NET_RAW`; production live
capture therefore correctly returns a privilege error unless the endpoint is
explicitly provisioned with a least-privilege capture capability or broker.
The test-only namespace override is accepted only for `lo` under an explicit
single-UID user-namespace mapping and is unavailable to normal calls.

## Benchmark

`bench/pcap_parser_bench.sapp` parses one deterministic 128-record, 10,264-byte
classic PCAP entirely in PBLang. Fifty warm samples after five warmups measured
`5.251343 ms` median and `5.774072 ms` p95. It excludes network and process
startup; no performance claim is derived from the live namespace fixture.
