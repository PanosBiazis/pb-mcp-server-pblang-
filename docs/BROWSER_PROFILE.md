# Isolated local browser MCP profile

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

The `browser_inspect_html` tool now renders caller-provided HTML in a fresh
Chrome Headless Shell instance and returns the real accessibility tree and
selected performance metrics. The PBLang core validates requests, drives the
request-bound CDP sequence and normalizes results. Optional screenshots and the current
polyglot source layout are documented in [BROWSER_IMAGES.md](BROWSER_IMAGES.md). `browser_protocol.sapp` exposes it
through MCP; Python remains the temporary OS/process and framing boundary.

The same profile also exposes `browser_session_open`, `browser_session_step`,
`browser_session_close` and read-only `browser_session_view` for retaining and
observing a page across requests. See
[BROWSER_SESSIONS.md](BROWSER_SESSIONS.md) for revision handling and expiry.

When the local launcher has explicit `--origin=https://example.org` grants,
it also exposes `browser_visit_url` for a fresh HTTPS page and
`browser_session_open_url` for a retained page using the existing step/close
tools. The granted catalog has seven tools. The browser remains
network-isolated; the separate [HTTPS mediator](BROWSER_NETWORK.md) fetches only
granted resources. With no origin flags, the catalog has five tools and
HTML rendering gains no external network access.

This profile is installed locally as `pb-mcp-browser` in Codex. It uses stdio
and needs no OpenAI API key, public listener or tunnel. The offline,
documentation and desktop profiles retain their settings. The current
conversation's tool inventory may need a Codex reload to expose the new tool;
registration and direct calls through the exact configured command were tested.
ChatGPT connection is not part of this local installation.

## Use and behavior

Example MCP tool arguments:

```json
{"html":"<h1>Preview</h1><button>Continue</button>","width":1024,"height":768,"javascript":false}
```

JavaScript defaults to disabled. Explicit `javascript: true` runs page code only
inside the isolated browser. Each `browser_inspect_html` call owns a new blank target and temporary
profile. There is no caller URL, arbitrary CDP method, existing browser profile,
account credential or desktop-control argument. Rendering does not wait for
arbitrary timers or asynchronous page activity to settle.

