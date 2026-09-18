# Desktop control request discovery

The installed desktop catalog contained all eleven tools, but Codex omitted
`pbremote_control_request` while constructing its model tool specification:
`failed to build tool spec: invalid number`. The actual wire schema represented
integer array constraints as `minItems: 1.0` and `maxItems: 2.0`. The Local Control
window therefore displayed **No control request**; entering the local code alone
could not create a pending request.

The reviewed transport boundary now emits exact integral schema numbers as JSON
integer tokens. It applies only to `inputSchema`/`outputSchema` in responses to a
correlated `tools/list` request. It preserves fractional numbers, booleans, strings
and tool-result payloads. It performs no permission changes, input operation,
retry or automatic approval. Runtime scope, expiry and event checks are unchanged.
The traversal permits 64 catalog tools and limits each schema to 4096 values and
32 levels; these are desktop catalog bounds, not PBLang source/program limits.

Source remains in the existing `.sapp` Python polyglot transport boundary.
No new dependency or standalone foreign product source was introduced. Replacing
this serialization boundary with PBLang still requires an exact wire-format
contract and matching client tests.

Validation: 240 maintenance/transport tests passed. New regression coverage
checks integer JSON token types, unchanged tool payloads, numeric boundaries,
malformed catalogs and traversal budgets. Frozen-package X11 acceptance checks
the actual catalog integer constraints before its locally approved input test.
The initial whole-package test correctly refused to replace an existing personal
desktop service; it was repeated after explicitly stopping that session.

The frozen update changes only `transport/desktop_guard.py` from its preceding
verified release. It contains 82 files, 34,657,790 bytes, with manifest SHA-256
`6b23bf87dd6e8dbc298b132a6918a3c831c57c8fc1ef6d2182210f53f41f8d1d`.
Other profile settings and enrollment are preserved. Existing connections cache
their catalog/process: reconnect the desktop MCP client after installation.
This document does not claim that a running model session refreshed its tools.

## Operator flow

1. Connect the updated `pb-mcp-desktop` profile.
2. The client calls `pbremote_control_request` with the required scopes and bounded
   duration/event count. Requesting does not grant control.
3. In **PB-MCP Local Control**, review the request, enter the private PB-MCP code
   in **Local unlock code**, and select **Approve displayed request**.
4. **Deny / revoke input** revokes input; **STOP** ends the session. Never send the
   code in chat, put it in MCP arguments, or use the system/root password.

The installed X11 profile covers the desktop, not one selected application.
Client/model labels are declarations, not authenticated identity. A separate
diagnostic client's approval does not authorize another client/connection.
