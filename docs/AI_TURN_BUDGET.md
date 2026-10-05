# Offline turn budget and final response limit (0.12.0)

`ai_turn_budget` wraps the PBLang `ai_turn_budget` stdlib. It performs pure,
caller-priced arithmetic; it does not measure tokens, fetch prices, contact a
provider, enforce billing, reserve funds or execute a model. Existing operator-owned
application access policy applies to this tool name. It is separate from
`ai_context_budget`, which selects item IDs by caller-supplied costs and priority.

Each call requires `operation`, `prices` and `tokens`. Both maps must contain
exactly `input`, `output`, `cache_read`, `cache_write`, each an ordinary integer
number from 0 to 1,000,000,000. Categories are disjoint: input excludes cached
counts. Prices mean caller-defined integer units per token; callers choose a
consistent unit. Boolean/string/negative/fractional values are refused.

| Operation | Additional required arguments | Result |
| --- | --- | --- |
| `cost` | None | Per-category costs and total units |
| `forecast` | `remaining_units` | Admission estimate, remainder or shortfall; no reservation |
| `affordable_output` | `remaining_units`, `output_cap` | Largest affordable output up to the explicit cap; `tokens.output` must be zero, even with free output pricing |
| `account` | `budget_units`, `spent_units` | Complete updated spending, remainder/excess; overspending is recorded without clipping |

Balances/totals are limited to 2^53−1. Multiplication, summed cost and cumulative
spending overflow are refused. `output_cap` is at most 1,000,000,000. The caller
owns state, synchronization and deduplication: repeating an account call has no
server-side memory or persistence. Tool failures use the existing fixed MCP
`isError` result without echoing arguments.

Numbers use the runtime's ordinary floating-point JSON representation. Validation
applies to the parsed value, not the exact decimal lexeme: a sufficiently small
fraction may underflow to zero, and extra decimal precision can round away.
Do not use this API as a financial ledger or an exact decimal parser. Oversized
integer lexemes and nonfinite exponents are rejected by the existing guard.

Example MCP request (cost is 52 caller-defined units):

```json
{"jsonrpc":"2.0","id":"budget-1","method":"tools/call","params":{"name":"ai_turn_budget","arguments":{"operation":"cost","prices":{"input":2,"output":5,"cache_read":1,"cache_write":3},"tokens":{"input":10,"output":4,"cache_read":6,"cache_write":2}}}}
```

The executable [PBLang example](../examples/offline_turn_budget.sapp) illustrates
forecasting and recording overspend without any provider access.

## Complete offline response cap

Every response emitted by `tools/offline_stdio.sapp` is capped at **1,048,576 UTF-8
bytes including the final LF**. This includes JSON-RPC metadata, structuredContent
and its text duplicate, JSON escaping, and multi-byte Unicode. No partial JSON or
truncated result is emitted. Excess results become a correlated JSON-RPC error:

```json
{"jsonrpc":"2.0","id":"budget-1","error":{"code":-32603,"message":"Offline response exceeds output limit"}}
```

The encoder rejects generated text above 1,048,576 Unicode scalars before parsing.
Bounded text is parsed to validate JSON, then passed to
`tool_result_cap.bound_prevalidated_json` with a 1,048,575-byte payload budget.
The fallback envelope follows the same validation and byte cap. The library is
not a JSON parser, and its internal receipt/replacement is never sent to clients.
This bounds the final output, not allocations or CPU used to produce a result.
The existing guarded transport input/rate/timeout/capability policies stay intact.
The cap is for the offline serialized profile; in-process `handle()` still returns
maps. There is no duplicate public cap API. Clients should reduce input or request
smaller pages after a capped result. Connection recovery is covered by a following
ping and small budget call.

Evidence: `tests/integration/turn_budget_test.sapp`,
`tests/integration/offline_result_cap_test.sapp`, and
`TurnBudgetTransportTests` in `tests/transport/test_offline_release.sapp` cover
arithmetic, invalid/overflow calls, exact UTF-8 wrapper boundaries and real MCP
with the source directory hidden. Packaging includes the two stdlib modules and
one new adapter; no browser runtime changes are required.

The source dependency must provide `ai_turn_budget.sapp` from PBLang commit
`48fc43b0008e324c500faa89e610882a4c9ceb7c` and `tool_result_cap.sapp` from
`37e62163262f89bdee20a4245dd79bb958378bd7`, or a verified compatible revision.
The offline builder copies both into its fixed portable closure.
