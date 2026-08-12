# pb-mcp-server for pblang

Current security and functional-completeness evidence is tracked in
[`docs/SECURITY_QUALITY_REVIEW_2026-08-11.md`](docs/SECURITY_QUALITY_REVIEW_2026-08-11.md).

This folder is the pblang-native port foundation for the Rust project at
`tools/rust/pb-mcp-server`.

The Rust server is a large systems MCP daemon with hundreds of handlers, async
runtime integration, cross-platform process execution, P2P networking, media
tools, security gates, and gateway binaries. A literal one-shot translation
would be lower quality than a staged port, so this pblang version starts with
the parts that can run safely and correctly in pblang today:

- generated catalog of the Rust `#[tool]` handler surface
- native pblang catalog/status/search APIs
- native pblang versioned product-health reporting, available as the read-only
  `pblang_product_health` tool and discoverable from the normal catalog
- native pblang resource-budget evaluation through `pblang_resource_budget`;
  it accepts only known profiles/metrics, performs no work, and returns remaining
  capacity, violations, pressure, and adaptive backpressure actions
- native pblang lifecycle-policy evaluation through `pblang_resilience_policy`;
  it returns bounded attempts/backoff/deadline/cancellation/circuit contracts,
  fails closed on unknown profiles or misspelled options, and never executes or sleeps
- read-only `pblang_execution_plan` publication of the shared bounded
  interpreter limits and platform backend plan; MCP calls cannot compile or
  execute supplied source through this tool
- shared pblang product-runtime admission around every public tool dispatch;
  worker/token reservations and memory lifetimes are released on every result,
  and `server_runtime_status` exposes a defensive diagnostic snapshot
- bounded O(1) handler dispatch cache, capped to the number of handler groups;
  cache metrics are included in `server_runtime_status`, and tool names longer
  than 256 bytes are rejected before cache lookup or handler scanning
- native pblang safe core file/search/text tools
- native pblang deterministic algorithm tools
- native pblang read-only codebase/find/extract tools
- native pblang bounded workspace scratch tools
- native pblang read-only Git/GitKraken-compatible local introspection tools
- native pblang conversion, JSON data, log-analysis, and SVG/DOT chart tools
- native pblang agent bus, MCP helper, history, consensus, and read-only system
  inspection tools
- native pblang app/workflow/toolchain planning, deterministic review helpers,
  and bounded wait/sleep tools
- native pblang safe project idea surveys using metadata-only path
  classification, with secret/cache/build paths skipped before any learning or
  tool planning
- native pblang AAP portfolio readiness rows for pblang, pbAI, pbOS, PBIDE,
  pb-mcp-server, and PBRemote, including focus coverage, device routes, priorities, and gates
  while staying read-only and metadata-only
- native pblang file metadata/stats, shell command intelligence, and
  deterministic ML/neural helper tools
- native pblang deterministic protection/security helpers and tightly gated
  terminal/GitHub/GitLab command probes
- native pblang persisted code-index and manifest tools under `.mint-mcp/`
- native pblang context packing, dry-run debug traces, agent asking, and
  IDE/editor command-plan helpers
- native pblang deterministic AI fallbacks and small quantum educational
  simulations
- path guard and network-profile helpers
- CLI entrypoint
- local HTTP API

## Run

From this folder:

```sh
pblang run main.sapp --allow-all -- status
pblang run main.sapp --allow-all -- tools
pblang run main.sapp --allow-all -- implemented
pblang run main.sapp --allow-all -- search git
pblang run main.sapp --allow-all -- call pblang_product_health
pblang run main.sapp --allow-all -- call pblang_resilience_policy
```

Call a native pblang tool:

```sh
printf '{"path":"README.md"}' > /tmp/pbmcp-read.json
pblang run main.sapp --allow-all -- call read_file /tmp/pbmcp-read.json
```

Run the authenticated local HTTP API:

```sh
PB_MCP_HTTP_TOKEN="$(pblang run main.sapp -- token)" \
  pblang run main.sapp --allow-all -- serve 8090
```

Standard MCP clients can use either transport:

```sh
# Standard newline-delimited JSON-RPC over stdin/stdout.
pblang run main.sapp --allow-all -- stdio

# Stateless Streamable HTTP endpoint at http://127.0.0.1:8090/mcp.
PB_MCP_HTTP_TOKEN="$(pblang run main.sapp -- token)" \
  pblang run main.sapp --allow-all -- serve 8090
```

The native protocol layer implements `initialize`, `ping`, `tools/list`,
`tools/call`, and accepted client notifications. It validates JSON-RPC ids,
method/parameter shapes, request size, `Content-Type`, `Accept`,
`MCP-Protocol-Version`, and browser `Origin`; HTTP binds remain loopback-only.
Live HTTP startup also requires a 32-512 character `PB_MCP_HTTP_TOKEN`, and
every route requires its exact Bearer value. Keep the token outside source,
shell history, logs, and client-visible tool arguments. Prefer stdio when the
client can launch the server directly.
It deliberately does not advertise SSE, server-initiated notifications,
resources, prompts, or stateful sessions. Every generated tool is classified
as `complete`, `plan-only`, `blocked`, or `missing`. Only evidence-backed tools
with strict input schemas are publicly callable. Host process/environment tools
and unverified routes remain hidden and fail closed.

The functional registry is available through `functional_registry`. It is the
canonical completion source; routing a name never marks a feature complete.
Plan-only tools may be called only to obtain their validated, non-executing
plan. Schemas are validated by the server before router dispatch, including
required fields, types, bounds, enums, and unknown-property rejection for
complete tools.

Then open:

```text
http://127.0.0.1:8090/
http://127.0.0.1:8090/health
http://127.0.0.1:8090/tools
```

POST `/call` with:

```json
{"tool":"read_file","args":{"path":"README.md"}}
```

The HTTP server rejects malformed JSON, missing tool names, and request bodies
larger than 262,144 Unicode characters before dispatch (at most about 1 MiB for
valid UTF-8 scalar text). CORS defaults to
`http://127.0.0.1`; set `PB_MCP_ALLOWED_ORIGIN` to one explicit trusted origin
when a separate local UI needs access. The product runtime is admission policy,
not a substitute for OS process/RSS/network isolation around untrusted tools.

## Current Native Handlers

The pblang-native handlers currently implemented are:

- `workspace_context`
- `read_file`
- `read_file_tail`
- `list_files`
- `project_tree`
- `grep_code`
- `text_stats`
- `compress_ws_collapse`
- `compress_simplify_whitespace`
- `summarize_text`
- `format_prefix_lines`
- `json_validate_file`
- `thinking_plan_skeleton`
- `thinking_step_back`
- `thinking_assumption_audit`
- `plan_execution_checklist`
- `plan_handoff_brief`
- `plan_work_buckets`
- `plan_risk_register`
- `plan_definition_of_done`
- `plan_test_strategy`
- `plan_retrospective`
- `reasoning_premortem`
- `reasoning_five_whys`
- `reasoning_chain`
- `reasoning_devils_advocate`
- `reasoning_evidence_matrix`
- most deterministic `compress_*`, `summarize_*`, and `text_*` tools, including
  top terms, duplicate lines, markdown headings/TOC, JSON structure, diff stats,
  redaction, Levenshtein distance, token Jaccard, longest common substring, and
  deterministic text hashing.
