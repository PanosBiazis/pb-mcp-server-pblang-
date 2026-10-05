# Portable agent contracts

PB-MCP exposes ordinary MCP tools, not private APIs from Codex, Claude or
Antigravity. A client that connects to the offline deployment can discover the
same declared schemas. This does not prove equal model behavior, permissions,
approval UI or live tool availability in every client/version.

Do not describe generic editing, terminal commands, subagents or MCP as absent
from Antigravity: its official documentation already describes those abilities.
The useful additions here are narrower, reusable contracts:

| Contract | What is executed | What is not provided |
|---|---|---|
| `diagnostics_compare` | Exact-ID comparison of two bounded caller diagnostic snapshots | Compiler execution, verified issue identity, proof that absent issues were fixed |
| `text_edit_preview` | Exact original-source range checks and candidate text composition | Filesystem reads/writes, fuzzy patch syntax, TOCTOU-safe publication |
| `ai_acceptance_check` | Revision-bound comparison of required checks with caller observations | Test execution, authenticated evidence, proof of correctness |
| `ai_rag_context` with `query_window` | Literal relevant-window selection with original scalar citations | Neural retrieval, answer generation or truth verification |
| Existing workflow/evidence/memory tools | Bounded dependency, citation and process-session operations | Client-internal conversation control or durable multi-user memory |

The existing full server also contains separate private filesystem/Git/diff
operations. Their presence in source does not grant authority in the restricted
offline deployment. Adding an offline helper must not silently enable them.

## Client acceptance

For each chosen client, establish the installed package identity, initialize,
inspect tools/list, run a synthetic successful call and a malformed call, then
close the test connection. A shared launch configuration is only configuration
evidence. Existing sessions may retain an older process until reconnected.
Use separate processes for distinct clients/users when session memory is enabled.

Native conversation history, desktop panels, provider-specific subagent runtimes,
account limits and approval systems need supported host integrations. This
release does not emulate them or claim complete feature parity.

See [Antigravity tools](https://antigravity.google/docs/sdk/tools/),
[CLI reference](https://antigravity.google/docs/cli/reference) and
[MCP integration](https://antigravity.google/docs/mcp) for the documented client
surface. Product documentation changes; local installed-client acceptance remains
a separate requirement.

## Combined discovery and client acceptance

`src/client_acceptance.sapp::review` is a pure source-library helper. It combines
`catalog_snapshot.review` with the existing revision-bound `ai_acceptance_check`
contract; it is **not** a new public MCP tool, installed launcher or transport
client. Existing tool names/schemas remain unchanged. Import it from PBLang and
pass exactly:

- `revision`: the target opaque revision, using the acceptance contract's
  1..64 ASCII identifier rules. A verified package manifest hash is a useful
  caller convention, but the helper does not authenticate that binding.
- `discovery`: exactly `{revision, transcript}`. The transcript is the existing
  complete MCP 2025-06-18 snapshot input. At least one `required_tools` name is
  mandatory; existing pagination, correlation, schema-metadata and quota checks
  apply. Empty or omitted required-tool coverage is refused.
- `observations`: up to 255 existing `{check, revision, status}` records. The four
  required check IDs are `initialize`, `successful_call`, `malformed_call`, and
  `connection_closed`. Status is `passed`, `failed`, or `inconclusive`.

The helper reserves a fifth check ID, `catalog`, generated from discovery.
Caller-supplied `catalog` observations are rejected as duplicates, even when
stale. A compatible catalog at an older revision produces a stale check; missing
required tools produce a failed check. Incomplete discovery is refused rather
than treated as a complete catalog with absent tools. Missing, stale, failed or
inconclusive required observations all prevent `ready`.

The result retains acceptance counts/statuses and adds catalog counts, coverage
and missing required names. It omits descriptions, schemas, cursors and tool
result bodies. `safe_to_log:false` still applies because revisions and tool names
can be private. Input is not mutated; no discovery, tool call, check execution,
package authentication, evidence authentication or permission grant occurs.
`client_integration_verified:false` remains explicit even when `ready:true`:
readiness describes the supplied declarations, not independent attestation.

The caller must perform and validate the four checks, including correlation,
expected successful output, the expected malformed-input refusal and clean
connection closure. A single successful smoke call does not establish every
tool's behavior. Supply `connection_closed:passed` only after closing the tested
connection. A refreshed package/discovery needs observations for that same
revision; already-running clients may still retain older processes.

See `examples/client_acceptance.sapp` for a synthetic stale-discovery refusal and
`tests/semantics/pb_mcp_client_acceptance_test.sapp` for coverage, lifecycle,
revision, duplicate, metadata-privacy and boundary cases. Native direct and
isolated source-hidden tests do not establish Codex/Antigravity UI integration,
on-demand tool injection, configuration changes, or universal client parity.

## Offline public tool: `mcp_client_acceptance_review`

The cycle13 wrapper exposes the source helper through ordinary `tools/list` and
`tools/call`, and through the existing catalog, functional registry and stateless
router. There is one additive descriptor; existing tool contracts are unchanged.
A prepared package includes the helper and wrapper, but source publication alone
is not proof that a client's active process has loaded the new tool. Reconnect or
activation belongs to the operator, not this review operation.

The `arguments` shape is exactly the library input documented above. The public
schema requires `discovery.transcript.required_tools` with 1..128 unique names and
limits caller observations to 255. `catalog` is reserved for the internally
computed observation. Required check IDs remain `initialize`, `successful_call`,
`malformed_call`, `connection_closed`; missing and stale observations block ready.
No new optional grants or live-probe mode exist. The operator's existing app
access policy still controls visibility and calls; non-object arguments are
rejected by that gate before dispatch. Malformed admitted tool inputs produce
the existing fixed `Invalid or unsupported tool input` result, without echoing
private observations or cursors. The standard final-response cap still applies.

`examples/client_acceptance_tool.sapp` demonstrates stale discovery through the
offline protocol using synthetic observations. Transport acceptance instead
opens a real probe connection, validates successful/malformed RAG calls, closes
it, and submits the captured discovery and observations through a separate
review connection. That test establishes the tested stdio behavior, not evidence
authentication, UI integration, model tool recall or automatic on-demand injection.

Results retain `safe_to_log:false`, `checks_executed:false`,
`evidence_authenticated:false`, `effects_performed:false`,
`permission_granted:false`, `client_integration_verified:false`, and
`package_identity_authenticated:false`, including when `ready:true`.

A descriptor-byte comparison with the previous 45-tool catalog is a bounded
context-cost proxy only. Adding this tool increases discovery payload size; it
must not be described as token savings or proof that a client model remembers
or selects the tool. Existing descriptions/schemas are compared independently
of catalog insertion order.
