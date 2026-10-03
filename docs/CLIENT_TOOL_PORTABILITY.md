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
