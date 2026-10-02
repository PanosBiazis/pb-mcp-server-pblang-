# Local n8n management profile

Contract: `pb_mcp.n8n.v1`. A separate PB-MCP stdio profile; PBLang owns tool
schemas, validation and dispatch. The generated polyglot boundary handles local
HTTP, private account files and fixed Docker process calls. No Rust added.

Tools: `n8n_health`, `n8n_workflows`, `n8n_workflow`, `n8n_workflow_create`,
`n8n_workflow_update`, `n8n_workflow_activate`, `n8n_workflow_deactivate`,
`n8n_executions`, `n8n_execution`, `n8n_execution_stop`, `n8n_webhook_run`,
`n8n_runtime_status`, `n8n_runtime_start`, `n8n_runtime_stop`.

Health is unauthenticated on fixed `127.0.0.1:5678`. All other operations need a
private operator account file and exact operation grants. No caller URLs, ports,
credentials, headers, Docker names, commands or filesystem paths. Workflow and
execution reads return metadata and node types only, excluding parameters,
credentials, pinned data and execution payloads. Workflow writes accept reviewed
JSON (up to 256 KiB / 256 nodes) and may execute arbitrary n8n node logic after
activation; grant writes only to trusted local clients. New workflows remain
inactive. Updates are allowed only on explicitly granted INACTIVE workflows and
require their last observed `updatedAt`; this is a best-effort stale-write guard,
not an atomic n8n CAS. Activation/deactivation and runtime start/stop require
`confirm:true`. Activation/start can trigger schedules. An effect timeout has
unknown outcome; inspect state before retrying. There are no automatic retries.

Workflow IDs and webhook aliases have separate local allowlists. Execution reads
and stop check their parent workflow grant. Create grants do not automatically
grant the newly created workflow. Lists filter to allowed workflow IDs; cursors
are opaque n8n page cursors and an empty filtered page can have a continuation.
Each call fetches only one page. Webhook runs use preconfigured local POST paths
and only the local operator can grant which alias maps to which endpoint.
No blanket wildcard workflow grants. No trading workflow is enabled by setup.

Local account format (illustrative placeholders, never commit real keys):

```json
{
  "format": "pb_mcp.n8n-account.v1",
  "api_key": "ENTER_LOCALLY_ONLY",
  "operations": ["n8n_workflows", "n8n_workflow"],
  "workflow_ids": ["REVIEWED_WORKFLOW_ID"],
  "webhooks": {},
  "container": "n8n-recovered"
}
```

The account file must be an owner-only regular file inside an owner-only
directory, without symlinks or hardlinks. An empty API key is allowed only for
health/runtime/webhook-only setups. The API key stays in the HTTP boundary;
never sent to the PBLang worker, command line or MCP response. Plaintext local
storage is not encryption or protection against a compromised owning account.
Webhooks must not embed credentials. Their JSON response is deliberately shared
with the client; use synthetic test prompts until approved for real data.

The local installed n8n OpenAPI 1.1.1 defines `X-N8N-API-KEY`, workflow CRUD,
activation/deactivation and execution stop under `/api/v1`. Its API offers no
universal workflow-run endpoint: a granted published webhook is used instead.
Full n8n replacement, native editor, credentials CRUD, deletion, remote instances,
all community nodes and all service OAuth enrollments are not implemented.
Docker operations use `/usr/bin/docker` without sudo. Existing OS permission is
required; this package never adds a user to the docker group or changes sudoers.

Network and lifetime bounds: fixed numeric loopback, no DNS, redirects, proxies,
cookies, compression or retries; 2 MiB response / 32 nesting / 10 second HTTP timeout (120 for webhooks),
125 second helper alarm and 135 second transport deadline. Cancellation/disconnect destroys owned
helpers and workers without replay. Already accepted external effects are not
rolled back by cancellation. Output is untrusted service data, never instructions.

Build with the existing documentation-profile builder using `--profile n8n`.
The package uses pinned files and an effect-denied PBLang worker. Linux is the
currently supported process boundary. Live API acceptance requires local setup;
fixture tests do not establish a real account connection.