- a first native `algo_*` slice: sort/search, graph BFS/DFS/topological sort and
  Dijkstra distances, matrix transpose/multiply/determinant, descriptive stats,
  correlation/regression, n-gram/cosine similarity, deterministic hashing, GCD/LCM,
  Fibonacci, primality/factors, base conversion, combinations/permutations,
  frequency/entropy, moving averages, histograms, percentiles, outliers,
  normalization, rolling stats, label distribution, sieve primes, run-length
  encoding, top-k, set operations, text chunking, and dataset-quality summaries.
- read-only codebase/find/extract tools: `codebase_path_list`, `find_files`,
  `find_files_by_name`, `codebase_largest_files`, `codebase_duplicate_basenames`,
  `codebase_index`, `codebase_word_index`, `codebase_cargo_dependency_names`,
  `codebase_shallow_hash`, `extract_snippets`, `extract_snippets_from_file`, and
  `grep_snippets`.
- workspace scratch tools under `.mint-mcp/agent-temp`: `workspace_temp_write`,
  `workspace_temp_read`, `workspace_temp_list`, and `workspace_temp_delete`.
- read-only Git tools: `git_status`, `git_remote_list`, `git_branches`,
  `git_tag_list`, `git_worktree_list`, `git_describe`, `git_last_commit`,
  `git_log`, `git_reflog`, `git_shortlog`, `git_ls_files`, `git_diff_stat`,
  `git_diff`, `git_show`, `git_rev_parse`, `git_merge_base`, `git_log_or_diff`,
  `git_diff_snippets`, `git_blame`, plus safe `gk_git_status`,
  `gk_git_log_or_diff`, and `gk_git_blame` aliases.
- deterministic conversion/data tools: `convert_format`, `convert_encoding`,
  `convert_binary_hexdump`, `data_json_flatten`, and `db_json_query`.
- log tools: `log_level_summary`, `log_search`, `log_tail`, `log_parse_json`,
  `log_parse_nginx`, `log_parse_syslog`, `log_error_cluster`,
  `log_time_range_filter`, `log_export`, and `log_audit_query`.
- pure output chart tools: `chart_bar`, `chart_histogram`, `chart_line`,
  `chart_scatter`, `chart_timeseries`, `chart_pie`, `chart_gantt`, and
  `chart_dependency_graph`. These return SVG or DOT text directly; they do not
  shell out to renderers.
- agent bus tools: `agent_ping`, `agent_bus_status`, `agent_recent`,
  `agent_get_message`, `agent_bus_search`, `agent_inbox`, `agent_multi_inbox`,
  `agent_thread`, `agent_list_topics`, `agent_roster`, `agent_bus_compact`,
  `agent_coordination_snapshot`, `agent_coordination_playbook`, `agent_send`,
  `agent_handoff`, `agent_subagent_task`, `agent_subagent_done`,
  `agent_fan_out`, `agent_send_pipeline`, `agent_patch_plan`,
  `agent_prompt_pack`, `agent_task_packet`, and `agent_session_summary`.
- bounded coordination tools: public read-only `agent_inbox_wait` and
  `agent_topic_wait`, plus trusted-only persisted `agent_sync_all_tool` and
  `agent_sync_confirm_tool`.
- authenticated model coordination primitive: `src/model_network_protocol.sapp`
  creates canonical request, answer, and independent-review envelopes, checks
  HMAC-SHA256 tags in constant time, enforces expiry, unique identities and
  nonces, answer/review quorum, and intersects requested tools with the
  requester's explicit capability grant. Resolution never executes a tool.
  This is deliberately an internal trusted-cluster contract: PBLang does not
  yet implement Ed25519, so exposing shared HMAC keys to arbitrary remote MCP
  clients would allow identity forgery. Public federated transport and tool
  execution remain fail-closed until server-owned asymmetric identities,
  replay persistence, authenticated transport, and audited adapters exist.
- MCP helper tools: `mcp_env_hints`, `mcp_tool_spec_generate`,
  `mcp_server_config_generate`, `mcp_prompt_template_validate`,
  `mcp_resource_template_validate`, `mcp_sampling_request_plan`, and
  `mcp_manifest_validate`.
- history/consensus tools: `history_bus_replay`, `history_tool_calls`,
  `history_search_past_calls`, `history_diff_timeline`, `consensus_propose`,
  `consensus_vote`, `consensus_tally`, `consensus_list`, and `consensus_close`.
- read-only system tools: `system_env_get`, `system_process_list`,
  `system_disk_usage`, `system_network_interfaces`, `sys_hardware_info`,
  `sys_cron_list`, `sys_docker_ps`, `sys_docker_logs`, `sys_journal_tail`,
  `sys_k8s_pods`, and `sys_k8s_logs`.
- app/toolchain/workflow helpers: `ai_inference_integration_guide`,
  `coding_agent_toolchains_catalog`, `gitkraken_cloud_catalog`,
  `gitkraken_hosted_tool_redirect`, `app_agent_mode_plan`,
  `app_capability_catalog`, `app_capability_search`, `app_command_palette`,
  `app_command_registry_generate`, `app_context_budget_plan`,
  `app_eval_prompt_pack`, `app_fullstack_spec_generate`,
  `app_hooks_policy_validate`,
  `app_model_profile_select`, `app_node_suggest`,
  `app_permission_policy_evaluate`, `app_plugin_capability_matrix`,
  `app_plugin_manifest_validate`, `app_plugin_route_plan`,
  `app_skill_manifest_validate`, `app_skill_route_match`,
  `app_skill_template_generate`, `app_slash_command_expand`,
  `app_task_queue_plan`, `app_tool_recipe`, `app_worktree_session_plan`,
  `workflow_template_generate`, `workflow_validate`, and
  `workflow_execution_plan`.
  `app_fullstack_spec_generate` returns a complete one-file pblang CLI + GUI +
  web starter. It is side-effect free, defaults to preview and loopback, and a
  live starter selects exactly one blocking surface so concurrent event loops
  cannot freeze the desktop.
- deterministic review helpers: `review_diff_risk`, `review_focused_review`,
  `review_missing_tests`, `review_pr_packet`, and `review_rulebook_check`.
- bounded wait helpers: `server_sleep`, `wait_until_timestamp`, and
  `wait_for_path`.
