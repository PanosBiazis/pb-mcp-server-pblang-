# Tool authorization

PB-MCP has two distinct execution modes.

## Multi-user mode

`handler_identity_authenticated` and the default non-legacy live server resolve
each bearer credential inside the private IAM store. Request JSON never chooses
the principal or organization.

Before dispatch, every non-identity tool receives one deterministic permission:

- `audit.read` for raw or projected effectful-dispatch audit readers;
- `tools.read` only when the canonical catalog positively marks the tool as
  read-only, non-destructive, and closed-world;
- `tools.execute` for destructive, open-world, unknown, and native-extension
  tools, plus any entry without complete read-only metadata.

The router verifies that the active principal has that permission in the
credential's immutable organization scope. A denial occurs before the dispatch
cache and before the owning handler can produce an effect. The same policy is
used by the MCP `tools/call` endpoint and the compatibility `/call` endpoint.

Identity tools retain their stricter operation-specific IAM checks. They are
excluded from the generic effectful-dispatch journal because that journal is
admitted before handler execution; recording identity operations there would
allow denied calls to rotate the bounded organization journal. Identity state
still carries revision and actor metadata, but a dedicated post-authorization
identity audit journal remains separate future hardening.

## Legacy and internal mode

The static-token compatibility adapter and direct in-process test calls do not
carry a persisted organization store. They retain the existing single-operator
behavior and must not be described as multi-tenant isolation.

Production multi-user deployments should use persisted identity credentials,
not a shared bearer token.

## Fail-closed behavior

- Unknown tools require `tools.execute`.
- Missing principal or organization context in multi-user mode is denied.
- Viewer roles can call catalog-confirmed read-only tools but cannot call
  effectful tools or organization audit readers. `audit.read` remains limited
  to organization admins and owners by the shared IAM policy.
- Caller-supplied principal or organization fields do not alter server-owned
  authentication context.

Effectful agent-bus and synchronization calls also receive a stable,
organization-specific agent id derived from the authenticated principal. A
caller may omit `from_agent` where the tool permits it or repeat that exact id,
but cannot attribute messages, handoffs, questions, or synchronization to a
different principal. Responses publish `authenticated_agent_id` so clients do
not need to reproduce the derivation. Direct/internal compatibility calls keep
their caller-selected labels.

## Remaining boundary

This gate authorizes the tool action at the organization level. Handlers that
operate on organization-owned resources must additionally enforce resource
ownership using descriptor-confined storage or another reviewed resource
adapter. Organization permission alone is not proof that an arbitrary path,
session, process, or external account belongs to that organization.

Agent-bus reads/writes, agent waits, synchronization state, and agent/audit
history now use a server-created organization resource context in multi-user
mode. The context is derived from the verified credential, stored below the
private identity root, and never selected by request JSON. Missing or unsafe
private storage is denied without falling back to the legacy project bus.

This is a narrow completed boundary, not complete product tenancy. Workspace
scratch, thinking sessions, consensus state, code indexes, debug traces, and
other stateful stores still require the same migration before
`project_resource_storage_isolated_per_organization` can become true.

Regression evidence is provided by
`tests/semantics/pb_mcp_identity_credentials_contract_test.sapp` and
`tests/semantics/pb_mcp_agent_tenant_isolation_contract_test.sapp`.
