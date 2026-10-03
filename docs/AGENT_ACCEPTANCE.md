# Revision-bound acceptance checking

`ai_acceptance_check` compares declared required checks with caller-supplied
observations for an exact revision. It helps a person or model avoid treating
missing, stale or inconclusive results as a completed verification step.
It does not execute tests, inspect revisions, read files, contact services,
authenticate evidence or establish that any check actually ran.

Input is exactly:

```json
{
  "revision": "revision2",
  "required": ["unit", "integration"],
  "observations": [
    {"check": "unit", "revision": "revision2", "status": "passed"},
    {"check": "integration", "revision": "revision1", "status": "passed"}
  ]
}
```

The example returns `unit:passed`, `integration:stale`, and `ready:false`.

## Exact contract

- Revision and check IDs are opaque, case-sensitive strings of 1–64 ASCII
  characters from `[A-Za-z0-9_.:-]`. They are not paths, hashes, commands or
  authenticated identities. ASCII-only admission makes character and UTF-8 byte
  bounds identical. Unicode, whitespace, control characters and empty IDs fail.
- `required` contains **1–64 unique IDs**. An empty required list is rejected,
  preventing vacuous readiness. The caller owns the completeness of this list.
- `observations` contains 0–256 exact objects with required fields `check`,
  `revision`, `status`. Status must be `passed`, `failed` or `inconclusive`.
  Use `inconclusive` for a skipped, interrupted or otherwise undecided check;
  the tool does not infer this from free text.
- Each check may have **at most one observation**, even across revisions.
  Identical duplicates, conflicting duplicates and old/new history for the same
  check are all rejected. The caller must deliberately select one observation
  before sending a request; the tool never silently prefers a favorable result.
- Unrelated observations are permitted and counted in `ignored_observations`.
  They still undergo every shape, ID, status and duplicate check. Stale records
  also undergo full validation. No malformed ignored item can be hidden.
- All objects are closed. Extra properties, invalid types and exceeded bounds
  refuse the entire request; errors contain fixed strings, not submitted values.

The output `checks` array preserves required-list order. Each row contains only
`check` and `status`:

| Output status | Meaning |
| --- | --- |
| `missing` | No observation exists for the required check. |
| `stale` | An observation exists, but its revision differs from the requested revision. This takes precedence over its declared outcome. |
| `passed` | The caller declares a pass for the exact requested revision. |
| `failed` | The caller declares failure for the exact requested revision. |
| `inconclusive` | The caller declares no conclusive outcome for the exact requested revision. |

`ready` is true only when every required check is `passed`. It is a calculation
over caller declarations, **not deployment approval, a permission grant or proof
of successful tests**. Reusing a revision label for different content cannot be
detected. No hash is calculated or treated as proof of provenance.

The result also returns the requested `revision`, all five status `counts`,
`required_count`, `observation_count` and `ignored_observations`. Unrelated
check IDs and observation revision IDs are not copied into the result.
Results are detached; changing them does not mutate requests or later calls.

## Boundaries and evidence

Every result declares `native_pblang:true`, `data_source:"caller_supplied"` and
`data_provenance:"untrusted_caller_supplied"`. These flags are always false:
`checks_executed`, `evidence_authenticated`, `independently_verified`,
`effects_performed`, `permission_granted`, `instructions_from_data`,
`safe_to_log`, `network_used`, `model_loaded`.

The returned required IDs and requested revision can still be sensitive; do
not treat a structurally valid result as safe to log. Fixed tool error strings
do not sanitize a host CLI that separately displays literal calling source lines
for uncaught exceptions. MCP error rendering needs its own protocol check.

Implementation: `src/agent_acceptance.sapp`; exports: `call_acceptance`,
`catalog_entries`, `functional_records`, `implemented_tools`. Unknown tool names
return nil for routing. Schema bounds and enums match the handler; cross-record
observation uniqueness is enforced by the handler and described in its schema.

The module has no imports or foreign code. Arrays, fixed object shapes and ASCII
identifier lengths bound admitted input and output; comparison and grouping do
not enumerate the filesystem or fetch evidence. The enclosing transport must
separately bound serialized request size before decoding.

`tests/semantics/pb_mcp_agent_acceptance_test.sapp` covers all states, exact
revision matching, stale-pass refusal, duplicates, empty-required refusal,
unrelated malformed records, Unicode/control characters, limit boundaries,
privacy markers and result isolation. `examples/agent_acceptance.sapp` is a
synthetic runnable example. Client discovery, protocol tests and installed
release delivery are separate integration checks.