- project command/intake helpers: `project_cargo_check`, `project_cargo_test`,
  `project_pytest`, `project_safe_idea_survey`, `project_gap_audit`, and
  `project_gap_compare`. The
  survey tool is read-only and returns metadata-derived ideas for pblang, pbAI,
  pbOS, PBIDE, pb-mcp-server, and PBRemote without reading file contents. The gap-audit
  tool scans caller-provided text/records for TODO, placeholder, security,
  reliability, and performance markers without walking the filesystem, and now
  returns the shared project-audit `quality_gate` so agents can distinguish
  clean, needs-review, and blocked work. Optional fixture/path suppressions are
  explicit and returned as suppression evidence, not silently dropped. The
  compare tool accepts caller-provided before/after records and returns a
  `progress_gate` that fails by default on newly introduced audit findings.
- file/repository/sandbox helpers: `file_info`, `file_stats`,
  `batch_file_info`, `repository_get_file_content`, `sandbox_checksum`, and
  `sandbox_diff`. `repository_get_file_content` is now a verified public MCP
  tool for both bounded working-tree reads and immutable Git revision reads.
  Revision reads resolve the requested ref once to a full commit OID, inspect
  and size-check the blob, and read that exact object using argv-only Git
  subprocesses. The repository and `.git` directory remain held through
  descriptor paths for the whole operation; invalid refs never fall back to
  mutable working-tree content. The current backend requires Linux `/proc`, a
  real `.git` directory, Git plus `timeout`, limits blobs to 1 MiB and returned
  text to 200,000 characters, and intentionally rejects linked-worktree
  `.git` files until a confined gitdir parser exists. Run the complete example
  with `../pblang/target/release/pblang run examples/repository_content/main.sapp --allow-all`.
  `sandbox_diff` now generates real unified hunks from either a complete
  `text_a`/`text_b` pair or two trusted project paths. Path mode snapshots both
  UTF-8 files through one held `openat`/`O_NOFOLLOW` root, preserves terminal
  newline differences, and enforces one-megabyte input, 10,000-line,
  one-million edit-cell, and 200,000-character output ceilings. It fails closed
  rather than returning a partial diff and remains private like the Rust tool.
  Run `../pblang/target/release/pblang run examples/sandbox_diff/main.sapp --allow-all`.
  `sandbox_file_watch` is also complete as a trusted-only Linux tool. It takes
  two immutable, component-no-follow content snapshots, compares SHA-256 rather
  than mutable timestamps, and runs at most one fixed `echo`, `true`, or
  `false` trigger through argv-only process execution. Polling, file size,
  argv, output, and trigger duration are bounded; symlinks, traversal, shell
  programs, ambiguous aliases, and public MCP calls fail closed. Run
  `../pblang/target/release/pblang run examples/sandbox_file_watch/main.sapp --allow-all`.
  `sandbox_network_request` is a complete trusted-only HTTPS adapter rather
  than the Rust implementation's broad curl wrapper. It accepts the compatible
  header-array API plus a simpler `header_map`, validates methods and payload
  sizes, resolves at most 16 addresses, rejects the request if any answer is
  not public, and pins curl to one validated address while preserving TLS SNI
  and certificate verification. Proxies and redirects are disabled; request
  body and headers use mode-0600 files under a held mode-0700 directory and
  never enter argv. Responses are capped at 512 KiB and report separate
  transport and HTTP success. Run
  `../pblang/target/release/pblang run examples/sandbox_network_request/main.sapp --allow-all`.
  The Linux backend requires `/proc`, `getent`, `curl`, and `timeout`. It does
  not return response headers because the current process API cannot stream-cap
  a separate header file, and it refuses redirects until every hop can be
  independently resolved, classified, and pinned.
  `sandbox_exec` is now a complete trusted-only diagnostic executor, not a
  generic shell. It accepts the Rust-compatible `command`/`exec_args` fields or
  the simpler `program`/`argv` aliases, plus bounded timeout, output, memory,
  and confined cwd options. The current `diagnostic-v1` policy exposes only
  `echo`, `true`, `false`, `pwd`, and bounded short-form `uname`. Every run
  requires Linux bubblewrap namespaces, an empty network namespace, a
  descriptor-bound read-only workspace, a cleared environment, dropped
  capabilities, disabled nested user namespaces, and `prlimit` resource caps.
  Missing isolation support fails closed; there is no unsandboxed fallback.
  Run `../pblang/target/release/pblang run examples/sandbox_exec/main.sapp --allow-all`.
  `file_stats` is a verified public MCP tool: on Linux it opens the final
  component with `openat`/`O_NOFOLLOW`, obtains size and a
  bounded prefix from the same held descriptor, and snapshots that prefix in a
  memfd before the VM reads it. It handles arbitrary binary bytes, reports NUL
  detection plus UTF-8/base64 previews, and marks partial line counts with
  `lines_exact=false`. `file_info` and `batch_file_info` now return complete
  type, size, and second-resolution mtime metadata from the same held
  `openat`/`O_NOFOLLOW` object. The fixed-argv metadata probe receives only
  `/proc/<server-pid>/fd/<held-fd>`, never the caller path; symlinks and missing
  paths fail per entry. This complete metadata contract currently requires
  Linux `/proc` and `stat`, and does not claim a portable non-Linux backend.
- trusted private file-integrity helpers: `file_encrypt`, `file_decrypt`,
  `file_sign`, and `file_verify_signature`. New encryption writes the
  Rust-compatible `ENCV2` envelope with PBKDF2-HMAC-SHA256 (210,000 rounds),
  AES-256-GCM, a fresh 16-byte salt and 12-byte nonce. Decryption retains
  explicit read-only compatibility with legacy `ENCV1`. Passphrases never
  enter argv, environment variables, logs, or stdout: a security-scanned
  PBLang C99 worker accepts marker-last requests through a verified mode-0700
  queue, claims at most one random request ID, and deletes every transient
  secret/result file. Simultaneous cold starts now build into per-process
  staging names, verify the staged executable, and publish executable plus
  digest metadata atomically; the regression suite invalidates the cache and
  exercises two independent clients on every run. These mutation tools remain
  unavailable over public MCP.
  Run the complete binary round-trip example with
  `../pblang/target/release/pblang run examples/file_crypto_roundtrip/main.sapp --allow-all`.
- `sandbox_checksum` is a complete trusted-profile integrity tool with pure
  PBLang SHA-256, SHA-1, MD5 and full tree-mode BLAKE3. On Linux it hashes an
  immutable binary memfd snapshot opened component-by-component with
  `O_NOFOLLOW`, not a pathname reopened after validation. Inputs are capped at
  16 MiB; SHA-1 and MD5 results are explicitly marked legacy. It remains absent
  from public MCP discovery, matching the Rust trusted-deployment policy. Run
  `../pblang/target/release/pblang run examples/checksum/main.sapp --allow-all`.
