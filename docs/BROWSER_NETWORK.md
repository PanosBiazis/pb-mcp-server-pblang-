# Mediated browser HTTPS visits

Response metadata now has a [pure PBLang replacement candidate and explicit
implementation selection](BROWSER_RESPONSE_POLICY.md). The retained HTTPS
boundary remains active; its decimal-length correction is installed locally.
The linked report contains the latest artifact, tests and performance gate.

`browser_visit_url` loads a real HTTPS page in a fresh, network-isolated browser.
It is exposed only when the local launcher has one or more explicit
`--origin=https://example.org` flags after the normal package and engine pins.
Without those flags, the existing four HTML/session tools remain the entire
catalog. Tool arguments and page content cannot add origin grants. This requires
no OpenAI API key, tunnel or public listener. Optional operator-configured
[origin-bound bearer authentication](BROWSER_AUTHENTICATION.md) is separate from
public tool arguments; anonymous access remains the default.

Example tool arguments: `{"url":"https://example.org/","javascript":false}`.
Optional `width`, `height` and `screenshot` use the existing viewport rules.
JavaScript defaults to disabled. The tool accepts no browser actions, credentials,
files or origin-list arguments. It returns normalized accessibility data,
metrics, optional PNG and resource counters. Its page is closed before success.

## PBLang admission

`src/browser_navigation.sapp` exports `plan(url, method, approved_origins)`.
It is pure PBLang: it neither resolves DNS nor accesses the network. The trusted
connection owner supplies origin grants separately from page content. The
public tool cannot let an untrusted page grant itself another origin.

```pblang
let navigation = import("src/browser_navigation.sapp");
let request = navigation.plan("https://example.org/docs?q=one#section", "GET",
    ["https://example.org"]);
// request.origin = "https://example.org"
// request.path = "/docs?q=one"; navigation_url retains the fragment.
```

The current contract admits GET/HEAD on explicit HTTPS DNS origins at port 443.
It normalizes scheme/host case and an explicit default port, while preserving
path/query spelling and percent escapes. Fragments are omitted from HTTP
requests. An origin grant may have a trailing slash but no path, query or
fragment; duplicate normalized grants are rejected. The policy rejects userinfo,
literal/ambiguous numeric hosts, nonpublic suffixes, malformed escapes, raw
Unicode, controls, backslashes and ambiguous delimiters. Punycode DNS labels
and percent-encoded paths are supported.

There are up to 16 explicit origins and 8,192 ASCII URL characters per request.
These are budgets of this MCP network capability, not PBLang language or
application size limits. Other ports, schemes, cookie/OAuth authentication and other
network methods require an additional explicit contract; they are not silently
enabled by this implementation.

## PBLang polyglot HTTPS boundary

`transport/browser_https.sapp` contains the temporary Python OS boundary. Its
independent origin validator is checked against native PBLang with positive,
negative, normalization and privacy cases. Its direct `fetch` function:

- validates admission before DNS or socket creation;
- rejects mixed public/private DNS answers and unsupported address families,
  scoped, translated and special-purpose addresses;
- connects to one approved DNS address, checks the connected peer and verifies
  TLS for the original hostname using the system trust store;
- sends fixed headers with no caller credentials, cookies or environment proxy;
- returns binary resources as base64, with a limited response-header allowlist;
- preserves policy headers such as CSP and discards Set-Cookie and authentication
  headers; it never follows a redirect or retries an effect automatically;
- decodes gzip/x-gzip and zlib-wrapped HTTP deflate incrementally;
- rejects malformed headers, ambiguous framing, unsupported or corrupt compression,
  incomplete sized bodies and excessive body or protocol metadata.

Ordinary global IPv6 unicast is supported, conservatively excluding special
`2001::/23` and `2002::/16` ranges and translated IPv4 encodings. This may refuse
some legitimate special-purpose destinations. The implementation deliberately
does not depend solely on the host Python version's `is_global` classification.

Encoded and decoded bodies are each bounded to 2 MiB, individual metadata
lines to 8 KiB and cumulative
line metadata (including chunk framing/trailers) to 64 KiB. HEAD/304
Content-Length metadata does not imply downloading a body and may exceed the
body budget. Redirects return data only: the browser broker must approve
each redirected URL before fetching it. TLS verification does not make page
content trusted instructions.

