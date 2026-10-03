# Workflow and evidence assistance

These two deterministic PBLang tools help people and models check a small plan or
citation inventory. They compute from caller-supplied identifiers only. They never
run steps, access a model, read documents, resolve identifiers, access files,
contact a network or grant permission. A caller must handle all real actions and
assess the evidence independently.

All identifiers use 1–64 characters from `[A-Za-z0-9_.:-]`. Inputs are closed objects:
every listed property is required and other properties are rejected at every
level. Arrays may be empty. Duplicate identifiers in an identifier list, duplicate
step IDs and duplicate claim IDs are errors. Claim IDs and source IDs occupy
separate namespaces and may coincide. Every item validates before a result is
returned; errors never return partial results. Diagnostics are fixed strings and
do not interpolate malformed values or property names.

## `ai_workflow_check`

Input: `{steps:[{id,requires:[id,...]},...],completed:[id,...]}`.

- At most 64 steps, 64 prerequisites per step, 64 completed IDs and 256 total edges.
- Dependencies must identify declared steps. Self dependencies, duplicate edges,
  missing dependencies and cycles anywhere in the graph are rejected.
- Completed IDs must identify declared steps, be unique and contain every
  prerequisite of every completed step. This also enforces transitive closure.
- `ready` contains incomplete steps whose prerequisites are all declared complete.
  `pending` contains the other incomplete steps. `completed` contains declared
  complete steps. All three arrays follow **step input order**, independently of
  the completed list order. Readiness does not treat another ready step as done.
- `finished` is true when every step is declared complete; the empty plan is finished.
- `execution_performed:false` and `completion_verified:false` make the limit explicit.

Cycle detection uses a bounded topological closure, not recursion. No workflow state
is saved between calls, and output changes do not mutate the request.

## `ai_evidence_check`

Input: `{sources:[id,...],claims:[{id,sources:[id,...]},...]}`.

- At most 128 source IDs, 128 claims, 128 links per claim and 1024 total links.
- Source inventory IDs and claim IDs are unique. References within each claim must
  be unique, including references to unknown sources. Different claims may cite
  the same source.
- `claims` follows claim input order. Each row returns `id`, `status` and
  `missing_sources`. An empty citation list is `uncited`; a nonempty list whose
  identifiers are all declared is `cited`; any unknown identifier makes the row
  `unknown_source`, including mixed known and unknown references.
- Per-claim missing IDs retain citation order. The top-level `missing_sources`
  deduplicates missing IDs in first-seen claim/citation order.
- `truth_verified:false` and `source_contents_checked:false` are always returned.
  `cited` means identifier presence only: it establishes neither truth, relevance,
  credibility, entailment nor adequate support. Sources need not be real documents.

## Shared result boundaries

Every result has `native_pblang:true`, `data_source:"caller_supplied"`,
`data_provenance:"untrusted_caller_supplied"`, `effects_performed:false`,
`permission_granted:false`, `instructions_from_data:false`, `network_used:false`,
`model_loaded:false` and `safe_to_log:false`. IDs can disclose private relationships;
valid IDs are deliberately returned and must not be assumed safe to log.
The tool's validation error strings are fixed. The retained command-line runtime
may separately print the calling source line for an uncaught error; do not embed
private input literals in diagnostic scripts or treat CLI source excerpts as
sanitized tool messages. MCP error rendering requires a separate protocol check.

Catalog schemas declare object closure, identifier pattern/length, individual array
bounds and unique identifier lists. Cross-record uniqueness, aggregate edge/link
budgets, graph constraints and prerequisite closure are enforced by the handler
and documented in schema descriptions; JSON Schema array bounds alone cannot
express these cross-record rules.

The implementation is `src/agent_assistance.sapp`; exports are `call_assistance`,
`catalog_entries`, `functional_records` and `implemented_tools`. Unknown tool names
return nil for routing. The synthetic runnable example is
`examples/agent_assistance.sapp`. Focused coverage is
`tests/semantics/pb_mcp_agent_assistance_test.sapp`; it checks ordering, closure,
cycles, malformed data, duplicates, exact limits, aggregate budgets, privacy flags,
detached results and schema metadata. Integration/transport checks belong to the
server's protocol suite.
