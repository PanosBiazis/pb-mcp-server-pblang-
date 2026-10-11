## Exact-header row append

Offline 0.24.0 adds `data_table_append_rows`: concatenate two literal Sheets with identical ordered headers, retain one header, preserve row order and duplicates, and return detached rows. The bounded source profile exposes 82 tools. Both inputs together are limited to 8,192 UTF-8 cell bytes and the result to 32 rows including the header. Caller cells and headers remain private (`safe_to_log:false`). See [the contract](TABLE_APPEND.md). Source delivery and candidate verification do not activate an installed client.


## Named column projection and simultaneous rename

Offline0.23.0 adds `data_table_project_columns`: exact header-name selection, caller-ordered columns and simultaneous renaming with ambiguity/collision rejection. The bounded profile now exposes81 tools; all80 previous descriptors remain unchanged. Output byte limits include renamed headers, and caller text remains private (`safe_to_log:false`). See [the contract](TABLE_COLUMNS.md). Earlier versioned sections below retain historical evidence.

## Typed table ordering and exact integer groups

Offline0.22.0 adds `data_table_sort_rows` and `data_table_group_integer_stats`, bringing the bounded offline profile to80 tools. Existing78 descriptors are unchanged. Explicit multi-key stable sorting and composite-key integer count/sum/min/max preserve literal caller data; numeric cells use strict signed integers up to1e9. See [the full contract](TABLE_ORDER.md) for limits, privacy, examples and verification boundaries.

# Offline MCP preview

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

The guarded local deployment and cancellation contract are documented in
[GUARDED_STDIO.md](GUARDED_STDIO.md). Neural preprocessing is now included;
see [NEURAL_PREPROCESS.md](NEURAL_PREPROCESS.md). The separate explicit
training step is documented in [NEURAL_TRAINING.md](NEURAL_TRAINING.md).
The normal server also has a separate, explicitly enabled
[live documentation adapter](DOCUMENTATION_RETRIEVAL.md); it is outside this
offline profile.

The fixed offline profile exposes sixty-four PBLang tools through
`tools/offline_stdio.sapp`. The normal server has a separate catalog;
`mcp_catalog_snapshot_review` and `mcp_catalog_changes_review` share their
implementation and schemas across both profiles. Seventeen existing pure text
operations are now available here; see [Offline text tools](OFFLINE_TEXT_TOOLS.md). The profile uses fixed protocol/knowledge/neural modules and lazily loads
`src/source_graph.sapp` plus two self-hosted compiler modules for AST extraction.
See [SOURCE_GRAPH.md](SOURCE_GRAPH.md). It does not
import the normal router, provider modules, database drivers or desktop bridges.

