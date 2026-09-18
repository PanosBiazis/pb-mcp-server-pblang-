# Response policy migration to PBLang

`src/browser_response_policy.sapp` implements the deterministic metadata part of
the browser HTTPS boundary in pure PBLang. It accepts already parsed header
pairs and returns the body-presence decision, content coding, bounded expected
body length and projected response headers. It does not open a socket, read a
credential, parse a raw HTTP stream or decompress a body.

```pblang
let Implementations=import("src/browser_response_implementation.sapp");
let policy=Implementations.open(true,"pblang");
let result=policy.plan("GET",200,
    [["Content-Type","text/plain"],["Content-Length","0004"]],4);
// result.expected_bytes == 4
```

Passing `false` prevents construction. A trusted owner can instead select
`"polyglot"` and supply its lazy retained bridge constructor as the third
argument. The library does not create that bridge implicitly, perform a retry
or fall back on failure. Imports and OS startup must remain inside the selected
constructor. This is a library selection seam, not language-wide conditional
compilation or the revocation of an already active connection.

The existing Python implementation is retained as `response_policy` inside
`transport/browser_https.sapp`; the existing `fetch` path calls it. Socket/TLS
verification, wire parsing, line/trailer budgets, compressed stream verification,
credential-reflection checks and process cancellation stay in the owning
boundary. The PBLang candidate is not inserted into the installed HTTPS path:
its sustained-load performance gate has not passed. No Rust was added, and no
legacy foreign block was deleted.

## Contract and security review

The PBLang function is `plan(method,status,headers,max_bytes=2097152)`.
Methods are GET/HEAD, statuses are integral values 200–599, and the body allowance
is an integral value from 1 through 2,097,152. The retained host helper receives
Python integer status/budget values from its HTTP/owner boundary; the native
PBLang runtime represents these as numeric values. Booleans are not integers.

- Header input is an array of at most 100 two-string arrays. Names use HTTP
  token characters; values use printable ASCII. Control characters, folded
  lines and non-ASCII values are refused, including in discarded headers.
- Normalized pairs have an 8,192-character reconstructed line allowance and
  65,536-character aggregate allowance, including four separator characters
  per pair. Validation precedes UTF-8 array construction. These checks do not
  replace pre-allocation wire limits, which also cover status lines and trailers.
- Content-Length, Transfer-Encoding and Content-Encoding cannot repeat.
  Content-Length cannot coexist with Transfer-Encoding. Only chunked transfer
  and identity/gzip/x-gzip/deflate content coding are supported here.
- Decimal Content-Length is validated without unbounded integer conversion.
  Leading zeros are supported. A body-bearing length cannot exceed its allowance;
  HEAD/204/304 metadata needs no integer conversion. This preserves the existing
  bodyless policy and does not claim to validate every origin-server obligation.
- Projection retains the existing header allowlist, order and repeated security
  policy fields. It removes cookies, authentication headers, content length and
  content coding from the browser-facing metadata. Values can still contain
  private information supplied by a page; projection is not universal redaction.
- Errors are fixed descriptions and do not echo supplied values. The PBLang
  module has no authority to grant an origin, load foreign code or retry effects.

