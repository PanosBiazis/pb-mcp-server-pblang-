# Live official documentation retrieval

The normal PB-MCP catalog/router now provides `documentation_sources` and
`documentation_fetch`. The first lists a fixed source catalog without effects.
The second performs one public HTTPS GET and returns an exact text slice with
a digest, provenance and continuation metadata. The implementation is original
PBLang; external project code was not copied or executed.

This is a functional local Linux adapter, tested through actual MCP protocol
dispatch. A separate opt-in two-tool Codex profile now provides retrieval with
verified cancellation and child-process cleanup; see
[DOCUMENTATION_PROFILE.md](DOCUMENTATION_PROFILE.md). The eight-tool offline
installation keeps its existing permissions. No public listener, tunnel, remote
deployment or provider account connection is needed.

## Sources and versions

| Source ID | Official source | Version policy |
| --- | --- | --- |
| `python-3.12-json` | [Python JSON](https://docs.python.org/3.12/library/json.html), reStructuredText source | Maintained 3.12 branch, not an immutable patch release |
| `python-3.12-sqlite3` | [Python SQLite](https://docs.python.org/3.12/library/sqlite3.html), reStructuredText source | Maintained 3.12 branch |
| `mcp-2025-06-18-transports` | [MCP transports](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports), Markdown source | Dated specification, not content immutability |
| `supabase-mcp-main` | [Supabase MCP](https://github.com/supabase/mcp), raw README | Moving `main` branch |
| `vercel-mcp-current` | [Vercel MCP](https://vercel.com/docs/agent-resources/vercel-mcp), Markdown source | Moving documentation |

The PBLang catalog and OS boundary independently contain the same five exact
targets; validation compares the two tables. Adding a source requires a code
change and review. Tool arguments cannot choose URLs, headers, credentials,
ports, proxies, request bodies, methods or local paths. Reading a provider's
documentation is not a connection to that provider's account/API.

## Calls and continuation

```json
{"name":"documentation_fetch","arguments":{"source_id":"python-3.12-json","max_chars":12000}}
```

The response includes `document:{id,library,version,title,text}`, `sha256`,
`response_bytes`, `total_chars`, `offset`, `next_offset` and `truncated`.
`document` can be passed directly to the existing `documentation_search` tool.
The source format remains plain Markdown/reStructuredText content, not rendered
HTML. Escaped markup and instructions can appear in documentation; clients must
treat it as untrusted data and render it as text. No parser follows links,
loads images, executes examples or grants permissions from returned content.

For each later page, send `offset: <next_offset>` and
`expected_sha256: <previous sha256>`. Every page re-fetches the source; a changed
digest fails before returning mixed-version text. There is no cache or automatic
retry. A maintained branch label is not a promise of exact patch compatibility.
The SHA-256 identifies fetched bytes; it is not an upstream publisher signature.

The caller may select 1–16,384 characters per page (12,000 default). The entire
document must fit 131,072 UTF-8 bytes. Offsets count Unicode characters, not
bytes, and exact EOF returns an empty final page. These are request budgets,
not compiler/language/project limits. Larger documents require future streaming
support or a separately reviewed source split; they do not silently truncate
into a successful complete document.

## Authority and transport

Public discovery can list sources. `documentation_fetch` is private in the
normal MCP catalog and requires an authenticated server-owned principal. Its
`open_world:true` annotation causes organization dispatch to require
`tools.execute`. An authenticated principal alone does not enable network access:
the local operator must explicitly set both `PB_NETWORK_PROFILE=local` (or
`lan`) and `PB_DOCUMENTATION_FETCH_ENABLE=1`. Unknown/public/restricted profiles,
missing or disabled capability fail closed. Internal CLI calls retain the
documented single-operator mode; they are not multi-tenant authentication proof.

The existing general network adapter currently refuses operation because
`linux_dirfs.available().ok` cannot verify the retained runtime's complete FFI
symbol contract. That gate was not relaxed. `transport/documentation_https.sapp`
is a temporary narrow OS boundary while the PBLang native boundary is incomplete.
PBLang runs the fixed system Python path with isolated imports, an empty
environment and an independent 20-second timeout (one-second kill grace).
The helper has no stdin data channel or configurable URL: only a validated source
ID. It never invokes subprocesses, writes response files, loads account tokens
or uses browser cookies. PBLang still owns catalog, arguments, capability,
pagination, SHA-256 and result construction.

The helper checks all DNS answers and refuses non-public/mixed answers, scoped
IPv6, excessive answers and unsupported families. It connects to one validated
address, checks the connected peer, uses system CA verification and the original
hostname, and requires TLS 1.2 or later. No redirects or retries are followed.
Compressed bodies and non-text media are refused. Duplicate/ambiguous framing,
invalid UTF-8, declared/actual oversized or incomplete bodies are rejected.
Body reads are at most 16 KiB; retained bytes never exceed the admission limit
plus one byte. HTTP header lines are limited to 8 KiB and 64 header lines by
the standalone helper. The total helper address-space limit is 128 MiB, not
reserved RAM; CPU limit is 15 seconds, descriptor limit 32 and core dumps are
disabled. The absolute outer timeout also contains libc DNS stalls.

No upstream text/error details are reflected in failure messages. Successful
requests do reveal the client's public network address to the official host,
which may log the GET. The Python interpreter and trusted source checkout are
not an OS filesystem sandbox or publisher-signed deployment. Do not expose this
internal runner through an arbitrary-code or unverified client profile.

## Reproduction and evidence

Build the actual package with its declared dependencies, then publish the
generated lock using PBLang's `tools/pblock.sapp`. The focused suites are:

- `tests/semantics/pb_mcp_documentation_test.sapp`: exact targets, Unicode/byte
  bounds, lossless pagination, digest mismatch, search interoperability, malformed
  input, response shape, detached records and no invocation on rejected input.
- `tests/semantics/pb_mcp_documentation_registry_test.sapp`: discovery, private
  fetch visibility, argument schema and permission classification.
- `tests/semantics/pb_mcp_documentation_default_deny_test.sapp`: separate child
  processes with missing, disabled, invalid, public and restricted capabilities.
- `tests/transport/test_documentation_https.sapp`: test-owned local TLS sockets,
  valid/invalid CA and hostname checks, exact GET, no cookies/credentials,
  redirects, response bounds, truncation, encoding and DNS policy.

The final clean dependency snapshot passed ten selected PBLang suites, including
catalog quality, integration catalog, security profile, protocol, existing
network validation, interop and knowledge registry. Ten touched PBLang files
passed lint (existing analyzer warnings remain). All 76 Python transport/build
tests passed. These results do not establish complete product/platform safety.

Run `tools/verify_documentation_live.sapp` only with the explicit capability.
It dispatches five real public GETs through the MCP handler and records only
source IDs, sizes and hashes. The verified byte sizes were 29,859 (Python JSON),
92,590 (Python SQLite), 14,161 (MCP), 8,088 (Supabase) and 15,710 (Vercel); these
are observations, not fixed upstream invariants. One additional real Python
JSON continuation passed with its prior digest. No EnterpriseOrg server was used.

`examples/documentation_fetch.sapp` demonstrates retrieval followed by local
ranking without printing the retrieved body. `tools/benchmark_documentation.sapp`
measures synthetic processing only: set `PBDOC_BENCH_BYTES=8192` or `131072`.
Two warmups and five fresh-process samples were compared against Python's
independent SHA-256 result. No network latency is included:

| Bytes | Elapsed median / p95 (s) | User CPU median / p95 (s) | Peak process RSS median / p95 (KiB) |
| --- | --- | --- | --- |
| 8,192 | 0.12 / 0.13 | 0.11 / 0.12 | 24440 / 24448 |
| 131,072 | 2.67 / 2.77 | 2.65 / 2.74 | 29348 / 29652 |

Elapsed samples were 0.13, 0.12, 0.13, 0.12, 0.12 and 1.75, 1.73, 2.67, 2.75,
2.77 respectively. p95 is the maximum of five; variation is substantial and
these are not general tail guarantees. Pure PBLang SHA-256 dominates larger
documents. No speedup, zero overhead, general RAM saving or GPU/NPU claim is
made. Whole-project docs ingestion, semantic retrieval, account adapters,
Windows/macOS transport and cancellable Codex network installation remain open.


### Existing router workload

A separate comparison used the same retained binary and clean dependency
snapshot, baseline commit `729c9f9` versus this change: 64 existing
`knowledge_graph_path` calls per fresh process, two warmups and five alternating
samples per profile. The graph had nodes `a,b`, one `a -> b` edge, and endpoints
`a,b`; every call checked success and distance 1. No network operation was made.
The measured loop was:

```pblang
let R = import("src/router.sapp");
for i 64 {
    let r = R.call("knowledge_graph_path", map{ nodes: ["a", "b"],
        edges: [map{ source: "a", target: "b" }], start: "a", end: "b" });
    if not r.ok or r.value.distance != 1 { throw "route parity"; }
}
```

| Profile | Elapsed median / p95 (s) | User CPU median / p95 (s) | System CPU median / p95 (s) | Peak RSS median / p95 (KiB) |
| --- | --- | --- | --- | --- |
| Previous | 8.43 / 8.96 | 5.41 / 5.72 | 3.08 / 3.20 | 123304 / 123404 |
| Current | 8.37 / 8.65 | 5.33 / 5.57 | 3.01 / 3.06 | 123624 / 123900 |

Elapsed samples: 8.36, 8.43, 8.39, 8.80, 8.96 before; 8.20, 8.37, 8.47, 8.65,
8.34 after. The roughly −0.7% median elapsed and +0.3% peak-RSS changes are
small relative to observed variation; no general speedup or resource saving
is established. An earlier exploratory run overlapped a Graphify refresh and
was excluded from this comparison. The reported run had no concurrently
started test, build or analyzer from this task.
