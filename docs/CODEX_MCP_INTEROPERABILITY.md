# Codex MCP integer interoperability — 2026-09-18

The retained PBLang runtime serialized request IDs as JSON doubles (`0.0`).
Direct Python launch tests accepted those IDs because `0 == 0.0`; the actual
Codex MCP client did not accept the wire representation. Startup therefore
failed even though direct JSON request/response tests passed.

The stdio and desktop boundaries now emit integer tokens for envelope IDs and
error codes. String IDs remain strings. Tool-result numbers, nested IDs and
text remain unchanged. Invalid fractional, boolean, nonnumeric or out-of-range
error codes are refused instead of rounded. The existing ID range, output
budgets, deadlines, permissions, cancellation and approval behavior remain.

For normal sorted success envelopes, the stdio guard replaces just the first
ID scalar after decoding and validating that exact response. It copies the
remaining bytes without re-serializing tool data. Other key orders and error
responses use the general encoder. Output size is checked after either path.
The desktop boundary already serializes its private worker envelope into a
separate public response, so it canonicalizes fields at that existing step.

## Actual client acceptance

`tests/integration/verify_codex_mcp.sapp` exports a maintainer-only polyglot
verifier. It starts the installed Codex app-server client, initializes that
client, and asks for MCP server inventory. It disables unrelated MCP profiles,
apps and plugins for that invocation and supplies explicit PB-MCP test
launches. It does not change saved configuration, create a thread, call a
model/tool, send credentials, or grant desktop control. Account-backed service
discovery does not prove an account call succeeds.

The baseline offline installation failed this check. With `codex-cli 0.147.0`,
all five corrected candidate profiles passed real client discovery:

| Profile | Discovered tools | Local installation |
| --- | ---: | --- |
| Offline | 8 | Enabled |
| Documentation | 2 | Enabled |
| Browser | 6 | Enabled, operator origin grants preserved |
| Desktop | 6 | Enabled, local enrollment preserved |
| Services | 3 | Disabled until provider account setup |

The four enabled installed profiles total 22 tools. A separate fresh client
acceptance run checks these exact configured commands. This does not prove
that an already-running conversation has refreshed its tool inventory, or
that a model has issued a desktop/browser action. Restart/reload behavior is
distinct from a successful new client connection.

Reproduce from the repository, using new private output paths. The launch JSON
maps selected `pb-mcp-*` names to their explicit local `command`, `args`, optional
`env`, and positive `expected_tools`. Do not put provider tokens in this fixture.

```sh
pblang build-polyglot tests/integration/verify_codex_mcp.sapp --out-dir "$PB_CLIENT_OUTPUT"
python3 -I -B "$PB_CLIENT_OUTPUT/verify_codex_mcp_unnamed.py" "$PB_LAUNCHES_JSON"
```

## Regression and runtime checks

The final transport/packaging suite passed 209 tests. New regressions cover
integer-token compatibility through a real child process, zero/negative/large
IDs, string/Unicode IDs, invalid error codes, exact preservation of payload
bytes, alternate envelope layouts and unchanged nested numeric values.

All 31 real Chromium acceptance cases passed against the final optimized
package. The frozen desktop package passed synthetic X11 capture/input, local
approval, one-event quotas, Stop, signal/EOF cleanup, and contained-service
restrictions. The desktop verifier now checks ID types rather than numeric
equality alone. Its synthetic enrollment is separate from personal enrollment.
The personal enrollment file was not read or changed by this work.

## Encoding cost

The committed [raw samples](../bench/results/2026-09-18-mcp-integers/encoding.json)
come from `tests/integration/benchmark_mcp_encoding.sapp`: three warmup
iterations, seven independent process samples per variant, 25 iterations per
sample, alternating variant order. Both variants receive identical bytes and
their decoded tool payload hashes must match. CPU excludes module startup;
RSS includes the isolated Python benchmark worker. Transport, PBLang tool
execution, Codex, Chromium and desktop UI memory are excluded.

The original generic-order workloads are retained alongside separate sorted
envelopes matching the retained runtime. Values below are CPU milliseconds per
response (median / p95) and peak RSS KiB (median), measured after other owned
test jobs had finished:

| Envelope/workload | Before CPU | After CPU | Before / after RSS |
| --- | ---: | ---: | ---: |
| Sorted initialize | 0.0051 / 0.0058 | 0.0089 / 0.0100 | 17952 / 17952 |
| Sorted 4096 numbers | 1.7166 / 1.8147 | 1.6708 / 1.8825 | 17952 / 17972 |
| Sorted 1 MiB text | 1.0112 / 1.1279 | 1.5784 / 1.6488 | 21596 / 22752 |
| Generic initialize | 0.0047 / 0.0053 | 0.0087 / 0.0090 | 17952 / 17952 |
| Generic 4096 numbers | 1.0980 / 1.1232 | 2.3161 / 2.6004 | 17952 / 17952 |
| Generic 1 MiB text | 0.6324 / 0.6531 | 2.8766 / 3.0417 | 21676 / 24848 |

The sorted 1 MiB response adds about 0.57 ms of measured CPU and 1.13 MiB of
peak worker RSS. Generic envelopes pay a larger re-encoding cost. This is a
compatibility correction with a cheaper common path, not a general speedup or
zero-overhead claim. Seven samples do not establish reliable tail latency.
The baseline's faster forwarding was incompatible with the tested client.

```sh
pblang build-polyglot tests/integration/benchmark_mcp_encoding.sapp --out-dir "$PB_ENCODING_OUTPUT"
python3 -I -B "$PB_ENCODING_OUTPUT/benchmark_mcp_encoding_unnamed.py" "$PB_BASELINE_GUARD" "$PB_CANDIDATE_GUARD"
```

## Remaining scope

Model-issued actions from the running Codex conversation, provider-account
enrollment/live calls, authenticated browser workflows, broader master-control
and idea migration, and non-Linux platform acceptance remain separate work.
ChatGPT integration remains deferred by the user. These checks do not establish
general production readiness or universal platform safety. No EnterpriseOrg server,
external account token or read-only `sw` project was used or modified.

The existing PBLang polyglot extractor counts literal braces in foreign source;
the scalar prefix uses an escaped opening brace to remain compatible. A general
foreign-language-aware extraction implementation remains a PBLang follow-up.