- shell command intelligence tools: `shell_command_catalog`,
  `shell_command_safety_check`, `shell_command_translate`, and
  `shell_script_template_generate`. These classify or generate command text;
  they do not execute it.
- deterministic ML/neural helpers: `ml_token_count`, `ml_tokenize`,
  `ml_dataset_validate`, `ml_model_info`, `ml_perplexity_score`,
  `ml_benchmark_model`, `ml_model_compare_benchmark`, `ml_fine_tune_prep`,
  `ml_convert_to_gguf`, `neural_model_info`, `neural_tokenize`,
  `neural_embed_cosine`, `neural_tensor_stats`, and `neural_inference`.
  Runtime-backed benchmark/inference/conversion tools return validated plans
  until pblang has a native model runtime or audited external wrapper.
- project command planners: `project_cargo_check`, `project_cargo_test`, and
  `project_pytest`. These produce bounded argv plans and gate requirements;
  they do not execute cargo/pytest in the pure pblang port.
- deterministic protection helpers: `protect_secret_scan`,
  `protect_file_reputation`, `protect_dependency_audit`,
  `protect_integrity_check`, `protect_yara_scan`, `protect_scan_file`,
  `protect_scan_directory`, `protect_permissions_scan`,
  `protect_world_writable_find`, and `protect_suid_find`. Permission/SUID scans
  report an honest unsupported result until pblang exposes portable file-mode
  metadata.
- terminal/GitHub/GitLab probes: `terminal_which`,
  `terminal_program_version`, `terminal_run`, `terminal_run_stdin`,
  `ollama_list_models`, `gh_pr_list`, `gh_pr_view`, `glab_mr_list`, and
  `glab_mr_show`. `terminal_which` and version probes can execute through the
  existing gate; run/stdin/Ollama entries currently return validated plans.
  These are gated by `MINT_TERMINAL_ENABLE`/`PB_TERMINAL_ENABLE` and
  `MINT_TERMINAL_ALLOW`/`PB_TERMINAL_ALLOW`.
- persisted code-index tools: `code_index_build`, `code_index_status`,
  `code_index_search`, `code_index_file_symbols`, `code_index_paths_prefix`,
  `code_index_path_substring`, `code_index_symbol_prefix`,
  `code_index_paths_without_symbols`, `code_index_extension_histogram`,
  `code_index_symbol_frequency`, `code_index_duplicate_symbols`,
  `code_index_aggregate_stats`, and `codebase_manifest_write`.
- context/debug/agent helpers: `pack_context`, `ask_agents`,
  `debug_trace_run`, `debug_replay_run`, `debug_failure_cluster`, and
  `debug_root_cause_report`.
- IDE/editor helpers: `ide_detect`, `ide_find_references`,
  `ide_goto_definition`, `ide_format_document`, `ide_run_test`,
  `vscode_open_file`, `vscode_open_diff`, `vscode_get_diagnostics`,
  `vscode_list_extensions`, `vscode_install_extension`, `cursor_open_file`,
  `cursor_composer_send`, `zed_open_file`, `zed_context_attach`,
  `zed_search_workspace`, `zed_get_diagnostics`, `jetbrains_open_file`,
  `jetbrains_device_list`, `jetbrains_logcat_tail`, `jetbrains_adb_shell`,
  `jetbrains_lsp_code_action`, and `jetbrains_run_configuration`. External
  editor/device actions return command plans or gated results rather than
  silently executing UI/ADB commands.
- deterministic AI fallbacks: `ai_zero_shot_classify`,
  `ai_few_shot_classify`, `ai_semantic_search`, `ai_cluster_texts`,
  `ai_embed_text`, `ai_structured_extract`, `ai_verify_factual`,
  `ai_rewrite_style`, `ai_self_critique`, `ai_chain_of_thought`,
  `ai_debate`, `ai_multi_model_compare`, `ai_context_pack_smart`, and
  `ai_stack_probe`. These are lexical/rule-based pblang fallbacks and do not
  call Ollama or a provider.
- quantum helpers: `quantum_circuit_simulate`, `quantum_grover_search`, and
  `quantum_shor_factor`. These are small educational simulations/fallbacks, not
  a high-performance quantum runtime.
- web/research/notification planners: `web_dns_lookup`, `web_tls_inspect`,
  `web_search`, `web_api_call`, `web_download_file`, `web_rss_fetch`,
  `web_screenshot_url`, `research_arxiv_search`, `research_arxiv_download`,
  `notify_desktop`, `notify_email`, and `notify_webhook`. These validate
  inputs, build URLs/argv plans, surface public-profile blocking, and mark
  private-host SSRF risk; they do not make network, mail, desktop, or browser
  calls yet.
- media/OCR/speech/screenshot planners: all catalogued `audio_*`, `image_*`,
  `ocr_*`, `screenshot_*`, and `speech_*` tools now have native pblang
  handlers. Metadata/info-style tools return file hints and command plans;
  transform/capture/transcription tools return bounded ffmpeg/ImageMagick/
  Tesseract/speech-engine plans with gate requirements. They do not execute
  external binaries yet.
- network/IoT planners: all catalogued `net_*` and `iot_*` tools now have
  native pblang handlers. They validate hostnames, ports, interfaces, serial
  devices, GPIO/I2C/CAN parameters, and produce command/protocol plans with
  private-host risk markers where useful. They do not scan networks, open
  sockets, write GPIO/serial state, send SMS, or touch hardware directly.
- reverse-engineering helpers: all catalogued `re_*` tools now have native
  pblang handlers. `re_entropy`, `re_strings`, and `re_pattern_search` perform
  local bounded file analysis; the remaining binary-analysis actions return
  bounded `file`/`readelf`/`objdump`/`binwalk`/`xxd`/`strace` style plans.
- sandbox execution planners: `sandbox_docker_run`, `sandbox_eval_code`, and
  `sandbox_script` validate interpreters, paths, programs, and return gated
  plans. They do not execute untrusted code. `sandbox_exec`,
  `sandbox_file_watch`, and `sandbox_network_request` are separately bounded
  trusted effects described above; none is published to public MCP discovery.
- final catalog-completion handlers: the remaining agent wait/sync tools,
  thinking-session log tools, Ollama plans, advanced `algo_*` helpers,
  `code_*` heuristics, gzip/archive/PDF/QR/document conversion plans,
  CSV/JSONL/timeseries/parquet data helpers, SQLite plans, remaining archive
  plans, git write/stash/worktree plans, protection checks, and privileged
  `sys_*` action plans. The generated Rust catalog reports 100% native PBLang
  routing coverage. This is not functional completion.

## Performance Notes

pblang already has a transparent Cranelift JIT path in `stdlib/jit.sapp`. For
eligible numeric bytecode functions, run with:

```sh
PBLANG_JIT=1 pblang run main.sapp --allow-all -- status
```

