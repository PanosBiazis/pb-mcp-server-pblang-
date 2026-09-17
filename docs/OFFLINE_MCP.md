# Offline MCP preview

The guarded local deployment and cancellation contract are documented in
[GUARDED_STDIO.md](GUARDED_STDIO.md). Neural preprocessing is now included;
see [NEURAL_PREPROCESS.md](NEURAL_PREPROCESS.md).

Seven independently implemented PBLang tools are available in the normal server
catalog and through `tools/offline_stdio.sapp`. The latter imports only
`src/offline_protocol.sapp`, `src/knowledge_compute_tools.sapp` and
`src/neural_preprocess.sapp`. It does not
import the normal router, provider modules, database drivers or desktop bridges.

| Tool | Actual behavior | Request bounds |
| --- | --- | --- |
| `documentation_search` | Literal, case-insensitive term ranking; exact library/version filters; stable input-order ties; identifiers and scores only | 256 documents; 16,384 characters per body; 262,144 aggregate body/title characters; 32 distinct query terms; 50 results |
| `knowledge_graph_path` | Iterative shortest unweighted path; directed by default; optional undirected edges; cycle-safe | 2,048 unique scalar node IDs; 8,192 edges; 128 characters per ID |
| `browser_metrics_summary` | HTTP status counts, failed requests, transfer bytes, mean and nearest-rank p95 duration | 4,096 numeric records; no URLs, headers or bodies |
| `neural_minmax_fit` | Fit reusable per-column numeric calibration | 4,096 rows, 1,024 features, 65,536 total cells |
| `neural_minmax_transform` | Reuse calibration; explicit clipping | Same matrix bounds; matching calibration widths |
| `neural_softmax` | Stable normalized weights with temperature | 65,536 finite logits |
| `neural_dense_forward` | One dense layer, weights indexed by output neuron then input feature; linear/ReLU/stable sigmoid | 1,024 features/neurons; 65,536 multiply-adds total; finite bounded numeric inputs |

These are per-request MCP admission rules, not limits on the PBLang language,
compiler, ordinary applications or the size of projects. The transport frame
budget also applies: not every combination of schema maxima fits one frame.
Tools validate aggregate and shape constraints directly before returning any
result. Numeric input and weight magnitudes are at most 1,000,000; biases at
most 1,000,000,000,000. Unsupported values fail with a fixed error.

Search uses title weight 3 and body weight 1 for each distinct literal term.
It does not download current documentation, infer a compatible version or
provide semantic/vector search. Document IDs must be unique across the batch.
An absent graph path has `found:false`, empty `path`, and `distance:null`.
Graphify exports require a caller projection to scalar `nodes` and
`edges:[{source,target}]`; this is not Graphify source indexing or AST analysis.
Browser durations may overlap; their sum is not page-load duration. Empty
request sets have null mean/p95. Dense inference loads no model file, changes
no weights and performs no training. It has a deterministic CPU path; no GPU
or NPU acceleration is claimed.

Every result marks `data_provenance:"untrusted_caller_supplied"` and
`instructions_from_data:false`. Identifiers remain caller data. No returned
text grants permissions or overrides client instructions.

## Direct stdio profile (superseded for the Codex installation)

Freeze the three modules, entrypoint and exact retained runtime in an owner-only
release directory. Record relative-file SHA-256 values, verify them before
activation and use an absolute entrypoint and exact release working directory.
The deployment needs only a minimal package manifest, with no dependencies.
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
variables. The server-owned seven-name allowlist covers discovery and calls;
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

ChatGPT setup is not complete. The Platform tunnel settings require sign-in in
the currently inspected browser; no tunnel,
new key, external endpoint or public listener was created. OpenAI documents
Secure MCP Tunnels as an option for private servers, but this preview's framing
and containment contract must be extended and reviewed before remote exposure.
See [Codex MCP](https://developers.openai.com/codex/mcp) and
[Secure MCP Tunnels](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels).
