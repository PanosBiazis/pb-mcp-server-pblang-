# Provider metadata projection in PBLang

`src/service_projection.sapp` independently implements decoded-data projection
for Supabase projects/organizations and Vercel projects/deployments. Its API is
`project(operation, value)`; see `examples/service_projection.sapp`. It uses no
foreign block, network, account file, command or environment access.

Results have format `pb_mcp.provider_projection.v1`, detached projected items,
provider/operation, count and explicit untrusted-data provenance. Vercel results
include continuation and completeness information. `transport_verified` is always
false: processing an object does not verify its origin or TLS session.

## Contract

Only the four named operations are accepted. Supabase input is an array; Vercel
input contains projects/deployments and pagination. The retained legacy Vercel
project array is accepted without claiming completeness. Selected fields,
deployment state/project ID, unique IDs, pagination count and cursors are checked.
Unknown fields are omitted without copying them. Inputs are not mutated.

Existing metadata limits remain: 500 Supabase rows, 100 Vercel rows, 512 UTF-8 bytes
per selected field and 262144 aggregate text bytes. These are external response
limits, not language/program-size limits. Character length is checked before the
bounded character walk counts UTF-8 bytes without a temporary byte array. Errors
contain fixed descriptions, not provider content.

`service_projection_implementation.sapp` provides explicit lazy selection.
`open(true, "pblang")` selects the new module. A retained factory supplied under
`"polyglot"` must adapt to this decoded-data API. Disabled, unknown and absent
factories fail without execution or retries/fallback. Original HTTPS source is
preserved.

## Activation boundary

This is **not a wire decoder** or a new MCP permission. The installed services
transport still validates raw JSON before returning projected data. No raw
credentials or expanded grants were introduced.

PBLang f64 values cannot distinguish `1`, `1.0` and `1e0` after decoding. This API
checks mathematical integers in the exact nonnegative safe range. The retained
decoder also distinguishes integer token spelling: a decoded creation timestamp
`1.0` is accepted here, whereas the retained wire normalizer rejects that JSON
floating-point token. Raw byte/depth limits, duplicate keys including ignored
fields, integer-token preservation, credential reflection, transport evidence and
failure/performance parity must remain at the owning wire boundary. Calling this
function alone supplies none of those guarantees. An allowed name can still
contain sensitive text: projection is not a general secret detector or permission
to publish its output.

The HTTPS route is therefore **not switched** to this candidate. The selector
demonstrates source disablement for callers that own decoded data; OS/TLS blocks
remain. Self-hosted direct projection is tested, but its map-represented callable
factories remain unsupported by the strict selector.

## Existing-path memory correction

`services_core.sapp` previously constructed each field's UTF-8 byte array twice.
It now rejects obviously oversized text before allocation and measures admitted
fields once. Valid output, errors, response limits and four MCP grants are unchanged.

Linux x86_64 measurements against `0d4e5fbc11ce72da06ca7eeef6984a17ca3853eb`:

| Identical workload | Median CPU before / after | Peak RSS median before / after |
| --- | --- | --- |
| 1000 organization reads, 16 rows each | 102.304 / 80.198 ms | 17568 / 14512 KiB |
| Reject one 1048577-byte field | 21.971 / 4.403 ms | 50804 / 11804 KiB |

These are 21.6% less CPU / 17.4% less peak RSS for the first fixture and 80.0% /
76.8% less for the second. Two warmups and seven measured fresh processes per
variant alternated order, with identical input/output and startup included.
Raw observations, p95 (nearest rank), executed workload text, source and runtime
digests are in `bench/results/2026-09-20-services/`. Timing varied during the run.
No general compiler/network/GUI/disk/GPU/device speedup is claimed. These measure
the existing service core, not candidate-versus-Python projection performance.

Reproduce regular reads with `tests/integration/benchmark_services_core.sapp`
and that baseline. For the oversized case use the same isolated process/order
procedure with `bench/services_field_bound.sapp`; the JSON record embeds the exact
executed workload. Every OS effect except source imports was denied.

## Validation and remaining work

Focused contracts cover malformed types, missing fields, row/text/page boundaries,
duplicate IDs, all deployment states, safe integers, Unicode, detached results,
privacy and lazy selection. 96 frozen synthetic results match the retained
normalizer's projected data and the same 96 plus seven rejection cases pass the self-hosted frontend. These
are positive decoded-data comparisons, not malformed-wire parity. The self-hosted
test emits trusted fixture literals because its VM lacks `json_parse`; it does
not execute arbitrary provider text.

Existing service core/protocol/deployment suites pass. The 244 transport and
packaging checks pass. A new 16-file services release passes real stdio
initialization/listing/denial, missing-account cleanup and recovery. Its worker
also passes synthetic private-frame, Unicode, oversized-field refusal and
subsequent-success tests with OS effects denied. No provider was contacted or
credential read. Lint has no errors; exact-boolean guards and the intentional
NaN comparison retain style warnings.

The tested core update is installed in the existing local Codex services profile,
under manifest `19b17b577a786f10bc58935f37c90c6f24869baa7622271a2195705cfbb27a69`.
The account argument and all other profiles are preserved. The immutable runtime
is shared with the previous release by a verified hard link, reusing 33448472
bytes rather than storing another runtime copy. An already connected client
uses the new snapshot after reconnecting; no live desktop session was restarted.
Graphify's AST refresh completed; it does not establish semantic PBLang coverage.

Full foreign replacement, shared desktop broker, remaining Rust/AI features,
general error-preserving cleanup and wider platforms remain open. See
`REMAINING_IMPLEMENTATION_2026-09-19.md`.

With PBLang's self-hosted `str_to_bytes` dispatch present, the integration suite
also verifies 96 synthetic responses through the actual `services_core.sapp`
validator. This extends direct core compatibility; it does not replace the
service process/TLS boundary or supply a guest JSON parser. The separate PBLang
control benchmark measured +3.9% CPU and +0.8% peak RSS on an existing VM workload,
with variation; see PBLang's `docs/SELFHOST_UTF8_BYTES.md`. No new PB-MCP permission
or desktop restart is needed for this source-level compatibility change.