This port does not need direct register/memory primitives yet. The current
translation work is mostly string, JSON, catalog, and filesystem logic, where
correctness and bounded memory behavior matter more than raw register-level
codegen. Low-level runtime optimization belongs in `pl-dev/pblang` once a
measured pblang benchmark shows the VM/JIT is the blocker.

`pblang run main.sapp --allow-all -- status` reports:

- `generated_tool_count: 556`
- `native_catalog_tool_count: 556` (`native_tool_catalog_count: 562` includes
  private product-only tools)
- `catalog_routing_coverage_percent: 100` (`catalog_completion_percent` remains
  a backward-compatible alias for routing coverage, not functional completion)
- `functional_completion_measured: true`
- `functional_classification_coverage_percent: 100`
- `functional_counts: { complete: 101, plan-only: 133, blocked: 22, missing: 300 }`
- `functional_completion_percent: 18.165467625899282`
- `production_ready: false`

These values are derived from the current generated catalog and may only rise
when strict schemas and named regression evidence are added. The server does
not advertise `missing` or `blocked` tools through MCP.

The current entry-level pattern audit of `src/file_tools.sapp` is clean, but a
dependency-wide whole-program audit of that large import graph was stopped
after about two minutes at roughly 5.0 GiB RSS. It is therefore
resource-blocked evidence, not a completed security audit; the focused
descriptor/crypto analyses and regression suites do not replace that missing
whole-program result.

On Linux, project reads now resolve every component with `openat` plus
`O_NOFOLLOW` and copy at most `max_bytes + 1` into an anonymous `memfd` before
the VM loads bytes. This prevents symlink/namespace escape and pre-quota whole-
file allocation. Other operating systems remain lexical-only and are not
claimed race-resistant. The completed `format_prefix_lines` contract also has
strict schema, Unicode, default-prefix, and bounded-output regression tests.

