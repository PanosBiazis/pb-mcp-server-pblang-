# Authorized DNS AXFR slice

Date: 2026-08-13

## Implementation

`net_dns_zone_transfer` requires a valid domain, `confirm=true`, trusted/local
network profile and `PB_NET_DNS_AXFR_ENABLE=1`. Private nameservers additionally
require `allow_private=true` and `PB_NET_PRIVATE_ENABLE=1`.

When no nameserver is supplied, a bounded fixed `dig` NS lookup produces at
most 16 strict normalized candidates and the lexicographically first is chosen
deterministically. The nameserver is then resolved once under the mixed-zone
policy and only the selected address enters the fixed AXFR argv. The process is
shell-free, environment-clean, deadline/memory/output bounded, and capped at
500 records. Transfer success requires DNS `NOERROR` and two SOA boundaries.

## Verification

- Focused semantic release matrix: 1/1 passed in 10,220.500 ms.
- Peak sampled worker-process-group RSS: 71,592 KiB.
- Deterministic contracts covered NS normalization/deduplication, complete SOA
  framing, REFUSED and incomplete responses, confirmation, capability denial,
  malformed/unknown inputs and registry bounds.
- No real public or private AXFR attempt occurred during automated tests.

## Parser benchmark

Fifteen warm samples over exactly 500 records:

- median: 3.809082 ms
- p95: 4.185059 ms
- process and network effects: none
- whole benchmark process peak RSS: 29,340 KiB

Policy, orchestration and parsing are PBLang-owned. The current transport uses
fixed BIND `dig`; a reusable native DNS-over-TCP compression/RR codec remains a
separate PBLang stdlib enhancement rather than an unstated claim here.
