# Authenticated HTTP admission benchmark

Date: 2026-08-12

The live loopback HTTP server now applies bounded admission after successful
constant-time bearer authentication. It does not trust forwarding headers,
caps bucket cardinality, rejects clock regression and refuses startup when an
explicit rate/window environment value is invalid.

## Results

Thirty warm samples each performed 1,000 checks with one server-owned identity.

| Metric | Result |
|---|---:|
| median per check | 2.839 us |
| p95 per check | 3.128 us |
| sample CV | 4.58% |
| stability | excellent |
| outliers | 1 / 30 |

The benchmark measures in-process admission policy cost, not socket, parser or
tool execution latency.

## Verification

- Invalid `PB_MCP_RATE_LIMIT_MAX_REQUESTS=0` refuses environment construction.
- Unauthenticated requests return 401 before consuming authenticated quota.
- Authenticated excess returns 429 with `Retry-After`.
- Window reset, clock regression and identity-capacity behavior are tested.
- Spoofed `X-Forwarded-For` does not affect the server-owned bucket key.

## Reproduction

```sh
../pblang/target/release/pblang run bench/http_admission_bench.sapp --allow-all
../pblang/target/release/pblang test tests/semantics --filter pb_mcp_http_admission --allow-all --quiet --jobs 1
../pblang/target/release/pblang test tests/semantics --filter pb_mcp_protocol --allow-all --quiet --jobs 1
```