Fourteen deterministic algorithm tools now have strict schemas and parity
tests: exact decimal `algo_fibonacci`; bounded primality, factorization, and
sieve; sorted string-set operations; linear-time moving average; percentile;
Unicode run-length encoding; exact signed-i128 base conversion; saturating
u128 combinations and permutations; UTF-8 byte entropy; deterministic Unicode
character frequency; and numeric top-k. Unverified or only partially portable
algorithm routes remain absent from MCP.
Five additional numeric contracts now match the reference wire behavior:
binary lower/upper insertion bounds, bounded histograms, complete Tukey-IQR
metadata, min-max/population-z-score/robust normalization, and rolling
population statistics. Rolling statistics use sliding Welford state and
monotonic min/max queues instead of allocating and sorting every window.
The bounded graph group now includes deterministic natural-order DFS,
deterministic Kahn topological sorting with cycle-node evidence, and weighted
Dijkstra path reconstruction. Public and direct-call boundaries cap graphs at
256 total nodes and 4,096 edges; Dijkstra accepts finite non-negative weights
only and returns a fail-closed no-path result.
Five text/math contracts are additionally verified. Edit distance is exact over
Unicode scalars within a 4,000,000-cell budget and never truncates or returns an
approximation. N-gram Jaccard uses map-backed sets with bounded Unicode input.
Numeric cosine rejects mismatched, empty, non-finite, oversized, and zero-norm
vectors instead of truncating inputs. Roman numerals accept canonical integers
in `1..3999`, while the old direct-call `value` alias remains compatible. Text
hashing exposes only the real native SHA-256 implementation; unsupported hash
names fail closed instead of returning a mislabeled digest.
Pearson correlation and ordinary least-squares regression now use stable online
paired moments, enforce equal bounded arrays, and reject non-finite values.
Spearman correlation uses deterministic merge-sorted average ranks, including
the reference `1e-12` tie tolerance. Regression rejects constant-x inputs rather
than returning an artificial zero slope. A near-limit benchmark exposed and a
regression test now covers rank writes back to non-sorted original positions.
Matrix operations now validate non-empty rectangular finite matrices at both
the schema and direct-call boundaries, with a `64x64` / 4,096-cell cap.
Transpose and multiplication enforce dimensions, determinant uses partial
pivoting, and inverse is a real Gauss-Jordan implementation with partial
pivoting. Jagged, incompatible, non-square, and singular inputs fail closed.
Dataset-preparation contracts are now bounded and deterministic. Text chunks
use Unicode-codepoint offsets, explicit `max_chunks`, accurate truncation
metadata, and a 250,000-character response budget that limits pathological
overlap amplification. Dataset quality accepts only bounded text records,
groups exact duplicates behind collision-aware SHA-256 buckets, never echoes
record contents, and returns canonical length/duplicate statistics. Label
distribution rejects silent coercions and deterministically orders equal-count
labels while returning proportions, entropy, majority/minority, and imbalance.
Classification metrics no longer use the placeholder paths. Confusion matrices
are dense, deterministically label-ordered, dimension-checked, and include
per-label, macro, and weighted metrics. ROC-AUC uses merge-sorted average ranks,
handles equal-score ties without input-order bias, validates explicit binary
labels, and returns real fixed-threshold confusion metrics instead of `0.5`.
MinHash no longer collapses every document to one hash and binary similarity.
The signature contract uses a deterministic, exact-in-PBLang 24-bit prime hash
family over Unicode character shingles, supports 1..256 hashes, and enforces a
two-million shingle/hash work budget. Signature comparison reports positional
match ratios, while text comparison returns exact shingle Jaccard similarity.
Task scheduling now performs deterministic DAG validation and earliest-start
calculation instead of returning input order. It rejects duplicate IDs and
edges, unknown dependencies, invalid durations, oversized graphs, and cycles;
successful output includes every task's earliest finish and the true makespan.
Stratified splitting now groups by real labels, deterministically ranks members
from the supplied seed, rounds validation counts per class, and returns sorted
indices plus per-label allocation metadata. Invalid ratios, seeds, labels, and
oversized inputs fail instead of falling back to every-N-position splitting.
Bootstrap mean intervals now perform real deterministic percentile resampling
instead of a normal-approximation placeholder. Samples, confidence, seed,
numeric values, and a two-million-draw CPU budget are validated explicitly;
output includes the observed mean, percentile interval, and actual draw count.
Bloom filtering now uses a real bounded bit array and deterministic double
hashing rather than exact set membership labeled as probabilistic. Build and
query operations share one validated contract, preserve the legacy
`probable_member` response alias, and reject malformed items, excessive memory,
or excessive hash work before allocation and execution.
K-means now runs deterministic bounded Lloyd iterations instead of assigning
clusters round-robin. It validates rectangular finite vectors, preserves empty
centroids safely, resolves distance ties by lowest cluster index, reports real
centroids/inertia/convergence, and enforces a 50,000,000 distance-component CPU
budget before iteration.
Fourier analysis now uses an actual radix-2 Cooley-Tukey transform for power-of-
two signals and a bounded exact DFT fallback otherwise. Both paths return the
reference-compatible normalized half spectrum; malformed/non-finite samples,
oversized signals, and quadratic fallback work above one million terms fail
before execution.
CSV analysis now uses the shared RFC-aware PBLang parser rather than splitting
records and fields on raw newlines and commas. It validates quote structure,
CRLF, header uniqueness, row shape, UTF-8 preservation, cell and work limits,
and returns bounded previews plus numeric/null column statistics. The legacy
numeric `columns` field remains compatible; detailed records are exposed as
`column_stats`. The shared CSV quoted path now scans UTF-8 bytes linearly rather
than repeatedly materializing codepoint slices.
JSONL diffing now performs deterministic deep structural comparison either by
record position or by a typed scalar key. Malformed/non-object lines, missing
or duplicate keys, and unsupported composite keys fail closed rather than being
silently dropped or overwritten. Aggregate counts remain exact when bounded
change details reach their record or 250,000-character response ceiling.
Time-series detection now uses an O(n) sliding Welford window rather than
recomputing each window. It validates finite bounded samples, reports global
population statistics and exact anomaly counts, and bounds detailed anomaly
records independently from aggregate results. The rolling population z-score
includes the current sample to preserve the reference wire contract.
Regex extraction now executes the PBLang runtime's RE2-style engine rather than
substring matching. It reports line-local matches and numbered/named captures,
rejects malformed and empty-string patterns, preserves exact total counts under
bounded detail truncation, and exposes only inline bounded text through MCP.
Line-safe patterns use a single-compile fast path; ambiguous newline-capable
patterns retain a bounded line-by-line fallback.
JSON flattening now has a strict recursive contract rather than an unbounded
hard-coded-dot helper. It supports configurable separators and array styles,
preserves empty containers and root scalars, rejects ambiguous flattened-key
collisions, and enforces depth, key-count, key-length, input, and output limits.
Regex line filtering now executes real per-line RE2-style matching instead of
substring containment. It supports scoped case-insensitive matching, rejects
invalid expressions rather than returning unfiltered data, normalizes CRLF,
caches repeated log lines, and reports exact kept/dropped counts independently
from bounded output truncation.
Context compression now implements four bounded deterministic modes rather than
one implicit truncation path: exact prefix truncation, balanced head/tail,
complete-line selection, and whitespace-dense output. Optional line
deduplication preserves first occurrence order, Unicode slicing remains safe,
and strict input, output, mode, integer, and boolean validation applies through
both direct and MCP calls.
File compression now uses one confined project snapshot and the same verified
context-mode engine. It supports bounded 1-based line ranges, exact source and
selection metadata, and strict path/range/schema failures. Linux reads retain
the component-wise `openat`/`O_NOFOLLOW` boundary rather than reopening the path
between selection and compression.
Code-language detection now combines deterministic extension mapping with
bounded content scoring for PBLang and common systems, application, web, and
data languages. Results include confidence, concrete signals, and explicit
extension/content conflict evidence. Content overrides remain path-confined,
while file-backed detection uses one secure project snapshot on Linux.
Import extraction now uses language-specific bounded parsing for PBLang, Rust,
Python, JavaScript/TypeScript, Go, JVM languages, C/C++, Ruby, PHP, Swift, C#,
shell, and CSS. It skips comment-only false positives, supports Go import
blocks, classifies standard/local/external dependencies, preserves exact totals
when details are capped, and reads one confined source snapshot.
Complexity analysis now counts every lexical decision occurrence after removing
strings and comments, rather than adding one point per keyword family. It
returns decision-kind totals, line statistics, per-function ranges and risk
levels, exact aggregate counts under bounded details, and secure source
metadata for file-backed analysis.
`code_ast_dump` now returns an explicitly lexical, language-aware structural
outline instead of claiming a semantic AST. It extracts definitions, types,
imports, constants, and package declarations with source order, nesting depth,
kind totals, strict node/detail bounds, and secure snapshot metadata. The wire
contract exposes `semantic_ast: false` so callers cannot confuse it with parser
or type-system output.
Dead-code hints now build a bounded cross-file identifier index from confined
source snapshots instead of searching for `unused` text. Definitions,
entrypoints, public APIs, exact lexical reference counts, scan budgets, read
errors, and incomplete scans are reported explicitly. Results remain
non-destructive conservative hints and never claim semantic reachability.
The first four agent-bus read contracts are now complete: `agent_ping`,
`agent_bus_status`, `agent_recent`, and `agent_get_message`. They parse a
bounded, confined JSONL snapshot, reject malformed and oversized records,
report exact truncation/record-budget state, preserve fractional millisecond
timestamps emitted by the current PBLang clock, and require a canonical safe
message ID for public lookup. Internal fixture-path overrides are never
accepted through MCP. These are local durable-bus reads, not an authenticated
distributed queue or network transport.
The next read group completes body-only `agent_bus_search`, strict
DM/broadcast `agent_inbox`, deduplicated single-snapshot `agent_multi_inbox`,
and ordered `agent_thread`. Inbox polling uses `ts_ms > since_ts_ms`, while
thread slicing intentionally preserves the reference contract's inclusive
`ts_ms >= since_ts_ms`. All four fail closed on incomplete bounded scans.
Filtering prevents accidental cross-inbox results, but it is not session-bound
multi-tenant authorization: a client authenticated to the current MCP endpoint
can still request another agent identity until the server binds identities to
individual authenticated sessions.
Topic, roster, compact, and coordination aggregates now derive from one
immutable bus snapshot per request. Topics are ordered by most recent activity
with exact first/last timestamps; roster output retains compatibility maps and
adds per-sender kind counts plus recent activity rows; compact responses cap
included body text at 100,000 characters. Deterministic single-snapshot output
avoids the inconsistent multi-read views produced by the former implementation.
Agent-bus writes no longer use race-prone path append. On Linux they acquire a
descriptor-bound kernel lock, load at most 1 MiB, append one validated record,
and publish the complete log with an atomic rename. IDs use secure entropy, and
`extra` fields cannot replace canonical identity, timestamp, routing, kind,
topic, or body fields. The lock file contains no payload; its mode-verification
state is observable because some removable/shared filesystems do not persist
Unix mode bits even after successful `fchmod`.

`agent_inbox_wait` and `agent_topic_wait` perform an immediate first probe,
then bounded adaptive polling between 50 and 2,000 ms. Public-profile waits are
capped at 45 seconds and return structured ready/timeout state. Client-side
polling remains preferable when the caller can avoid holding one MCP request.
The sync tools implement a persisted two-phase prepare/confirm round under
`.mint-mcp/agent-sync/`: unique explicit participants, deterministic ordering,
deadlines, idempotent confirmations, participant authorization, atomic state,
kernel-lock serialization, and prepare/confirm audit records. Any failed
prepare publication aborts the round. Snapshots are capped at 65,536 characters
and obvious secret-bearing payloads are rejected. This is same-host durable
coordination, not distributed consensus, remote authentication, or a network
message broker; mutating sync tools remain unavailable through public MCP.
The public `convert_format` contract is text-only, strictly enumerated,
read-only, structurally safe for escaped JSON, and capped for input and output
growth. File output and unverified format/transcoding modes remain private.

