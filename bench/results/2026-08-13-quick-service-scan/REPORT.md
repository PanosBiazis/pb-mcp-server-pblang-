# Native quick service-scan slice

Date: 2026-08-13

## Scope

`net_nmap_quick` now implements the reference quick TCP service-discovery
contract in PBLang without requiring an nmap executable. It accepts one host
and a strict comma/range expression expanding to at most 128 unique ports,
resolves and pins one IPv4 address, applies a nonblocking connection deadline
per port and captures at most 512 immediately available banner bytes.

Service labels state whether they came from a passive banner, a well-known port
hint or no evidence. The tool does not send active service probes and does not
claim CIDR, UDP, OS fingerprinting or NSE support. It is private, default-deny,
requires confirmation and uses the normal private-target double opt-in.

## Verification

- Real open loopback endpoint with an SSH-like banner: passed.
- Real closed loopback port: passed.
- Duplicate ports are deduplicated in deterministic caller order: passed.
- Missing/duplicate host aliases, CIDR, malformed/range-overflow ports, missing
  confirmation, disabled capability and public profile: rejected.
- Registry and protocol regressions: passed.
- Focused isolated release gate: 1/1 passed in 38,237.089 ms; peak process-group
  RSS 115,676 KiB and process-group cleanup confirmed.
- No external host or installed nmap binary was used.

## Benchmark

The deterministic benchmark expands ports `1-128` and classifies 128 banner
fixtures without a process or network effect.

- Samples: 50 warm samples after 5 warmups.
- Median: 0.708496 ms.
- p95: 0.783398 ms.
- Peak process RSS: 30,184 KiB.