| Tool | Actual behavior | Request bounds |
| --- | --- | --- |
| `ai_turn_budget` | Caller-priced cost, forecast, affordable output and accounting; no billing authority | Four counts/rates ≤1e9; total/spending ≤2^53−1 |
| `gps_nmea_summary` | Supplied GPS sentences, coordinates opt-in only |32 sentences,84 chars each |
| `microcontroller_catalog` | Offline board descriptors and compiler coverage |No hardware discovery |
| `microcontroller_inspect` | Board/pin capabilities and warnings |64/32 character IDs |
| `input_surface_transform` | Normalize, rotate and reflect supplied touch/pen coordinates |256 points |
| `input_trace_analyze` | Validate phases, summarize pressure/tilt/contact counts |256 events,32 contacts |
| `nfc_text_encode` | Encode one UTF-8 NDEF Text record; no tag write |4000 UTF-8 text bytes |
| `nfc_text_inspect` | Validate one Text record; content hidden by default |4096 message bytes |
| `archive_pack` | Standard ZIP from explicit named binary entries; fast/auto/store | 128 entries; 256 KiB aggregate input; 1 MiB output |
| `archive_inspect` | Verify every member, list names/sizes without content | 1 MiB ZIP; 128 entries; 256 KiB expanded total |
| `archive_unpack` | Verified named Base64 entries, no disk writes | Same input/expanded limits |
| `archive_view` | Verified bounded byte preview, never active rendering | Same limits; at most 64 KiB preview |
| `pblang_form_check` | Shared text-DFM structural web preflight; value-free counts, no imported handler execution | One source string, at most 65,536 UTF-8 bytes |
| `ai_vector_diversify` | Greedy relevance/diversity selection over supplied numeric embeddings; IDs and scores only | 65,536 candidate cells; at most 1,048,576 candidate-cell-selection products |
| `ai_document_chunks` | Paginated overlapping scalar offsets from a numeric length; no document transfer or text copying | Length up to 10^12; size 1–65,536; overlap smaller than size; at most 4,096 spans/page |
| `ai_rank_fusion` | Combine supplied ranked ID lists via reciprocal rank fusion; no score calibration or retrieval | 16 sources; 4,096 IDs/source; 16,384 total entries; k≤100 |
| `ai_vector_search` | Stable cosine top-k ranking of supplied embeddings; IDs/scores only, no model loading | 4,096 candidates; 1,024 dimensions; 65,536 candidate cells; k≤100 |
| `ai_context_budget` | Required-first, caller-ordered selection of supplied IDs/costs; no tokenizer or document copying | 4,096 items; unique IDs up to 128 characters; costs/budget/reserve 0–1,000,000 |
| `pblang_source_graph` | Supplied-module AST structure, call syntax and exact literal import links; no source execution | 64 modules; 64 KiB/module and 256 KiB total UTF-8; 32,768 tokens; 2,048 nodes |
| `documentation_search` | Literal, case-insensitive term ranking; exact library/version filters; stable input-order ties; identifiers and scores only | 256 documents; 16,384 characters per body; 262,144 aggregate body/title characters; 32 distinct query terms; 50 results |
| `knowledge_graph_path` | Iterative shortest unweighted path; directed by default; optional undirected edges; cycle-safe | 2,048 unique scalar node IDs; 8,192 edges; 128 characters per ID |
| `browser_metrics_summary` | HTTP status counts, failed requests, transfer bytes, mean and nearest-rank p95 duration | 4,096 numeric records; no URLs, headers or bodies |
| `neural_minmax_fit` | Fit reusable per-column numeric calibration | 4,096 rows, 1,024 features, 65,536 total cells |
| `neural_minmax_transform` | Reuse calibration; explicit clipping | Same matrix bounds; matching calibration widths |
| `neural_softmax` | Stable normalized weights with temperature | 65,536 finite logits |
| `neural_dense_forward` | One dense layer, weights indexed by output neuron then input feature; linear/ReLU/stable sigmoid | 1,024 features/neurons; 65,536 multiply-adds total; finite bounded numeric inputs |
| `neural_dense_train_step` | One explicit mini-batch SGD update; detached new parameters and before/after loss, no persistence | 4,096 samples; 1,024 features/outputs; sample-feature-output product at most 65,536 |

These are per-request MCP admission rules, not limits on the PBLang language,
compiler, ordinary applications or the size of projects. The transport frame
budget also applies: not every combination of schema maxima fits one frame.
Tools validate aggregate and shape constraints directly before returning any
result. For the dense forward layer, input and weight magnitudes are at most 1,000,000; biases at
most 1,000,000,000,000. Unsupported values fail with a fixed error.

Incoming frames use the PBLang `stdlib:json.sapp` decoder, with
`stdlib/json_decode.sapp` included in the fixed release inventory. Original JSON
syntax and range validation precedes conversion of numeric lexemes. This avoids
the retained host's decimal-spelling conversion error: `9007199254740991.0`
remains distinct from `9007199254740990.0`, and matches `9007199254740991`.
Ordinary binary64 rounding still applies; this is not arbitrary-precision JSON.
The transport retains its duplicate-key rejection, frame and output limits,
request deadlines, fixed error messages and request-ID validation. The stricter
opt-in `parse_exact` API is not used for ordinary MCP requests.

The `documentation_search` tool uses title weight 3 and body weight 1 for each distinct literal term.
It does not download current documentation, infer a compatible version or
provide semantic/vector search. Document IDs must be unique across the batch.
An absent graph path has `found:false`, empty `path`, and `distance:null`.
Graphify exports require a caller projection to scalar `nodes` and
`edges:[{source,target}]`; that path tool itself does not parse source. The separate
`pblang_source_graph` tool now provides supplied-source AST structure graphs.
Browser durations may overlap; their sum is not page-load duration. Empty
request sets have null mean/p95. Dense inference loads no model file, changes
no weights and performs no training. It has a deterministic CPU path; no GPU
or NPU acceleration is claimed.

Archive behavior and unsupported formats are documented in [ARCHIVE_TOOLS.md](ARCHIVE_TOOLS.md).