Measured on the current host after immutable catalog caching:

- warm `catalog_status` median: `0.0156 ms` (previous baseline `265.7000 ms`),
- first-page `tools/list` median: `0.2539 ms` (previous `0.3713 ms`),
- `tools/call text_stats` median: `0.2134 ms`.
- 3,000-value / 1,000-window moving average median: `1.8889 ms`, down
  from `397.5054 ms` for the prior nested-window implementation (`210.44x`).
- 3,000-line native line sort median: `2.6848 ms`; the former implementation
  is recorded as a correctness failure because string `>` is invalid PBLang.
- 1,200-value / 400-window rolling statistics median: `4.5508 ms`, down from
  `174.7166 ms` for the former allocate-and-sort path (`38.39x`).
- Near the graph contract limit (256 nodes, 3,960 edges), warm medians are
  `28.9705 ms` for deterministic Dijkstra with path reconstruction,
  `6.0349 ms` for topological sort, and `3.7058 ms` for DFS.
- Text/math warm medians are `7.7249 ms` for 2,500-character map-backed n-gram
  Jaccard, `25.0256 ms` for 10,000-dimensional cosine, and `95.2825 ms` for
  exact 256x256 Levenshtein. SHA-256 over 160,000 bytes measured `0.4780 ms`
  median, but one outlier made that five-run sample unstable.
- For 10,000 paired values, warm medians are `26.9465 ms` for online Pearson,
  `27.0554 ms` for online OLS, and `302.5706 ms` for tie-aware Spearman. The
  latter performs two deterministic `O(n log n)` ranking passes.
- Validated matrix warm medians are `9.1104 ms` for 32x32 multiplication,
  `0.4277 ms` for a pivoted 12x12 determinant, and `1.0073 ms` for a pivoted
  12x12 inverse, all with excellent stability.
- Dataset-contract warm medians are `18.1885 ms` for chunking 120,000 Unicode
  characters, `157.6870 ms` for collision-safe quality analysis of 10,000
  records, and `7.6130 ms` for 10,000 labels across 100 classes. All three
  five-run samples had excellent stability.
- Classification medians are `21.9836 ms` for a 10,000-sample, 100-class dense
  confusion matrix and `184.2310 ms` for tie-aware rank AUC over 10,000
  samples. Both five-run samples had excellent stability.
- MinHash medians are `314.3267 ms` for 64 hashes over 5,222 unique shingles
  and `458.0042 ms` for exact Jaccard over two 18,890-character texts. These
  are stable but remain optimization targets in the VM/map path.
- Earliest-start scheduling of the full 2,000-task public limit with 2,496
  dependency edges has a `26.8462 ms` median and `27.9074 ms` p95.
- Stratified splitting of 10,000 samples across 100 classes has a `202.8955 ms`
  median and `206.5339 ms` p95 with excellent stability.
- The maximum two-million-draw bootstrap workload has a `1005.0278 ms` median
  and `1007.5146 ms` p95. It is a bounded batch path, not an interactive target.
- Bloom build over 10,000 items with 16 hashes and 100,000 bits has a
  `267.0554 ms` median and `267.8798 ms` p95; querying the same fixture has a
  `165.1846 ms` median and `166.6750 ms` p95. Both samples are stable.
- Deterministic Lloyd k-means over 5,000 four-dimensional points and eight
  clusters converges in two iterations with a `134.8132 ms` median and
  `135.1944 ms` p95. The five-run sample has excellent stability.
- The radix-2 FFT over 16,384 samples has a `132.7715 ms` median and
  `133.6070 ms` p95 with excellent stability. Its two generated tones measure
  `0.4999992` and `0.2499996`, matching the expected normalized amplitudes.
- RFC-aware analysis of 10,000 rows by eight columns, including quoted commas
  and escaped quotes, has a `770.2507 ms` median and `773.2126 ms` p95 with
  excellent stability. The previous quoted path exceeded 30 seconds, so the
  measured implementation is at least `38.95x` faster on this fixture; peak
  process RSS was `176,624 KiB`.
- Key-indexed structural diff of two 10,000-record JSONL streams has a
  `229.5354 ms` median and `240.0575 ms` p95 with excellent stability. Ten
  modified records were found, 9,990 were unchanged, and peak process RSS was
  `91,820 KiB`.
- Sliding anomaly detection over 100,000 samples with a 512-sample window has a
  `219.6626 ms` median and `228.3757 ms` p95 with excellent stability. It found
  all ten injected spikes and peak process RSS was `18,640 KiB`.
- RE2-style extraction of 10,000 IPv4 matches has a `65.7668 ms` median and
  `67.8760 ms` p95 with excellent stability. Reusing one compiled whole-text
  scan reduced the former per-line compile path's `1,208.7327 ms` median by
  `18.38x`; peak process RSS was `26,400 KiB`.
- Flattening 10,000 nested objects into 20,000 scalar entries has a
  `107.3191 ms` median and `109.6069 ms` p95 with excellent stability; peak
  process RSS was `45,840 KiB`.
- Filtering 6,000 repeated log lines with a real regex has a `4.0933 ms` median
  and `4.6516 ms` p95 with stable results. It removed all 600 matching lines;
  peak process RSS was `20,280 KiB`.
- Deduplicating and head/tail compressing 5,000 lines to exactly 12,000
  characters has a `9.0342 ms` median and `14.6801 ms` p95; peak process RSS
  was `20,260 KiB`. The seven-run sample is unstable, so these values are a
  local observation rather than a stable performance claim.
- Confined reading, deduplication, and head/tail compression of the 623-line
  `completion_tools.sapp` source has a `2.1321 ms` median and `2.2106 ms` p95
  over seven runs with excellent stability. The output is exactly 12,000
  characters and Linux reports a race-resistant snapshot.
- Extension/content classification of a generated 4,000-line, 122,939-character
  PBLang source has a `0.1602 ms` median and `0.1750 ms` p95 over nine runs with
  excellent stability. PBLang was detected with high confidence and two
  independent syntax signals.
- Secure language-aware extraction from the 996-line, 43,975-character
  `completion_tools.sapp` has a `45.6526 ms` median and `46.4691 ms` p95 over
  nine runs with excellent stability. It returned all three dependencies and
  retained the Linux race-resistant read boundary.
- Lexical cyclomatic analysis of the 1,218-line, 53,912-character completion
  module has a `398.0867 ms` median and `403.9857 ms` p95 over seven runs with
  excellent stability. It found 501 total complexity across 63 functions. This
  is correct but remains a measured optimization target because repeated
  per-line regex evaluation dominates the runtime.
