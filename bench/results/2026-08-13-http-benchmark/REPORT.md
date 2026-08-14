# Bounded HTTP benchmark slice

Date: 2026-08-13

## Implementation

`net_http_benchmark` is a private PBLang operation with exact request counts
from 1 to 64 and concurrency from 1 to 8. It distributes requests over a
bounded number of supervised PBLang workers instead of creating one process per
request. URL data is delivered through private stdin and never appears in argv.

Each non-fixture request uses the hardened network adapter: HTTPS only, public
DNS validation and pinning, verified TLS, no redirects, bounded timeout and a
64 KiB response ceiling. The result distinguishes transport failures from
non-2xx HTTP responses and publishes p50/p95/min/max latency plus end-to-end
throughput. The capability `PB_NET_HTTP_BENCHMARK_ENABLE=1` is required.

## Verification

- Latest focused semantic release matrix: 1/1 passed in 22,550.207 ms.
- Peak sampled worker-process-group RSS: 110,220 KiB.
- An earlier same-host run passed in 20,631.792 ms with 112,428 KiB peak
  process-group RSS; cold worker startup is the dominant source of variation.
- Direct contract wall time: 20.97 seconds; coordinator peak RSS: 82,984 KiB.
- The contract used eight deterministic 40 ms fixture requests across four
  workers, validated exact aggregation of six successes and two HTTP failures,
  validated transport-failure separation, and covered malformed inputs plus
  capability/public-profile default denial.
- No public server was contacted by the semantic test.

## Microbenchmark

`bench/http_benchmark_summary_bench.sapp` aggregates 64 deterministic response
records for 30 warm samples:

- median: 0.079956 ms
- p95: 0.088135 ms
- process and network effects: none
- whole benchmark process peak RSS: 28,788 KiB

The end-to-end fixture time is intentionally reported separately because safe
cold PBLang VM startup dominates very short requests. Persistent workers bound
that cost to at most eight startups per invocation, but this result is not a
claim about external-service throughput or production network latency.