## Streaming content decoding

The fixed request advertises `gzip, deflate, identity`. The PBLang polyglot
HTTPS boundary uses the host zlib streaming API as its temporary compression
boundary. It does not launch an external decompression command. Decoding happens
inside the existing owned, resource-limited HTTPS child, before base64 data is
returned to the browser owner. Cancellation and the child wall/CPU/address-space
limits continue to apply.

Every input chunk is checked against the encoded allowance. Every decoder call
has an explicit remaining-output allowance plus one overflow-detection byte.
It never requests an unlimited decompression or flush. Checksums and stream end
must validate. gzip can contain multiple complete members; truncated additional
members and unrelated trailing bytes fail. HTTP `deflate` means a zlib-wrapped
stream; raw-DEFLATE guessing is not enabled. Unsupported codings such as Brotli,
Zstandard, stacked codings or multiple Content-Encoding fields fail explicitly.
These restrictions apply to this profile, not to PBLang libraries generally.

Content-Length validates the encoded body, independently of decoded size.
Content-Encoding, Content-Length and transfer framing are not forwarded with
the decoded bytes, preventing a browser from trying to decode them twice.
Allowed content-type and page-policy headers are preserved. HEAD/204/304
responses have no representation body to decode; compression metadata does not
require an empty compressed stream. Unknown codings remain unsupported.

