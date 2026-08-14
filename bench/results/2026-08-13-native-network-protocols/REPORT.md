# Native network protocol slice

Date: 2026-08-13

## Implemented

- Native PBLang TCP port inspection with DNS pinning, per-port deadlines,
  `CLOEXEC`, a 64-port ceiling, and private-target double opt-in.
- Deterministic TLS policy grading over the verified DNS-pinned TLS adapter.
- Native PBLang WHOIS with IANA bootstrap, at most one validated public
  referral, bounded UTF-8 responses, and explicit plaintext warning.
- Reusable PBLang native TCP read-to-EOF with deadline and byte ceiling.
- Native read-only Modbus TCP functions 1, 2, 3, and 4 with full MBAP and
  exception validation.
- Native connected UDP and strict single-datagram Wake-on-LAN without fallback.
- Exact bounded HTTPS benchmarking with supervised PBLang workers, independent
  DNS pinning/TLS validation per request, and separate transport/HTTP errors.
- DNS-pinned bounded traceroute through fixed `tracepath`, with no reverse DNS,
  shell, hostname re-resolution, or external-network activity in tests.
- Authorized AXFR diagnostics with deterministic NS selection, single-address
  pinning, explicit confirmation and strict SOA-boundary success validation.
- Bounded HTTPS download measurement with pinned peer verification, an 8 MiB
  ceiling and no payload retention in memory or project storage.
- Native Linux serial I/O through a held `/dev` descriptor, no-follow device
  open, TTY verification, exact baud policy, binary-safe bounded transfers,
  poll deadlines and mandatory termios restoration.
- Native MQTT 3.1.1 CONNECT, publish and subscribe state machines over bounded
  nonblocking TCP, with QoS 0/1/2 acknowledgements and private-target-only
  product policy.
- Native single-host TCP quick service discovery with a 128-port ceiling and
  bounded passive banner classification, independent of an `nmap` executable.
- Strict SSH execution and binary SFTP upload/download through fixed system
  OpenSSH, with DNS pinning, explicit known-host identity, anonymous sealed
  credential handoff, bounded process groups and no-replace local publication.
- Bounded data-minimized Linux packet capture with a closed filter grammar,
  private descriptor-held spool and strict classic-PCAP metadata parser.

## Verification

- Port inspection loopback open/closed contract: passed.
- Port inspection focused matrix: 1/1 passed in 8,347.456 ms; peak RSS 111,300 KiB.
- TLS grading plus hardened TLS adapter matrix: 2/2 passed in 10,635.101 ms;
  peak RSS 88,992 KiB.
- Native TCP EOF complete/oversize loopback contract: passed.
- WHOIS deterministic focused matrix: 1/1 passed in 7,670.259 ms;
  peak RSS 107,168 KiB.
- WHOIS live `example.com` IANA/referral flow: passed in 1,036 ms.
- Registry and parity contracts: passed.
- Modbus TCP real binary loopback device contract: passed.
- Wake-on-LAN focused matrix: 1/1 passed in 6,569.220 ms; peak RSS 111,796 KiB.
- Wake packet construction, 256 packets/sample: 10.374 ms median, 11.272 ms
  p95, 40.524 us median per packet across 15 samples.
- Latest HTTP benchmark focused matrix: 1/1 passed in 22,550.207 ms; peak
  process-group RSS 110,220 KiB. Pure aggregation of 64 response records measured 0.07996 ms
  median and 0.08813 ms p95 across 30 samples.
- Traceroute focused matrix: 1/1 passed in 10,873.665 ms; peak group RSS
  75,592 KiB. Parsing 32 hops measured 3.5757 ms median and 4.2301 ms p95.
- AXFR focused matrix: 1/1 passed in 10,220.500 ms; peak group RSS 71,592 KiB.
  Parsing 500 records measured 3.8091 ms median and 4.1851 ms p95.
- Bandwidth focused matrix: 1/1 passed in 8,558.354 ms; peak group RSS
  72,020 KiB. Metric parsing measured 0.00391 ms median and 0.00415 ms p95.
- Serial four-route focused matrix: 1/1 passed in 18,317.059 ms; peak group RSS
  77,112 KiB. A 64-byte bidirectional native PTY round trip measured 0.4430 ms
  median and 0.5032 ms p95 across 20 warm samples; process peak RSS was
  18,656 KiB.
- MQTT focused matrix: 1/1 passed in 44,045.263 ms; peak group RSS 115,300 KiB.
  Encoding and parsing a 1,024-byte QoS 2 PUBLISH frame measured 0.9823 ms
  median and 1.1478 ms p95 across 50 warm samples; process peak RSS was
  19,076 KiB.
- Quick service-scan focused matrix: 1/1 passed in 38,237.089 ms; peak group RSS
  115,676 KiB. Parsing 128 ports and classifying 128 banners measured 0.7085 ms
  median and 0.7834 ms p95; process peak RSS was 30,184 KiB.
- OpenSSH/SFTP contract: passed against an isolated real loopback `sshd`,
  including strict SSH exec, binary upload/download, exact digest, second-write
  denial and verified descriptor/root cleanup. Policy construction measured
  0.396917 ms median and 0.403728 ms p95.
- Packet-capture contract: passed with two real loopback packets inside an
  isolated user/network namespace. Parsing 128 deterministic records measured
  5.251343 ms median and 5.774072 ms p95. Focused gate: 1/1 passed in
  22,665.022 ms with 116,340 KiB peak process-group RSS.

## Current parity

- Complete: 539/556 (96.942446043%).
- Plan-only: 17.
- Blocked: 0.
- Missing: 0.

No claim is made that WHOIS is confidential or authenticated. The quick service
scanner claims the bounded Rust tool contract, not complete nmap OS detection,
UDP scanning, NSE scripting or active probe parity. SSH cryptography is supplied
by fixed system OpenSSH; the PBLang implementation owns admission, confinement,
argument policy, resource bounds, publication and cleanup.