The normalized result excludes raw browser handles, CDP `node.value` fields and URL
fields. Accessible names remain untrusted page content, not instructions. A
page can place sensitive text into its own labels, and Chromium can expose input,
textarea and contenteditable text through accessibility names. Raw CDP value-field
omission does not provide universal secret redaction. Results now use
`cdp_value_fields_returned:false` and
`accessibility_names_may_contain_form_values:true` in place of the ambiguous
`form_values_returned:false`; see the
[response-field migration](BROWSER_INSPECTION.md#internal-contract). Callers should
supply only intended HTML.
See [BROWSER_INSPECTION.md](BROWSER_INSPECTION.md) for the core result contract.

Optional ordered input actions are documented in [BROWSER_ACTIONS.md](BROWSER_ACTIONS.md).

## Containment and lifetime

Linux x86-64, a working systemd user manager/cgroup v2, bubblewrap, user
namespaces and the required runtime/fonts are currently mandatory. Unsupported
hosts fail closed; no relaxed fallback starts. The engine is mounted read-only
alongside system runtime/fonts. No personal home, external disk, desktop socket,
host browser profile or credentials are mounted. Network and mount namespaces
are separate from the host, and Chromium's own sandbox remains enabled. CDP
uses inherited private pipes, without a listening debugging port.

The worker now has a hard 768 MiB virtual-address limit for validated screenshots and denies filesystem,
network, HTTP, exec, FFI, spawning, environment, SQLite and graphics effects.
The Python guard has a 512 MiB soft virtual-address limit. Its hard address-space
limit stays unlimited so the contained browser can reserve Chromium's larger
virtual address space. That soft limit is lifted only inside the browser
namespace, after cgroup admission; it is not a physical-RAM guarantee for the
guard. The browser's entire scope has a verified 768 MiB physical-memory limit,
zero swap, 256-task limit and one-CPU quota. The private profile uses a 128 MiB
temporary filesystem. Core dumps are disabled throughout.

There is one active request per connection, a 20-second request deadline and a
25-second stateless browser-scope fallback lifetime. Retained sessions instead
have 30-second idle expiry and a 300-second absolute/scope lifetime. Cancellation, disconnect, SIGTERM
and parent death terminate the owned worker/browser. Stop is serialized and
idempotent. Stateless success and explicit session close wait for cleanup;
retained open/step success confirms that the page is kept. An inactive systemd status
alone is insufficient when the observed cgroup remains populated. Tests also
check that observed descendant PIDs disappear. SIGKILL cleanup relies on parent
binding, bubblewrap lifetime and the scope deadline rather than Python finally
handlers. No automatic effectful retry occurs.

The guard bounds incoming frames before JSON parsing to 2 MiB, CDP frames to
4 MiB, cumulative CDP reads to 32 MiB and events to 1,024. It independently checks
the exact inspection sequence (eleven commands, or twelve with a screenshot), plus the admitted input commands and binds target, frame, session, HTML,
viewport and script policy to the original request. HTML is at most 262,144
UTF-8 bytes and the output has separate tree/text/depth bounds. These are
capability-specific inspection budgets, not general PBLang compiler/application
size restrictions. Larger/live applications require a separate, reviewed
inspection contract rather than silently removing containment.

## Engine and code admission

`"$PB_MCP_MAINTENANCE_DIR/install_browser_engine.py" NEW_DIRECTORY` stages the official current
Stable Linux64 Chrome Headless Shell. It uses fresh fixed-origin metadata,
verified HTTPS, no redirects or environment proxy, and the exact versioned
Google artifact URL. It never executes the downloaded engine. The installer
bounds metadata, archive, central-directory allocation, member count, expanded
bytes and total installation time. It rejects duplicate/traversal/symlink and
special-file entries, checks member lengths/CRC, creates SHA-256 records and
atomically publishes an owner-only frozen directory without replacing an
existing destination. Metadata/download parsing also has a whole-process
300-second deadline; the CLI caps its own address space and disables core dumps.

Code and engine have separate manifest pins in the local configuration. Every
startup verifies the closed code inventory and all declared engine members,
permissions, sizes and hashes before starting workers. The observed engine
version must match its admitted manifest. A locally selected hash pin is not an
upstream publisher signature and does not defend against an attacker controlling
the same account. System runtime/font dependencies are not individually pinned.
The installer uses fixed HTTPS origins but does not claim DNS-address pinning.

Engine updates are explicit: stage a new current Stable candidate, inspect its
provenance, run acceptance, then update the selected pin. The installer neither
replaces the active engine nor silently changes Codex settings. There is no
background security-update monitor or startup expiry gate yet; engine freshness
must be checked before continued use of untrusted pages.

Code packaging is separate:

```sh
python3 -I -B "$PB_MCP_MAINTENANCE_DIR/build_browser_release.py" NEW_CODE_DIRECTORY
python3 -I -B "$PB_MCP_MAINTENANCE_DIR/verify_browser_mcp.py" CODE_DIRECTORY ENGINE_DIRECTORY
```

These commands do not modify Codex configuration. The installed config has a
private backup and receipt outside the repository. No machine paths, account
configuration or downloaded engine binaries are committed here.

## Initial profile evidence, 2026-09-18

- 105 transport/packaging tests passed, including 19 browser admission, command
  policy, cleanup and repeatable-package checks.
- Two PBLang browser suites passed with runtime effects denied. Four changed
  PBLang files passed lint, with existing analyzer/style warnings; twelve Python
  files passed syntax validation. The dependency-free code closure built and
  its lock contains no local dependency roots.
- Eight real-browser cases passed against the installed pinned release: script
  policy/catalog, malformed input followed by a valid call, active and immediate
  cancellation, deadline, EOF, SIGTERM and SIGKILL. The deadline case uses a
  test-only shorter deadline; the other seven use the exact configured command.
- Chrome for Testing `153.0.8010.52` was selected from official Stable metadata.
  The engine payload is 287 files / 272,373,345 bytes; the code payload is 14 files
  / 33,505,702 bytes, including the retained PBLang executable. Together this is
  approximately 291.7 MiB, excluding manifests/filesystem overhead. The engine
  download archive is removed after staging. No disk-space saving is claimed.
- No personal profile or unknown scanned project code was executed. No EnterpriseOrg
  server was used; unrelated workspace changes were preserved.

A small repeated acceptance workload used two warmups and five measured runs,
with a fresh guard and browser per run and warm filesystem caches. Median / p95
(nearest rank) wall times were 274.7 / 281.3 ms for initialization, 356.2 / 402.1 ms
for rendering plus scope cleanup, and 636.7 / 689.7 ms for the complete process
lifetime. This is a local cost observation, not a before/after optimization
benchmark. Five samples do not establish a reliable tail-latency distribution;
aggregate CPU/RAM and other machines remain unmeasured.

The browser remains a third-party native engine. PBLang-native runtime/FFI
migration, live navigation with network authority, actual Windows/macOS/other
platform acceptance, desktop actions from Codex and real provider-account
acceptance remain open. This is not full PB-MCP or PBLang 1.0.0 completion.

## Response metadata migration

The latest [response policy report](BROWSER_RESPONSE_POLICY.md) records the
24-file local artifact, 229 transport/packaging checks and 32 real-browser cases.
The pure PBLang candidate is explicitly selectable in source but excluded from
the installed browser artifact because its sustained-load performance gate has
not passed. The retained polyglot source and the previous installed release
remain available. This does not complete the broader library/runtime migration.

## Sources

- [Official Chrome for Testing availability](https://googlechromelabs.github.io/chrome-for-testing/)
- [Official versioned-download metadata](https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json)
- [Chrome DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/)
