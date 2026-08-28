# Resource ownership

## Authenticated organization context

The multi-user HTTP and MCP boundaries resolve every bearer credential in the
private IAM store. The server, not request JSON, selects the principal and
organization. Authorization answers whether that organization role may invoke
a tool; resource ownership separately determines which persistent state the
handler can access.

## Completed organization-isolated resources

The following surfaces use `src/resource_store.sapp` in multi-user mode:

- agent-bus reads, searches, inboxes, threads, aggregates, and writes;
- bounded agent inbox/topic waits;
- two-phase agent synchronization state and its bus notifications;
- agent-bus history replay; and
- effectful-dispatch audit admission/completion records, projected tool-call
  history, and the bounded raw `log_audit_query` view.

The resource context is created from the verified identity-store root and the
credential organization. Organization IDs are hashed into private namespace
names. Directory components are opened with the Linux directory-handle backend,
symbolic links are refused, directories are mode `0700`, resource files are
mode `0600`, writes are lock-serialized and atomic, and responses expose only a
logical `organization-private:/...` path.
Read-only opens verify held descriptors without applying `chmod`, closing the
previous mode/ctime mutation caused by permission protection. Ordinary reads
may still update access-time metadata under the host mount policy because the
backend does not request `O_NOATIME`. Creation and mutation paths retain
permission protection and verification.

Read-only/stateless agent helpers do not create an organization resource root.
Agent-bus append cost is proportional to the new UTF-8 batch rather than the
current journal size; it is lock-serialized but does not claim crash atomicity.
The audit journal uses bounded whole-window atomic replacement and rotates as
one bounded 1 MiB window, so successful effects require a durable completion
record before a success response. Records expose one stable, non-secret,
organization-bound pseudonymous actor in both `agent_id` and
`principal_fingerprint`, allowing the bounded query and history APIs to filter
consistently without correlating one principal across organizations. Reading
these records requires the distinct `audit.read` permission. Audit queries load only the
bounded 1 MiB journal and select the newest complete JSONL records within the
smaller response budget, so recent completion records are not hidden by an old
prefix.
Synchronization retains at most 128 state files and 4 MiB per organization,
with aggregate bytes recalculated for every state replacement;
expired or terminal states older than one day are removed while the sync lock
is held. Unsupported or unsafe filesystems fail closed.

Within that organization namespace, mutating agent calls are attributed to a
server-derived pseudonymous id bound to both authenticated principal and
organization. Caller-supplied `from_agent` values must match it. New scoped
sync state uses the v3 confirmation transcript, which binds the organization,
authenticated initiator, sync id, participant, snapshot digest, and deadline;
legacy direct/internal sync retains the v2 state contract.

Client arguments cannot provide `_resource_context`, `_bus_path`, `_path`,
`organization_id`, `tenant_id`, or `resource_root` to these scoped handlers.
Failure to create or verify the private store denies the operation; there is no
fallback to `.mint-mcp/agent-bus.jsonl`.
Authenticated multi-user calls also cannot use generic path/file arguments to
read `.mint-mcp` or `.pb-mcp-private`; specialized handlers must apply their
own organization policy. Direct/internal compatibility calls are unaffected.

## Compatibility mode

Direct PBLang calls and the legacy single-operator adapter retain project-local
state. That mode is useful for fixtures and existing local integrations but is
not multi-tenant isolation.

## Remaining global resource inventory

Complete product-level tenancy remains false. At minimum, these categories
still need reviewed organization adapters and negative tests:

Multi-user dispatch now fails closed before the generic handler cache for every
tool that is not positively classified as stateless or backed by an
organization-resource handler. Such unresolved/global tools are also omitted
from multi-user `tools/list`. Legacy direct single-operator calls remain
available; this gate prevents global compatibility storage from becoming a
cross-organization fallback.

- workspace scratch and temporary outputs;
- thinking/reasoning sessions;
- consensus and coordination stores outside the migrated agent sync state;
- code indexes and caches;
- debug traces and non-dispatch audit writers;
- project files, processes, external accounts, and remote-service resources.

Each migration must preserve legacy direct-call compatibility, reject
caller-selected ownership fields, use descriptor-confined storage, and prove
cross-organization read/write/delete denial through both `/call` and MCP
`tools/call`.

## Evidence

- `tests/semantics/pb_mcp_agent_tenant_isolation_contract_test.sapp`
- `tests/semantics/pb_mcp_identity_credentials_contract_test.sapp`
- `tests/semantics/pb_mcp_agent_bus_read_contract_test.sapp`
- `tests/semantics/pb_mcp_agent_write_contract_test.sapp`
- `tests/semantics/pb_mcp_agent_coordination_contract_test.sapp`
- `tests/semantics/pb_mcp_history_contract_test.sapp`
