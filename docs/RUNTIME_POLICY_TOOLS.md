# Runtime policy tools over the full MCP protocol

Two existing PBLang computations now have public functional contracts:
`pblang_resource_budget` and `pblang_resilience_policy`. Previously their direct
router calls worked, but full MCP calls were refused because the functional
registry classified them as missing. This closes those two admission gaps;
it does not add two new catalog names. The full catalog remains 715 names.

Both tools use caller-supplied data and fixed local library policy. They neither
measure the host nor execute the work they describe. Successful evaluation is
not authorization to allocate resources or start a job. They are classified as
stateless and require `tools.read` where organization authorization is used.

The installed offline profile remains 62 tools: these two are full-server source
changes and are not added to its fixed allowlist. A source test of the full MCP
server does not mean a client or deployed server has been upgraded.

## Resource admission calculation

`pblang_resource_budget` accepts an optional `profile` (default `untrusted`):
`interactive`, `batch`, `server`, `untrusted`, or `micro`. Optional `usage` is a
closed object of nonnegative finite numbers at most **1,000,000,000,000,000**.
Numeric strings, nulls, booleans, negative numbers and unknown keys are refused.
Fractional values are retained, for example a supplied `frame_ms: 1.5`.

The 13 known quantities are `elapsed_ms`, `memory_bytes`, `storage_bytes`,
`network_bytes`, `output_bytes`, `items`, `workers`, `allocations`, `locations`,
`frames`, `frame_ms`, `tokens`, and `restarts`. Only quantities with a limit in
the chosen profile participate in the evaluation. Missing usage is treated as
zero; an omitted profile limit does not establish a bound for that quantity.
Read `budget.limits` and `evaluation.checked_metrics` rather than assuming all
13 quantities are enforced by every profile.

The result includes the profile budget, supplied usage, remaining capacity,
percentages, violations, pressure, and suggested adaptive actions. A well-formed
request exceeding a policy limit is a successful tool computation with
`evaluation.allowed: false`, not a malformed-input error. At the exact limit,
admission may remain true with `critical` pressure. Pressure percentages are
floored, so a small excess can still have `critical` pressure; the authoritative
admission result is `evaluation.allowed` and the explicit violations.

For example, the `micro` memory budget is 65,536 bytes. Supplied usage of 65,537
returns a violation with excess 1. The `untrusted` network budget is zero, so one
supplied network byte is denied. No actual allocation or network operation occurs.

## Initial resilience policy

`pblang_resilience_policy` uses the same profiles, optional `started_ms` (integer
0..1,000,000,000,000,000; default 0), and optional closed `options`:

| Option | Accepted integer range |
|---|---:|
| `max_attempts` | 1..100 |
| `base_delay_ms` | 0..60,000 |
| `multiplier` | 1..16 |
| `max_delay_ms` | 0..300,000 |
| `timeout_ms` | 1..3,600,000 |
| `failure_threshold` | 1..100 |
| `recovery_ms` | 1..3,600,000 |
| `jitter_percent` | 0..50 |

Defaults come from the selected existing profile. For `untrusted`, max attempts
is 2 and timeout is 10,000 ms. The shared library raises `max_delay_ms` to at least
`base_delay_ms` and caps `failure_threshold` to `max_attempts`; these cross-option
normalizations remain visible in the returned policy. Individually out-of-range
public inputs are refused, not silently clamped by MCP.

The result contains the normalized policy, initial state and decision at the
supplied start time. It does **not** replay failures, read a clock, perform
retries, enforce deadlines, sleep, cancel work or operate a live circuit breaker.
The existing direct PBLang library/router API retains its earlier normalization
behavior; the public MCP contract is deliberately stricter.

## Errors and evidence

Malformed public arguments return JSON-RPC `-32602` with the fixed message
`tools/call refused: Invalid runtime policy arguments`. Unknown caller key names
and values are not echoed. Valid results include supplied numerical usage and
start time; treat these as potentially private operational data.

The shared schemas live in `src/runtime_policy_contract.sapp` and are reused by
the catalog and functional registry. Worker preflight uses the same validation.
No stdlib, runtime, dependencies, offline package or client configuration changed.

Run `examples/runtime_policy_review.sapp` for a small full-MCP example. Regression
coverage is in `tests/semantics/pb_mcp_runtime_policy_test.sapp`, the retained
resource-budget/resilience tests, and the real stream test
`tests/transport/test_runtime_policy.sapp`. Export the latter with
`pblang build-polyglot tests/transport/test_runtime_policy.sapp --out-dir OUTPUT`,
then run its generated Python entry with checkout root and PBLang binary paths.
The test launches `tests/fixtures/runtime_policy_stdio.sapp` with host effects
denied and checks numerical boundaries, fixed refusals, parse-error recovery,
structured/text result agreement and clean EOF exit.

The four other runtime names now have [separate public contracts](RUNTIME_STATUS_TOOLS.md):
metadata and health evaluation are scoped checks; machine-code/execution plans
remain explicitly plan-only. This does not qualify deployment or runtime execution.