All supplied content and derived results are untrusted data, including results
without explicit provenance fields. Identifiers remain caller data. No returned
text grants permissions or overrides client instructions.

## Direct stdio profile (superseded for the Codex installation)

The historical direct profile used three modules, an entrypoint and the retained
runtime without package dependencies. The current fixed offline release uses
`tools/build_offline_release.sapp`, including a fixed compiler dependency and
portable lock; see GUARDED_STDIO.md.
It runs PBLang source on the retained host; it is not a Rust-free runtime.

The earlier, directly launched profile used the following shape. The Codex
installation now uses the guarded profile described in GUARDED_STDIO.md:

```text
/usr/bin/env -i --chdir=<release-root>
  /usr/bin/prlimit --as=536870912 --cpu=120 --nofile=64 --core=0 --
  <release-root>/pblang run <release-root>/tools/offline_stdio.sapp
  --deny-exec --deny-ffi --deny-net --deny-fs --deny-http
  --deny-sqlite --deny-spawn --deny-gfx --deny-env --allow-import
```

This is one command; placeholders are replaced by local absolute paths during
installation. Do not use `--allow-all` or inherit legacy effect-enabling
variables. The server-owned forty-five-name allowlist covers discovery and calls;
client-side filtering alone is not an authorization boundary. No principal is
read from the environment. Unknown methods/tools, malformed IDs, additional
tool properties and unsupported shapes fail without echoing argument values
or attacker-selected property names. Notifications never dispatch tools.

The 512 MiB address-space limit is **not reserved RAM**. The 120-second CPU
limit is cumulative across the child lifetime, not per request or elapsed wall
time. Resource exhaustion can terminate this child; a new client-launched
process starts a fresh session. No automatic retry or successful recovery is
promised. Core files are disabled. Other operating systems need separately
verified containment before this deployment profile is enabled there.

PBLang `read_line()` still allocates before the 2,097,152-character frame check.
Linux process limits contain this availability failure; they do not implement
portable bounded stdin framing or graceful rejection of arbitrarily large
lines. Consequently this preview is for local stdio clients, not remote HTTP
or tunnel exposure. A bounded byte reader and request-level cancellation remain
required for that expansion.

## Examples and validation

```json
{"name":"neural_dense_forward","arguments":{"input":[2,-1],"weights":[[3,4],[-1,2]],"bias":[1,0]}}
```

The output is `[3,-4]`; adding `"activation":"relu"` gives `[3,0]`.
Use `examples/offline_knowledge.sapp` for direct PBLang calls.

Regression suites: `pb_mcp_knowledge_compute_test.sapp` covers pure functions,
malformed input, privacy and the minimal protocol;
`pb_mcp_knowledge_registry_test.sapp` checks integration with the normal
catalog/schema/router/protocol. Existing interop, computer-use, security-profile
and protocol suites were also run in an isolated dependency snapshot.
Live stdio checks cover initialize/list/call, notification silence, denied
unlisted tools, clean EOF, oversized IDs/frames, deeply nested JSON, and fixed
error output. Runtime positive controls verify denied file/env/process calls.

Forty seeded dense-layer cases matched an independent arithmetic reference.
For one 256-by-256 sigmoid layer through the contained stdio process, two
warmups and seven samples measured median elapsed 0.10 s, user CPU 0.09 s and
peak RSS 15,340 KiB on the test laptop. These are new-capability measurements,
not evidence of a speedup, universal performance or zero overhead. Full samples
were kept locally. Lint exits successfully with existing analyzer warnings,
including used variables reported unused and loop-variable shadowing.

## Codex and ChatGPT

Codex supports a local stdio command in its MCP configuration. The installed
profile uses the frozen release and guarded launcher in GUARDED_STDIO.md. A
client restart/reload may be required to discover changed tools; subprocess
validation does not prove that an already-running chat refreshed its tools.
Other enabled plugins remain separate connections with their own permissions.

The installed guarded profile has also passed [actual Codex MCP client
discovery](CODEX_MCP_INTEROPERABILITY.md), including integer request-ID handling.

