# Research observations in relative-time windows

`research_windows_review` computes a bounded descriptive review of observations
already supplied by the caller. The tool calls PBLang's canonical
`research_windows.review(spec, rows, grid)`, which reuses `research_observations`,
`units.convert_checked` and the shared sample-series mean. There is no separate
MCP mathematical implementation.

The tool accepts exactly one required `review_json` string, limited to 262,144
UTF-8 bytes. Strict JSON admission rejects duplicate keys, unknown document
fields, depth above 8, more than 4,096 items or 8,192 lines. The parsed document
has exactly `spec`, `rows` and `grid`. Unknown fields are rejected at every level.

| Input | Exact contract |
| --- | --- |
| `spec` | Exactly `value_unit`, `summary_unit`, `value_mode`, `time_unit`, `timebase`. Unit symbols must be supported by the shared PBLang unit catalog, at most 16 characters, and value/summary categories must match. `value_mode` is `absolute` or `difference`; `time_unit` must be a time unit; `timebase` is `relative`. |
| `rows` | Array of 0–256 records, each exactly `{subject,time,value}`. `subject` is a caller-assigned integer slot 1–64, not an identity. `time` is finite 0–1e9 in `spec.time_unit`. `value` is null for missing, or finite −1e9 to 1e9 in `spec.value_unit`; converted values must also remain in that range. |
| `grid` | Exactly `{start,duration,count}`. Start is finite 0–1e9; duration is finite, greater than zero and at most 1e9; both use `spec.time_unit`. Count is an integer 1–32. |

Every observation validates before partitioning, including observations outside
the grid. Each subject's times must increase strictly in supplied row order after
conversion to seconds. Normalized times/edges stay within 0–1e12 seconds. Grid
edges use normalized start plus index times normalized duration and must advance
at floating-point precision. Incompatible units, absolute temperatures below
absolute zero, conversion overflow/underflow, malformed rows and ambiguous
ordering reject the entire review; no partial counts are returned.

Windows include the left edge and exclude the right edge. An observation exactly
at the last edge is counted in `after_rows`. There is no tolerance, rounding,
resampling or inferred sampling cadence. Per-window states are `empty` (no supplied
rows), `all_missing`, `partial` and `observed`. Observed means that every supplied
row has a value; it does not certify complete sampling. Means are per observed
row, excluding nulls, without imputation, time weighting or subject weighting.

The response preserves the shared `pblang.research-window-review.v1` result:
overall method/summary, per-window metrics, relative grid boundaries,
before/included/after counts and state counts. It adds
`data_source:"caller_supplied"`, `authoritative:false`, `effects_performed:false`,
`permission_granted:false` and `native_pblang:true`. No raw rows, subject slots or
individual observation times are returned. Relative grid boundaries and aggregate
measurement statistics are returned and may still disclose sensitive information,
especially for single-observation windows; `safe_to_log:false` is preserved.
This is not anonymization, scientific validation or an authorization token.

The tool performs no filesystem/network/device access, acquisition, monitoring,
model call or persistence. It does not verify caller origin alignment, clock
accuracy, expected cadence, subject identity, independence or scientific validity.
All corresponding shared flags remain false. Host/client storage or logging is
outside this tool; avoid supplying observations that the chosen host may not hold.

Malformed requests produce fixed diagnostics without input keys, values or raw
JSON. The full server redacts this tool's schema diagnostics as well as handler
failures; the offline server returns its generic tool input error. Protocol-level
errors can reject a malformed outer request before dispatch. The functional
registry marks the tool `complete` for the implemented descriptive computation,
not for acquisition, monitoring or scientific validity.

## Runnable examples

From a prepared repository, this prints a synthetic example with all four window
states, Fahrenheit-to-Celsius conversion and an excluded final boundary:

```sh
pblang run examples/research_windows.sapp --allow-all
```

For MCP, send this single-line JSON-RPC frame after initialization. It reviews one
synthetic 25 cm observation in a two-second window and returns a 0.25 m mean:

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"research_windows_review","arguments":{"review_json":"{\"spec\":{\"value_unit\":\"cm\",\"summary_unit\":\"m\",\"value_mode\":\"absolute\",\"time_unit\":\"s\",\"timebase\":\"relative\"},\"rows\":[{\"subject\":1,\"time\":1,\"value\":25}],\"grid\":{\"start\":0,\"duration\":2,\"count\":1}}"}}}
```

## Integration and verification

The same module is registered in the full catalog/router/functional registry and
the fixed offline protocol. Offline package version 0.8.0 advertises 28 tools and
includes the four shared research/unit/sample modules in its fixed 48-file
inventory. Its existing worker effect denials remain in force.

`pb_mcp_research_test.sapp` compares every shared result field, checks all four
states, units, boundaries, maxima, schema/JSON rejection, unchanged inputs,
detached output and privacy. `pb_mcp_research_registry_test.sapp` checks
direct/router/full/offline parity and fixed full-protocol errors.
`ResearchWindowsTransportTests` in `tests/transport/test_offline_release.sapp`
builds an owned source snapshot, removes it, and performs real MCP
initialize/list/call/recovery through the frozen guarded release, with an empty
worker environment. The whole host filesystem is not hidden by that test.
The test can retain its verified candidate at `PB_RESEARCH_RELEASE_CANDIDATE`
for a subsequent separately authorized installation. It never installs the
candidate or changes client settings. Other platforms require separate runtime
and transport qualification.
