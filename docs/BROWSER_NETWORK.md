# Mediated browser network foundation

This is implemented source for the future live browser route. It is **not yet
registered in the browser MCP profile, installed, or connected to CDP**. The
installed HTML/session tools still have no network egress. A successful resource
fetch is not evidence that a page or its subresources work in Chromium.

## PBLang admission

`src/browser_navigation.sapp` exports `plan(url, method, approved_origins)`.
It is pure PBLang: it neither resolves DNS nor accesses the network. The trusted
connection owner supplies origin grants separately from page content. The
future public tool must not let an untrusted page grant itself another origin.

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

Production integration must include this source and `documentation_child.sapp`
in the pinned artifact closure. No installer or tool allowlist was expanded in
this change. The standalone direct `fetch` API has socket deadlines but must
use `ResourceOwner` in production to cover a stalled DNS resolver.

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

On 2026-09-18 the complete declared transport/packaging runner passed 180 tests,
including 16 new browser-network cases. Native PBLang admission tests and actual
polyglot extraction passed; lint completed for the three changed source/test
files with analyzer warnings. The reviewed changes passed a targeted privacy
scan and whitespace checks. Graphify refreshed its AST graph but does not
provide semantic coverage for these `.sapp` modules. The 18 pre-existing PB-MCP
changes and 212 PBLang changes were unchanged by content hash.

Still required for live browsing: browser-session origin grants, CDP Fetch
interception and command/event multiplexing, per-page aggregate budgets,
redirect/subresource admission, session teardown wiring, real Chromium
integration tests, artifact installation and actual Codex tool invocation.
This foundation does not complete those requirements. Other operating systems,
desktop client acceptance, provider accounts and the broader PB-MCP migration
also remain open. No performance improvement or zero-overhead claim is made.