- Secure lexical outlining of the 1,371-line, 63,323-character completion
  module has a `309.5173 ms` median and `314.3976 ms` p95 over seven runs with
  excellent stability. It returned all 296 structural nodes and explicitly
  reported `semantic_ast: false`.
- Bounded dead-code indexing of 100 source files and 930,380 characters has a
  `2,297.9189 ms` median and `2,324.8185 ms` p95 over three runs with excellent
  stability. The run correctly reports `scan_complete: false` because the
  100-file benchmark budget was reached.
- Secure parsing and recent-message selection from the agent-bus fixture has a
  `0.1462 ms` median and `0.1645 ms` p95 over nine runs with stable results.
  Correctness sentinels verify three valid records, two malformed records,
  strict timestamp filtering, exact byte/character metadata, and the Linux
  race-resistant snapshot boundary.
- One hundred immediate, fixture-backed inbox probes have a `19.5968 ms` batch
  median (`195.97 us` per probe), `20.9191 ms` p95, and excellent stability.
  A full one-participant persisted prepare plus confirm round has a `52.1355 ms`
  median and `54.2254 ms` p95 over nine excellent-stability runs. The latter
  includes kernel locks, atomic state publications, and durable prepare/confirm
  audit messages; it is not an in-memory dispatch benchmark.
- Three inboxes derived from one confined agent-bus snapshot have a `0.1807 ms`
  median and `0.2015 ms` p95 over nine runs with stable results. The fixture
  verifies DM/broadcast selection, self-broadcast exclusion, identity
  deduplication, and strict incremental timestamps.
- A full single-snapshot coordination aggregate over the deterministic fixture
  has a `0.2725 ms` median and `0.3034 ms` p95 over nine stable runs. It derives
  exact status, four sender rows, two topics, and six recent records from one
  confined parse.
- One complete authenticated model-coordination round, including canonical
  request/answer/review creation, three HMAC-SHA256 operations, validation,
  quorum selection, replay checks, and capability intersection, has a
  `1.0701 ms` median and `1.3402 ms` p95 over nine stable warm runs. This
  measures the in-process protocol primitive, not network transport or model
  inference.
- A warm `file_stats` scan of a deterministic 32 KiB prefix from a 64 KiB
  binary fixture through the held descriptor and memfd path has an `8.8062 ms`
  median and `10.1383 ms` p95 over 15 runs with stable results. Single-file
  descriptor metadata has a `0.6956 ms` median over nine runs; scheduling noise
  makes that sub-millisecond distribution unstable. A maximum 30-path batch
  has a `17.5410 ms` median and `20.2042 ms` p95 over five stable runs. This is a
  safety-first baseline, not a competitor comparison; it includes descriptor
  traversal, snapshot creation, byte scan, UTF-8/base64 preview construction,
  and structured result creation.
- Warm ENCV2 over a deterministic 4 KiB payload has a `5,012.0906 ms` median
  encrypt latency and `5,220.0913 ms` median decrypt latency over three samples
  each. The final SHA-256 round trip is exact. This exposes the current
  performance limit honestly: pure-PBLang PBKDF2 at 210,000 rounds plus one
  bounded native-worker process per operation is security-correct but not yet
  suitable for latency-sensitive bulk encryption. The lazy C99 worker build is
  excluded from these warm distributions.
- A warm immutable `repository_get_file_content` operation that resolves
  `HEAD`, validates object kind and size, and reads a bounded README blob has a
  `5.5137 ms` median and `5.7122 ms` p95 over nine runs. This includes four
  bounded Git subprocesses and descriptor-bound repository setup; it does not
  measure cold disk cache, remote repositories, or working-tree reads.
- A 64 KiB immutable checksum snapshot has a `524.6211 ms` BLAKE3 median and
  `834.5356 ms` SHA-256 median over seven warm runs. Both distributions were
  stable. The implementation is portable pure PBLang and correctness-complete,
  but this throughput is a measured optimization target for large files.
- A 400-line in-memory unified diff with six separated replacements has a
  `120.1216 ms` median and `122.5533 ms` p95 over seven warm runs (`2.17%` CV).
  The result contains 12 edit operations and six hunks. This is a stable
  correctness-first baseline; the bounded dynamic-programming edit region is a
  measured optimization target for larger dissimilar inputs.

These are in-process warm results from `bench/functional_registry_bench.sapp`,
not process startup measurements. The status improvement is roughly 16,000x;
the large mean/variance is caused by a single first-sample cache population.

## Remaining Depth Work

The catalog is now fully covered by native pblang handlers, but not every
handler has Rust-equivalent execution depth. The remaining work is deeper
runtime parity:

1. Replace command-plan handlers with real execution only after pblang has the
   Rust server's command allowlist, argv validation, profile gates, and audit
   logging fully ported.
2. Move the next coherent low-risk tool group from `missing` to complete only
   after strict schemas, bounded native behavior, focused tests, and benchmarks.
3. Add native gzip/archive/PDF/QR/document/SQLite/parquet libraries or audited
   external-binary wrappers.
4. Add runtime async/task primitives so the completed bounded wait tools can
   suspend without occupying one synchronous VM worker between probes.
5. Add stronger binary byte APIs for reverse-engineering tools so pblang can
   analyze arbitrary binary data without treating it as text.
6. Keep the semantic suite as the gate: no generated catalog entry should ever
   regress to `catalog-only`.

Current verification uses `pblang test semantics` with resource-aware workers.
Across the complete run and the corrected focused rerun, all 57/57 semantic
files pass, including forced-cold concurrent publication of the
PBLang-native crypto worker. The shared PBLang semantic suite also passes
772/772 from the previous full baseline; the new verified child-descriptor
handoff additionally passes its focused `linux_dirfs` semantic contract. The dominant
PB-MCP test cost is still the legacy full-port integration file, not these warm
algorithms.
The watcher change test launches a fixed PBLang mutator through `/bin/sh` only
as test orchestration because the current runtime has no nonblocking process
handle. Production watcher code never invokes a shell; removing this bootstrap
exception requires a PBLang runtime process-handle API.
The network semantics contract is deterministic and offline. The opt-in live
test at `tests/integration/pb_mcp_sandbox_network_live_test.sapp` verifies a
real pinned TLS POST, JSON body, and custom header round trip; it stays outside
the default suite so an external provider outage cannot create false release
failures.
The broad `completion_tools.sapp` lint still reports three pre-existing
offset-sensitive warnings; build, focused type checks, runtime tests, and the
entry-scoped security audit pass, but this residual lint debt remains open.

## Boundary

This is not a wrapper around the Rust binary. It is pblang code. The generated
catalog is copied from Rust source only to keep the port aligned while modules
are translated one by one.
