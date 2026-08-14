# Bounded HTTPS bandwidth slice

Date: 2026-08-13

## Implementation

`net_bandwidth_test` accepts an HTTPS URL, 5..120 second deadline and
16 KiB..8 MiB download ceiling. It uses the shared hardened adapter: public DNS
validation and pinning, verified TLS, no redirects, no proxy inheritance,
clean environment, bounded process group and strict fixed curl configuration.

The response body is written directly to `/dev/null`, so it is not retained in
PBLang heap memory or project storage. Only HTTP status, downloaded bytes,
bytes/second, elapsed time and remote IP are returned; the remote IP must match
the selected DNS pin. The route requires `PB_NET_BANDWIDTH_ENABLE=1`.

## Verification

- Focused semantic release matrix: 1/1 passed in 8,558.354 ms.
- Peak sampled worker-process-group RSS: 72,020 KiB.
- Shared sandbox-network and web-network regression contracts passed.
- Contracts covered exact metric units, transfer ceiling, pinned-peer mismatch,
  malformed metrics, plaintext/private URLs, malformed bounds, unknown fields,
  default-deny capability and invalid-DNS fail-closed execution.
- Automated tests did not perform a live bandwidth download.

## Metric benchmark

One hundred warm samples:

- median: 0.003906 ms
- p95: 0.004150 ms
- process and network effects: none
- whole benchmark process peak RSS: 23,012 KiB

This microbenchmark measures parser overhead only. It is not an internet speed
claim; real throughput depends on endpoint, path, hardware and current network.
