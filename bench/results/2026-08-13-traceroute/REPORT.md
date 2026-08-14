# Bounded traceroute slice

Date: 2026-08-13

## Implementation

`net_traceroute` resolves a host exactly once through the shared network policy,
rejects mixed public/private DNS answers, and executes fixed Linux `tracepath`
against only the selected IPv4 or IPv6 address. Reverse DNS and shell execution
are disabled. Hops are bounded to 1..64, wall time to at most 120 seconds,
captured output to 128 KiB and process memory to 128 MiB.

The private route requires `PB_NET_TRACEROUTE_ENABLE=1`. Private targets also
require `allow_private=true` and `PB_NET_PRIVATE_ENABLE=1`. Public network
profiles remain fail-closed.

## Verification

- Focused semantic release matrix: 1/1 passed in 10,873.665 ms.
- Peak sampled worker-process-group RSS: 75,592 KiB.
- Real loopback execution reached pinned `127.0.0.1` in one hop.
- Deterministic parsing covered duplicate replies, no-reply hops, IPv4, IPv6,
  diagnostic lines and exact latency extraction.
- Default-deny capability, public-profile rejection, malformed bounds, unknown
  arguments and strict registry schema were verified.
- No external network target was probed by the contract.

## Parser benchmark

Thirty warm samples over 32 deterministic hops:

- median: 3.575684 ms
- p95: 4.230078 ms
- process and network effects: none
- whole benchmark process peak RSS: 28,984 KiB

The parser and policy are PBLang-owned. Production path execution currently
requires the fixed Linux `tracepath` backend; no cross-platform native raw-socket
claim is made.