The contract uses the HTTP field/framing concepts from
[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-5) and
[RFC 9112](https://www.rfc-editor.org/rfc/rfc9112.html#section-6.3), with the
deliberately narrower existing browser profile. It is an original implementation,
not a copied HTTP library or a complete HTTP parser.

## Reproducible measurements

Extract `tests/integration/benchmark_response_policy.sapp` with the retained
PBLang polyglot builder, then run its generated helper from the checkout.
`--iterations 300` performs 900 calls per fresh process; `--iterations 30000`
performs 90,000. Both use the same three fixtures, two warmups, seven samples,
alternating variant order and exact returned-data equality. CPU/wall measurements
include process startup and imports; peak RSS covers that client, not its
measurement wrapper. No network/browser/credential is involved. Sample p95 is
the largest of seven observations and does not establish population tail latency.

Use `--reference` to select the retained initial PBLang source in
`tests/fixtures/browser_response_policy_initial.sapp.txt`. It is a measurement
fixture, excluded from runtime packages; the default selects the optimized
module. [Raw observations and source hashes](BROWSER_RESPONSE_MEASUREMENTS.json)
retain both measurements. The fixed input/work count is identical.

The first native version used a function call for every name byte and a temporary
framing map. The final version initializes one token lookup table per module and
uses three local framing values. Identical 90,000-call workloads measured:

| Implementation | CPU median / p95, ms | Wall median / p95, ms | Peak RSS median / p95, KiB |
| --- | ---: | ---: | ---: |
| Initial PBLang candidate | 5680.586 / 5748.759 | 5684.661 / 5754.323 | 98560 / 98788 |
| Optimized PBLang candidate | 4226.507 / 4245.021 | 4229.232 / 4252.482 | 85580 / 85864 |
| Retained polyglot, paired with optimized candidate | 862.746 / 1156.593 | 863.827 / 1157.367 | 18488 / 18644 |

The native improvement is approximately 26% CPU and 13% peak RSS relative to its
initial implementation. It is still approximately 4.9 times slower than the
retained implementation, with substantially higher peak RSS on this repeated
workload. The 900-call initial experiment favored native startup cost, which
did not predict sustained behavior. **The replacement is not activated.**
This does not establish universal efficiency, constant memory or a GPU/NPU benefit.

The current library runs under the retained PBLang runtime; pure PBLang source
does not mean that the underlying runtime or operating-system libraries have
also been migrated. Broader platform measurements, sustained allocation behavior
and an efficient owner integration remain required before replacing the active
polyglot path. The wider PB-MCP project is not complete.


## Delivery and self-review, 2026-09-18

- The complete declared transport/packaging suite passed 229 tests. The native
  unit/selection suite and 300 deterministic differential cases cover malformed
  types, controls, duplicates, aggregate budgets, long decimal values, field
  projection and unchanged ordered results. Native tests deny OS effects.
- Thirty-two real Chromium/MCP acceptance cases passed on the final HTTPS
  artifact, including retained state, images, bearer fixture accounts, TLS
  resources, cancellation, owner death and expiry. Test scopes were emptied.
- Six touched source/test wrappers passed lint with analyzer/style warnings.
  The initial source is retained as inert text for explicit measurement only;
  it is excluded from runtime packages.
- Real local TLS tests now accept a 5,001-digit zero-padded length representing
  four bytes, accept large HEAD length metadata and refuse an oversized GET
  length. This removes reliance on host arbitrary-integer conversion without
  relaxing the resource allowance or retrying a request.
- The installed 24-file code artifact has manifest pin
  `3e79099fdfbf7bb78e464752ec7193258508e3cd13e1fe41c077e53fc3d22036`
  and 33,639,154 payload bytes, 1,769 more than its predecessor. The pinned engine,
  existing grants and other MCP profiles were preserved, with a private config
  backup and the previous release retained. Additional rollback files consume
  local disk; no executable-size saving is claimed.
- The exact newly configured launcher discovered six tools and completed an
  isolated real-browser HTML inspection with clean EOF exit. This is launcher
  acceptance, not a model-issued tool call. PB-MCP tools remain absent from the
  current model tool inventory. The native replacement was not installed.

A separate real local HTTPS benchmark used the same 65,536-byte fixture, two
warmups and seven alternating samples of twenty requests per fresh client. Both
versions returned the same body hash. The measured fetch loop excludes module
startup and uses the same test-owned TLS trust anchor and certificate checks.

| Active HTTPS path | CPU median / p95, ms | Wall median / p95, ms | Peak client RSS median / p95, KiB |
| --- | ---: | ---: | ---: |
| Previous identity | 27.034 / 39.985 | 39.803 / 59.130 | 28972 / 28972 |
| Updated identity | 26.602 / 37.089 | 39.859 / 56.287 | 28972 / 28972 |

These observations show similar time and equal peak RSS for this fixture, not
zero overhead or a general speedup. Full Codex model invocation, desktop field
sensitivity/consent gates, other OS acceptance, broader library migration and
compiler-wide disabled code remain open. No personal credential, personal screen,
EnterpriseOrg server or protected reference-project source was used in this slice.