ChatGPT connection is deferred by the user in favor of local Codex without an
OpenAI API key. Browser sign-in is not server integration. No new key, external
endpoint or public listener is required for this local profile. Any later
ChatGPT/tunnel transport is separate work and needs its own verified contract.
See [Codex MCP](https://developers.openai.com/codex/mcp) and
[Secure MCP Tunnels](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels).

## Separate documentation retrieval profile

Live fixed-source retrieval is available through the separately enabled
`pb-mcp-documentation` connection, described in
[DOCUMENTATION_PROFILE.md](DOCUMENTATION_PROFILE.md). Its explicit network
capability does not add tools or effects to this offline connection.

Context selection contract and example: [CONTEXT_BUDGET.md](CONTEXT_BUDGET.md).

Native vector search and context composition: [VECTOR_SEARCH.md](VECTOR_SEARCH.md).

Document offset planning and limits: [DOCUMENT_CHUNKS.md](DOCUMENT_CHUNKS.md).

## Form preflight for coding agents

Call `pblang_form_check` with `{"source": "object Form1: TForm1\nClientWidth = 300\nClientHeight = 200\nend"}`.
The supplied text is treated as inert data. Output excludes component/handler names,
labels, values and file paths. `ok:true` means supported structure, while
`conversion_complete:false` and `production_ready:false` remain explicit. The
caller must implement and test application behavior separately. Binary DFM,
unsupported controls and semantics are reported; no implicit code translation is
attempted. This is the same checker exposed by PBIDE's DFM preflight.

The offline package uses the explicit fixed file inventory in the guarded launcher;
HTTP/secure-file/FFI libraries are absent from that closure. Worker effect denials,
transport admission/cancellation and private immutable release verification are
unchanged. New tool discovery in an already-running Codex connection can require
reconnection. This does not update the separately installed desktop-control server.

Connectivity, touch/pen, NFC, tenant metrics and optional per-process policies:
[CONNECTIVITY_INPUT_ACCESS.md](CONNECTIVITY_INPUT_ACCESS.md). Tenant metrics and
blocked live device adapters are outside the offline package.

`module_contract_plan` validates caller-supplied composition declarations using the shared PBLang resolver. It never loads modules or grants runtime capabilities; see [MODULARITY_TOOLS.md](MODULARITY_TOOLS.md).

`sensory_series_review` validates a strict caller-supplied sensory envelope, checks relative cadence, applies a supplied linear transform and replays a prefix into minimized statistics. No acquisition or interpretation; see [SENSORY_SERIES.md](SENSORY_SERIES.md). This source adds one tool (42 total) to the historical 0.11.1 package below.

`research_windows_review` computes caller-supplied relative-time window statistics through the shared PBLang research core (up to 256 rows/32 windows). It returns aggregate statistics and relative grid boundaries, with no raw rows or subject IDs and no acquisition or monitoring; see [RESEARCH_WINDOWS_TOOLS.md](RESEARCH_WINDOWS_TOOLS.md). Offline package 0.11.1 advertises 41 tools, including the ten agent helpers below.

## Agent helpers (introduced in 0.11.0)

- [Features, RAG context and skills](AGENT_KNOWLEDGE.md): `ai_embed_features`,
  `ai_rag_context`, `ai_skill_inspect`. Pure computation on supplied content.
- [Explicit session memory](AGENT_MEMORY.md): `ai_memory_put`, `ai_memory_search`,
  `ai_memory_forget`, `ai_memory_clear`, `ai_memory_status`. State belongs to one
  guarded process and disappears on disconnect/cancellation/restart.
- [Workflow and evidence checks](AGENT_ASSISTANCE.md): `ai_workflow_check`,
  `ai_evidence_check`. Declared dependencies/citations, never execution or truth.

The three memory mutation tools have readOnlyHint=false/destructiveHint=true.
The full multi-user router excludes all five process-memory tools; caller-supplied
namespace labels are NOT tenant authentication. Use a separate local process for
each client/user. Explicit session mutations are the sole stateful additions to
this profile; no content is written to disk or exported to a provider.

Reconnection loads a newly installed package. An already running older client
process continues its pinned version; it is not silently restarted.

`text_edit_preview` validates an entire batch of exact original-source edits and returns the candidate text. It never writes files; see [the contract](AGENT_EDIT.md).

## Diagnostic snapshot comparison (introduced in 0.11.0)

`diagnostics_compare` accepts exactly `baseline` and `current`, each containing
0..512 records with exactly `id`, `module`, `code`, and `severity`. Identifier
fields are 1..64 ASCII characters from `[A-Za-z0-9_.:-]`; severity is exactly
`error`, `warning`, `info`, or `hint`. Paths, diagnostic messages, arbitrary
properties, duplicate IDs, coercion and fuzzy matching are rejected. Both whole
snapshots validate before any result is produced. Empty snapshots are valid.

IDs are case-sensitive. `new` follows current order; `resolved`, `changed`, and
`unchanged_ids` follow baseline order. Changed records contain detached `before`
and `after` copies and `changed_fields` in module/code/severity order. Counts obey
`baseline_count = resolved + changed + unchanged` and
`current_count = new + changed + unchanged`.

Here **resolved means absent from the supplied current snapshot**, not proven
fixed. ID churn produces new/resolved pairs; reused IDs can miscorrelate issues.
ID stability and snapshot completeness are not verified. The tool does not run
a compiler, authenticate evidence, assess readiness/regressions, grant permission
or access files/network/models. Identifiers can be private; do not log results
merely because source messages are excluded (`safe_to_log:false`).

Use `examples/agent_diagnostics.sapp` for synthetic input. Full router and offline
MCP expose the same contract; all invalid-input paths return fixed errors.

### Diagnostic comparison maintenance in 0.11.1

The exact-ID/output/validation contract remains v1. Classification now avoids temporary changed-field arrays for unchanged records and the temporary field-iteration array for changed records. Both snapshots still validate completely before output. See [measurements and limits](../bench/DIAGNOSTICS.md). This offline update does not update the separate desktop Live View installation.

The 0.12.0 profile adds [turn budget arithmetic and a complete UTF-8 response cap](AI_TURN_BUDGET.md). All serialized offline responses, including LF, are at most 1 MiB.

## Connector catalog snapshots

`mcp_catalog_snapshot_review` checks an explicitly supplied, complete sequence of
MCP 2025-06-18 `tools/list` requests and responses. It checks correlation, opaque
cursor continuity, duplicate names and required-tool coverage without contacting
a server or executing any advertised tool. Descriptors remain untrusted data,
not instructions or authority. Output excludes descriptions, schemas and cursors;
returned tool names can still be private (`safe_to_log:false`). This does not
prove that a remote connector is installed, authenticated, functional or trusted.
See [the bounded supported-subset contract](CATALOG_SNAPSHOT.md).


## Review connector catalog changes

`mcp_catalog_changes_review` accepts exactly `before` and `after`, each a complete
snapshot-review input described in [CATALOG_SNAPSHOT.md](CATALOG_SNAPSHOT.md).
It returns added/removed names and changed descriptor field labels. Both sides
must pass their own existing data budgets before comparison; no partial diff is
returned for an invalid side. Required-tool coverage is reported separately for
each side. Map and discovery order changes are ignored, array order is retained.

This is structural review, not JSON-Schema compatibility or trust verification.
`compatibility` is always `not_evaluated`. No field values, schemas, descriptions,
IDs or cursors are returned; names themselves may be private (`safe_to_log:false`).
Nothing is executed, authenticated, connected or approved. The offline allowlist
is unchanged apart from this explicitly registered pure operation. Clients already
running an older process do not acquire it until that process is refreshed.

The0.14.0 profile adds existing `text_token_jaccard` computation for bounded inline context overlap; see [exact semantics and limitations](OFFLINE_SIMILARITY.md).

The0.15.0 profile adds existing `text_levenshtein_distance` for short Unicode text comparison; see [bounds, clipping flags and exact semantics](OFFLINE_DISTANCE.md).

The0.16.0 profile adds three existing line-analysis operations: [duplicates, length histogram and prefix groups](OFFLINE_LINE_ANALYSIS.md), with explicit input-versus-result budgets.

The 0.17.0 profile adds existing [term and identifier frequency tools](OFFLINE_FREQUENCY.md), with explicit ASCII-only coverage and private-output metadata.

The 0.18.0 profile adds existing [JSON structure and literal first-line header previews](OFFLINE_STRUCTURE.md), with explicit shape budgets, collision-safe omission keys and private-output metadata.

The 0.19.0 profile adds two new [caller-data comparisons](DATA_COMPARISON.md): typed JSON path differences and positional numeric tolerance checks, with complete counts and bounded detail output.

The 0.20.0 profile adds two [literal table review tools](TABLE_REVIEW.md): advisory quality coordinates and detached explicit row selection. The prior74 descriptors remain unchanged; qualification and activation are separate.

The 0.21.0 profile adds two [exact composite-key table tools](TABLE_GROUPS.md): duplicate group coordinates and complete deterministic key counts. The prior76 descriptors are unchanged; source delivery and activation remain separate.
