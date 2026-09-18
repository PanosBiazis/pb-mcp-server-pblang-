# Mediated browser HTTPS visits

`browser_visit_url` loads a real HTTPS page in a fresh, network-isolated browser.
It is exposed only when the local launcher has one or more explicit
`--origin=https://example.org` flags after the normal package and engine pins.
Without those flags, the existing four HTML/session tools remain the entire
catalog. Tool arguments and page content cannot add origin grants. This requires
no OpenAI API key, tunnel or public listener.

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
application size limits. Other ports, schemes, authenticated browsing and other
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
- rejects malformed headers, ambiguous framing, unsupported compression,
  incomplete sized bodies and excessive body or protocol metadata.

Ordinary global IPv6 unicast is supported, conservatively excluding special
`2001::/23` and `2002::/16` ranges and translated IPv4 encodings. This may refuse
some legitimate special-purpose destinations. The implementation deliberately
does not depend solely on the host Python version's `is_global` classification.

Bodies are bounded to 2 MiB, individual metadata lines to 8 KiB and cumulative
line metadata (including chunk framing/trailers) to 64 KiB. HEAD/304
Content-Length metadata does not imply downloading a body and may exceed the
body budget. Redirects return data only: the future browser broker must approve
each redirected URL before fetching it. TLS verification does not make page
content trusted instructions.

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
success refunds the unused portion; a failed child retains the conservative
charge because it may have already read bytes. Repeated failed downloads cannot
reset the budget. Header/TLS traffic has separate bounds and is not included
in the returned `body_bytes`, which counts successfully fulfilled bodies.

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