The implementation follows the coding definitions in
[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.4) and uses bounded
[`zlib.decompressobj`](https://docs.python.org/3/library/zlib.html#zlib.decompressobj)
operations with explicit end-of-stream checks. System zlib remains a trusted
native dependency; this is not a complete native-runtime migration to PBLang.

## Process ownership and cancellation

The internal `ResourceOwner(approved_origins)` API owns one in-flight fetch.
Call `fetch(url, method, absolute_deadline)` with the existing session/request
deadline. `close()` permanently revokes the owner and terminates its current
child. Admission failures, concurrent fetches and calls after close cannot
spawn another child. The caller must close it on session cancellation, expiry,
disconnect and failed acquisition.

On Linux, the child runs the fixed generated boundary with an empty environment
and private pipes. URLs and origin grants travel in the bounded pipe frame,
not command-line arguments. Nonblocking reads/writes enforce a maximum 16 KiB
request and 3 MiB response. The owner applies at most 15 seconds of wall time,
including libc DNS, input stalls and response stalls, bounded by the earlier
caller deadline. Success waits for clean process exit; failure kills and reaps
the child and closes pipe handles. The calling thread stays alive until cleanup.

The child independently binds its lifetime to its parent and uses a 15-second
real-time alarm, 15-second CPU limit, 128 MiB address-space limit, 32-descriptor
limit and disabled core dumps. Child errors are fixed text and do not echo URLs,
input fields, credentials or local paths. The private process entry requires
the actual parent; it does not confer a new OS privilege or expose an MCP tool.

The pinned browser artifact closure includes this source, the live scope,
PBLang visitor/worker and `documentation_child.sapp`. It has 24 files, including the retained-session coordinator. The
standalone direct `fetch` API has socket deadlines; production uses
`ResourceOwner` to cover a stalled DNS resolver.

## Browser mediation

The pure PBLang visitor opens `about:blank`, sets viewport/script policy and
enables Fetch interception before navigation. The owner independently checks
this exact command plan and original URL. Every intercepted request is admitted
again; approved resources are returned with `Fetch.fulfillRequest`, while denied
resources get `Fetch.failRequest`. There is no `Fetch.continueRequest` fallback
that gives Chromium host networking. Redirect destinations are new admissions.

Resource acknowledgements have a distinct ID range and the current target
session. The multiplexer handles resource events while waiting for navigation
or observation replies. Page success requires a `load` lifecycle event matching
the frame and loader returned by `Page.navigate`, plus acknowledged resource
commands. An older load event cannot satisfy the new navigation. This is page
load evidence, not an assertion that all application timers or background work
have settled. Text remains untrusted page data.

Each visit admits up to 64 resource events, within the existing 20-second
request/25-second browser-scope deadlines. The cumulative body allowance is
8 MiB with at most one extra byte used to detect overflow. Before fetching,
the owner reserves the whole per-resource allowance and probe byte. A verified
success charges the larger of encoded and decoded body sizes and refunds only
the unused portion; a failed child retains the conservative charge because it
may have already read or decoded bytes. Repeated failed downloads cannot
reset the budget. Header/TLS traffic has separate bounds and is not included
in the returned `body_bytes`, which counts successfully fulfilled decoded bodies.
`transfer_bytes` counts the corresponding encoded body bytes, excluding HTTP
metadata/TLS overhead and failed resources. Neither counter claims total socket
traffic. Both successful-body totals are bounded by the shared allowance.

Cancellation first revokes the HTTPS owner, then terminates the contained
browser. The resource child retains its parent-death binding, and the browser
keeps its namespace/cgroup limits. The HTTP adapter does not send browser
cookies, authentication, arbitrary caller headers or request bodies. Pages
requiring those features, other protocols or ungranted origins may be partial
or fail. Failed subresources are counted explicitly.

## Evidence and remaining integration

The maintained transport tests compare the two admission implementations and
use a test-owned loopback TLS server. Only the test DNS route and certificate
trust anchor are substituted; production TLS verification stays enabled. They
exercise HTML/CSS/JavaScript/binary bytes, HEAD, chunking, exact/oversized bodies,
bad certificates/hostnames, redirects, malformed headers, private output and
real owned-process cleanup. Separate child-process tests cover DNS stalls,
cancellation, busy/revoked owners, malformed/oversized pipe output and parent
death while DNS is running. No external service account or EnterpriseOrg server is
used by these fixtures.

On 2026-09-18 the complete declared transport/packaging runner passed 189 tests.
Twenty-six real Chromium acceptance tests also passed, including the five new
live cases. They exercised real TLS subresources and script execution, disabled
scripts, allowed/refused redirects, viewport PNG, HTTPS cancellation and the
actual MCP catalog/admission/response path, including recovery after rejection.
Native PBLang admission and polyglot extraction were used throughout.

The final locally installed manifest is
`ff2ceef6eb6b4f1fd404d5482b0a9d3c223d613640509edcb3d1d1b34059fac0`:
23 files, 33,615,979 bytes. Its only difference from the complete-suite candidate
was the HTTPS module documentation string; executable AST equality was checked.
The five live acceptance cases passed again against this final artifact. The
exact configured launcher then discovered five tools, visited `example.org`
with real public DNS/system TLS and opened/closed an ordinary HTML session.
All those verification processes exited cleanly. These are actual MCP transport
calls; model-visible tool invocation is still pending a client reload.

The configured grants are `example.org`, `docs.python.org`,
`modelcontextprotocol.io`, `vercel.com`, `supabase.com`,
`raw.githubusercontent.com` and `github.com`, all HTTPS on port 443.
The previous frozen release and a private configuration backup were retained.
Other profile settings, including desktop enrollment, were preserved.
The installed headless engine `153.0.8010.52` matched the freshly retrieved
[official Stable metadata](https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json).

Lint passed for 14 changed PBLang/polyglot sources, with analyzer warnings.
The changes passed targeted privacy and whitespace checks. Graphify refreshed
its AST graph without semantic `.sapp` coverage. The 18 unrelated PB-MCP files
and 212 PBLang files were preserved by content hash. The extra release occupies
local rollback space; no CPU, RAM or disk saving is claimed.

[Retained live-page sessions](BROWSER_SESSIONS.md#retained-https-pages) now use
the same mediator and cumulative resource policy across calls.

Still required: actual model-issued Codex tool calls, authenticated browsing,
broader HTTP/header/protocol compatibility,
other operating systems, desktop client acceptance, provider accounts and the
broader PB-MCP migration. Fresh visits do not silently upgrade existing HTML
sessions to network-enabled sessions. No performance improvement or
zero-overhead claim is made. The CDP integration follows the upstream
[Fetch and Page protocol definitions](https://github.com/ChromeDevTools/devtools-protocol/blob/master/json/browser_protocol.json).

## Compression delivery and measurements, 2026-09-18

The final artifact has 24 files and 33,629,137 bytes, 3,041 bytes above the
preceding retained-session package. The profile keeps six tools, existing
operator origin grants and all other MCP settings. The previous release stays
available for rollback; additional installed packages consume local disk space.

The final transport/packaging suite passed 205 tests. Coverage includes streaming
round trips with one-byte fragments, concatenated gzip members, empty members,
CRC corruption, every truncated prefix of fixture streams, trailing data,
raw-DEFLATE refusal, exact output allowance, oversized encoded/decoded bodies,
TLS length/chunked/EOF framing, bodyless responses and encoded/decoded cumulative
budget admission. Error text does not expose fixture markers.

Thirty-one real Chromium cases passed before the uncompressed fast-path change.
All ten live cases then passed against the final package, including compressed
HTML plus compressed JavaScript through MCP, retained state and explicit closure.
A truncated compressed main page failed rather than exposing its partial body.
The existing live cancellation, EOF and expiry cases passed as well.

### Reproducible resource comparison

`tests/integration/benchmark_browser_resource.sapp` is a maintainer-only PBLang
polyglot measurement. Use reviewed baseline/candidate release directories and
prepared maintenance helpers with test exports. It uses only a generated local
TLS fixture, substitutes its DNS/trust anchor, and verifies identical decoded
body hashes. Run from the repository:

```sh
pblang build-polyglot tests/integration/benchmark_browser_resource.sapp --out-dir "$PB_BENCH_OUTPUT"
python3 -I -B "$PB_BENCH_OUTPUT/benchmark_browser_resource_unnamed.py" "$PB_BASELINE_RELEASE" "$PB_CANDIDATE_RELEASE" "$PB_MCP_MAINTENANCE_DIR"
```

Each variant gets two warmup batches and seven measured fresh processes, each
performing twenty direct HTTPS fetches. Variant order alternates between batches.
CPU/wall time covers the fetch-and-body-hash loop, excluding process/module/TLS
context startup; peak RSS is for that client process. The fixture server,
Chromium, PBLang worker and complete MCP request are not included. Timing uses
Python 3.12.3/system zlib 1.3 on the current Linux host. The p95 is nearest-rank,
thus the largest of seven measured samples; it is a limited tail observation.

| Variant | CPU median / p95 (ms) | Wall median / p95 (ms) | Peak RSS median / p95 (KiB) |
| --- | --- | --- | --- |
| Previous identity | 38.65 / 40.62 | 57.61 / 60.60 | 28,944 / 28,944 |
| Current identity | 38.27 / 40.95 | 57.50 / 59.84 | 28,944 / 28,944 |
| Current gzip | 41.00 / 63.23 | 59.56 / 115.09 | 28,944 / 28,944 |

The 65,536-byte repeated-text fixture has a 231-byte gzip body. This intentionally
compressible fixture does not represent typical websites or total network traffic.
Identity timing is similar, not evidence of a general speedup. gzip used about
7% more median client CPU than current identity in this comparison, with a larger
tail variation. Peak client RSS was equal; no general RAM saving is established.
The preliminary generic-decoder identity path showed a small CPU penalty, so the
final implementation retains a direct read loop for uncompressed bodies.

Baseline package pin: `0fdc79d8cf7469059328312c9beb579862642dec8a6094eedc57441961468e72`.
Final package pin: `96067855665d2a98dfdf15ef01f65580956db24469692efc28ee8a119cd61fbe`.
The measurement emits source hashes and raw samples, with no personal paths.
Authenticated browsing, other content codings/protocols, actual model-issued
Codex tools, desktop client acceptance, provider accounts and other platforms
remain unfinished. Compression support is not a security/readiness guarantee
for those requirements.

The exact newly configured Codex launcher discovered six tools, opened the
public `example.org` page with system TLS/DNS, stepped the retained session and
closed it with clean EOF shutdown. That observation reported 388 encoded body
bytes and 559 decoded bytes. Current model tool discovery still did not expose
PB-MCP, so this is launcher acceptance rather than a model-issued call.
Fresh official Stable metadata still matched the installed browser engine.
Seven changed source/test wrappers passed lint; the targeted privacy scan and
unrelated-file hash checks passed. Graphify refreshed its AST graph without
semantic `.sapp` support. Test-owned processes and temporary packages were
removed. No EnterpriseOrg server, real account credential or `sw` source was used.
