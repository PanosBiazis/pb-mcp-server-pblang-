# PBLang source structure graphs

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

`pblang_source_graph` is an offline PBLang tool that parses explicitly supplied
source modules using the self-hosted compiler's tokenizer and parser. It is the
eighth tool in the local offline MCP profile and is also available through the
normal catalog/router. It never executes the supplied source or follows its
imports. The implementation is independent; no external Graphify source was
copied.

```json
{"name":"pblang_source_graph","arguments":{"modules":[{"id":"main.sapp","source":"let Lib=import(\"lib.sapp\"); fn main() { return Lib.answer(); }"},{"id":"lib.sapp","source":"fn answer() { return 42; } export answer;"}]}}
```

The result's `graph` member uses Graphify's directed node/link container:
`nodes:[{id,label,kind,...}]`, `links:[{source,target,relation,...}]`.
Save that member, rather than the entire MCP result, as a Graphify input when
explicitly choosing to persist the graph. A real `graphify query outer` against
a synthetic exported graph is part of `tools/verify_source_graph.sapp`.
Graphify's built-in analyzer still does not parse `.sapp` automatically.

## What the graph means

Module nodes contain callable AST nodes and call-syntax nodes. Nested callables
and calls retain structural containment. Literal import syntax connects to a
module only when its string exactly matches another supplied logical module ID.
Relative-path normalization, package resolution and absent modules are not
guessed or opened. Unresolved imports are counted without returning their
paths. `knowledge_graph_path` accepts a projection of node IDs and link
source/target pairs; see `examples/pblang_source_graph.sapp`.

`representation:"self_hosted_ast_after_desugaring"` is intentional: the parser
may lower class, struct or asynchronous syntax into synthetic callables/calls.
This is not an exact inventory of source-spelled function declarations.
`call_target_resolution:false` means a call label such as `Lib.answer` is syntax,
not proof of the runtime callee. Computed callees are marked `computed`; names
shadowed at runtime are not resolved. Locations are parser-provided when
available; otherwise the location is empty. IDs and ordering are deterministic
for the same ordered input batch, not globally stable IDs for merging batches.
Only the grammar supported by this self-hosted parser is accepted.

The parser is loaded lazily. Its retained token globals are cleared after
parsing, including parse failures. No source cache is intentionally maintained;
this is not a secure memory-erasure guarantee. Literal strings, comments,
source bodies and parser diagnostics are excluded from output. Supplied module
IDs and declared/called names remain visible, untrusted caller data. Clients
must escape labels when rendering and must not treat them as instructions.

## Request admission

| Resource | Limit |
| --- | --- |
| Modules | 1–64, unique logical IDs |
| Logical ID | 128 Unicode letters/digits or `_./-`; no absolute path, backslash, empty, `.` or `..` segment |
| Source | 65,536 UTF-8 bytes/module; 262,144 bytes total |
| Tokenization | 32,768 tokens total |
| Delimiter nesting | 64 before parsing; strings/comments do not contribute |
| AST walk | 65,536 container visits |
| Output graph | 2,048 nodes, 8,192 links, 128-character labels |

These are MCP request budgets, **not language/compiler/project-size limits**.
JSON schema lengths count characters; the implementation additionally checks
UTF-8 bytes and aggregate constraints. The guard's framing, process-memory and
request deadline bounds also apply. Delimiter admission is not a complete
parser complexity proof; the real guard is tested with a deep unary expression
and a subsequent valid request. Unsupported input produces fixed errors; no
partial graph is returned as success.

## Build and validation

`python3 -B "$PB_MCP_MAINTENANCE_DIR/build_offline_release.py" <new-release-directory>` constructs
an owner-only eleven-file closure plus a SHA-256 manifest. It contains the
retained runtime, four tool/protocol modules, entrypoint, guard, manifest,
portable dependency lock and two fixed compiler modules. Build-only lock
publisher dependencies are excluded from the release. This changes no client
configuration and opens no listener. The runtime is still retained native
bootstrap code, not a completely PBLang-native OS runtime.

`python3 -B "$PB_MCP_MAINTENANCE_DIR/verify_source_graph.py"` checks the frozen closure, three
PBLang suites, 25 independently generated source cases, actual eight-tool MCP
discovery, graph/path interoperability, fixed failure messages, source inertness,
parser reuse after failure and Graphify query interoperability. An actual
filesystem-write positive control is denied under the worker capabilities.
The focused suite covers Unicode/byte limits, comments/strings, anonymous and
computed calls, malformed syntax, duplicate/path-traversal IDs, budget
exhaustion and detached deterministic output.

In the clean dependency snapshot, eight PBLang suites cover graph, knowledge,
neural, normal registry integration, interop, computer-use contracts, security
profile and general MCP protocol. Sixty-nine Python transport/build checks passed, including repeated identical
release builds and refusal to replace an existing directory or symlink. Seven
touched PBLang files passed lint with existing analyzer warnings. The installed
Codex command passed initialize, discovery and actual calls to all eight tools;
unlisted effectful tools were denied and the process exited cleanly. A client
reload may still be required for discovery in an already-running conversation.

These tests establish the scoped contracts,
not complete compiler coverage or general security/production readiness.

## Measured cost

The retained runtime was identical in both profiles. The old seven-tool frozen
release and new eight-tool release processed identical 256×256 sigmoid inputs,
eight calls per fresh process, with identical structured-result hashes. Two
warmups and five alternating samples per profile; elapsed includes process
startup and client JSON. CPU is guard plus worker, sampled from Linux counters.

| Workload | Elapsed median / p95 (ms) | CPU median / p95 (ms) | Combined current RSS median / p95 (KiB) |
| --- | --- | --- | --- |
| Existing dense calls, previous release | 780.35 / 797.91 | 660 / 670 | 37324 / 37596 |
| Existing dense calls, new release | 787.35 / 819.75 | 660 / 690 | 36300 / 36452 |
| New graph: 16 modules, 400 functions | 379.02 / 546.56 | 340 / 500 | 42068 / 42092 |

The dense workload's median elapsed increased about 0.9%; median CPU was
unchanged. The RSS snapshot decreased about 2.7%, but is **not combined peak
memory** and does not establish a general saving. Per-process peak medians were
21052/16276 KiB (guard/worker) before, 20716/16268 after, and 20628/21512 for the
graph. Five samples provide weak tail estimates; p95 here is the largest of
five. CPU resolution is 10 ms on the test host. This is a new capability, not
evidence of acceleration or zero overhead.

Reproduce with `python3 -B "$PB_MCP_MAINTENANCE_DIR/benchmark_offline_graph.py" <previous> <current>`.
The script emits individual samples, medians, p95 and identical-result hashes.
These measurements do not cover GPU/NPU, other operating systems, large-project
indexing, a long-lived source history or resolved call graphs.
