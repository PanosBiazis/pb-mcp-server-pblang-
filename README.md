<div align="center">

<img src="assets/brand/icon.svg" width="88" height="88" alt="PB-MCP icon" />

# PB-MCP-Server (`PBLang`)

**Sovereign, Zero-Dependency Model Context Protocol (`MCP 2025-06-18`) Server written 100% in Pure [`PBLang`](https://github.com/PanosBiazis/pblang) (`.sapp`)**

[![Version](https://img.shields.io/badge/version-v1.0.0%20Public%20Edition-0A84FF?style=for-the-badge)](CHANGELOG.md)
[![Live MCP Tools](https://img.shields.io/badge/MCP%20Tools-1%2C033%20Live%20(%201%2C185%20Handlers)-10B981?style=for-the-badge)](#v100-public-edition)
[![MCP Protocol](https://img.shields.io/badge/MCP-2025--06--18%20Tools%20%7C%20Resources%20%7C%20Prompts%20%7C%20SSE-6366F1?style=for-the-badge)](#v100-public-edition)
[![Web UI](https://img.shields.io/badge/Web%20Dashboard-Zero--JS%20%7C%2010%20Languages%20%7C%20Grade%20A%2B-F59E0B?style=for-the-badge)](#v100-public-edition)
[![Security](https://img.shields.io/badge/Security-Fail--Closed%20%7C%20Strict%20CSP%20%7C%20Zero%20Telemetry-00C7B7?style=for-the-badge)](SECURITY.md)

<!-- repository-navigation:start -->
[Documentation](docs) · [Examples](examples) · [Tests](tests) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md) · [Release Guide](RELEASES.md) · [Releases](https://github.com/PanosBiazis/pb-mcp-server-pblang-/releases)
<!-- repository-navigation:end -->

</div>

---

## `v1.0.0` Public Edition — `1,033` Live MCP Tools · `1,185` Handlers · Full MCP `2025-06-18` (`Tools + Resources + Prompts + SSE`) · `10`-Language Zero-JS Web Dashboard (`/ui`, Grade `A+`) · Isolated KVM VM & 8-Target Multi-OS Emulator Verified

### Quick Start (Any OS: Linux, Windows, macOS, ARM64, FreeBSD)
```bash
# Check live tool surface & health
pblang run main.sapp -- status

# Start stdio MCP server (for any MCP client)
pblang run main.sapp -- stdio

# Start HTTP + SSE + 10-Language Zero-JS Web Dashboard (http://127.0.0.1:8090/ui)
pblang run main.sapp -- serve 8090

# Run sealed offline stdio server (275 zero-network sovereign tools)
pblang run tools/offline_stdio.sapp
```

### Verified Capabilities Matrix

| Capability | Status | Live Measured Proof |
| :--- | :---: | :--- |
| **MCP `tools/list` & `tools/call`** | ✅ **100%** | **`1,033` live MCP tools** (`11` pages, `0` duplicates), **`1,185` native handlers**, **`997` catalog entries**, `0` blocked/missing |
| **MCP `resources`, `prompts` & `SSE`** | ✅ **100%** | `5` read-only sovereign resources (`pb-mcp://*`), `5` structured prompts, `GET /events` & `GET /mcp` SSE, `GET /openapi.json`, `GET /selftest` |
| **Offline Sealed Stdio Subset** | ✅ **100%** | **`275` zero-network tools** (`76/76 PASS`): Unified Compiler Pipeline (`5` profiles + SHA-256 cache), Affine Ownership/Defer, Strict-Int/`@nogc`/`@arena`/Checked 3-ISA Asm, 8-Target Strict-`W^X` Linker, UI Vision `v6.0`, Global `0mW-TX` Radio/TV, Stratum 44 Rank-128 Greek Bridge |
| **Cross-OS & Cross-Device Visual UI** | ✅ **Grade A+** | **`10` languages** (`EL, EN, DE, FR, ES, IT, PT, ZH, JA, AR` with `dir="rtl"`), Obsidian Dark + Auto Light + AAA+ High-Contrast, inline SVG category chart, `/ui/tool` schema inspector, `0` `<script>` tags, responsive on Desktop/Mobile/Tablet/Router + `8` responsive SVG charts (`src/chart_tools.sapp`) |
| **Standalone Clean-Clone KVM VM Verification** | ✅ **100%** | Verified live inside an isolated hardware-virtualized **KVM Linux 6.14 VM** (`114/114 PASS`, zero sibling-repo dependencies via bundled `src/cleanroom/*` fallback) |
| **Multi-OS 8-Target Emulator & Micro-VM Prism** | ✅ **100%** | All `8` OS×ISA strict-`W^X` binaries (`Linux`, `FreeBSD`, `Windows PE32+`, `macOS Mach-O 64` × `x86_64`/`AArch64`) executed via Pure-`PBLang` CPU emulator + `4` Micro-VM Prism guests (`6/6 PASS`) |
| **Security & Privacy** | ✅ **Verified** | Fail-closed capability gates, anti-SSRF, strict CSP, `0` telemetry, `0` hardcoded secrets/host paths across all `1,393+` tracked files |
| **Cross-OS Filesystem Handle Gate** | ⚠️ **Honest Gate** | Linux & macOS handle backends ready; Windows `NtCreateFile` bridge implemented and verified fail-closed (`windows_physical_verification_pending: true` remains active until `tools/run_windows_dirfs_matrix.sapp` is executed on a physical Windows x86_64 host) |

## `v0.6.0` — Sovereign `PBLang v5.1.0` Pillars: Embedded ACID/SQL/BM25/Parquet `PBDB`, `PDF/A-3b` + AADE `myDATA` + `PAdES`, Linear-Time `PikeVM` Regex, Live Vulkan `SPIR-V 1.5` & OpenCL GPU Compute, and `CycloneDX 1.5` / `SPDX 2.3` SBOMs (`PBLang v5.1.0` & `PB Cleanroom v0.3.0`)

`pb-mcp-server` **`v0.6.0`** upgrades to 100% pure **`PBLang v5.1.0`** (`sovereign zero-rust runtime`) and **`PB Cleanroom v0.3.0`**, eliminates `python3` from CI validation (`tools/ci_source_validation.sapp`), and exposes **5 new deterministic, 100% offline Sovereign MCP tools** (`src/v510_sovereign_pillars_mcp_tools.sapp`) with zero cloud calls, zero SSH, and `0,00 €` external runtime cost:

- **`pbdb_acid_query`** — Embedded ACID B+Tree + WAL SQL engine (`CREATE TABLE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`, `WHERE`, `ORDER BY`, `LIMIT`, parameterized `?` queries), Greek inflectional `BM25` Full-Text Search (`pbdb_fts_index` / `pbdb_fts_search`), and Apache `Parquet v1` (`PAR1` magic + Thrift footer) binary columnar roundtrip (`stdlib:db/pbdb_sovereign_acid_engine.sapp`).
- **`pdfa3_mydata_invoice_build`** — Archival `PDF/A-3b` (`ISO 19005-3`) document & invoice synthesis with `UTF-16BE` Greek/Unicode strings + `ToUnicode` CMap, embedded `AADE myDATA` XML `Associated Files` (`/AF`), `PAdES` `ByteRange` cryptographic digital seal, and independent structural/seal verification (`stdlib:desktop_media/audio_image_pdfa3_engine.sapp`).
- **`pikevm_safe_regex`** — Russ Cox Thompson NFA / `PikeVM` linear-time $O(M \cdot N)$ regular-expression engine (`is_match`, `find`, `captures`, `find_all`, `replace_all`) with formal zero-`ReDoS` guarantee on adversarial nested quantifiers (`stdlib:text/pikevm_linear_regex.sapp`).
- **`gpu_live_spirv_compute`** — Multi-target `@gpu` shader compiler (`Vulkan SPIR-V 1.5` binary words/bytes, `WebGPU WGSL`, `CUDA PTX 8.0`) + live physical `Vulkan` `vkCreateShaderModule` validation and `OpenCL` hardware compute execution with deterministic CPU SIMD fallback (`stdlib:ai/gpu_spirv_wgsl_ptx_npu_compiler.sapp`).
- **`cyclonedx_sbom_generate`** — Canonical reproducible `CycloneDX 1.5` (`pkg:pblang/...` purls + SHA-256 hashes) and `SPDX 2.3` JSON Software Bill of Materials generator (`stdlib:devtools/pkg_init_bench_sbom.sapp`).

## `v0.5.0` — Sovereign IP & Binary Provenance, 3D PBR + SAH-BVH Engine, 68-Widget Enterprise UI, Pure-PBLang Mobile DEX/APK & Mach-O, Polyglot OpenAPI/ISO-20022/QR, Full-Stack Local Quantum & Cleanroom v0.2.0 (`PBLang v4.0.0` & `PB Cleanroom v0.2.0`)

`pb-mcp-server` **`v0.5.0`** upgrades to **`PBLang v4.0.0`** and **`PB Cleanroom v0.2.0`** and exposes the deterministic, 100% offline Sovereign MCP tool **`pblang_v4_omni_studio_ip_and_quantum`** (`src/v4_omni_studio_ip_quantum_tools.sapp`) with zero cloud calls, zero SSH, and `0,00 €` external runtime cost:

- **`mode: "ip_provenance"`** — Sovereign IP, Copyright, SPDX licensing (`MIT`, `Apache-2.0`, `BSD-3-Clause`, `GPL-3.0-only`, `MPL-2.0`, `Unlicense`), Stealth identity redaction (`policy_stealth`), deterministic epoch `1970-01-01T00:00:00Z`, and binary/web provenance sealing, inspection, tamper detection, ownership claim verification, and lossless unsealing (`policy_default`, `policy_free`, `policy_stealth`, `seal_verify_demo`).
- **`mode: "3d_pbr_bvh"`** — Cook–Torrance metallic-roughness PBR BRDF evaluation, multi-mesh SAH-BVH spatial acceleration, bounded deterministic ray-tracing (with optional `<svg>` projection), GPU/SIMD backend probing, and impulse-based rigid-body physics simulation.
- **`mode: "enterprise_ui_68"`** — 68-component Enterprise UI registry, $O(\text{visible})$ virtualized `DataGrid` scaling to `1,000,000+` rows, WCAG 2.1 `AAA` contrast & ARIA accessibility auditing (`high_contrast_aaa` theme), desktop GPU command batching, and optional standalone HTML rendering.
- **`mode: "mobile_native"`** — Zero-SDK pure-PBLang in-memory synthesis and independent binary verification of Android Dalvik `classes.dex` (`dex-035`) + 4-byte zipaligned `.apk` (`0x00080003` binary `AXML`, `MANIFEST.MF` SHA-256) and Apple iOS `ARM64 Mach-O` (`0xFEEDFACF` with genuine ARMv8-A A64 instructions).
- **`mode: "polyglot_iso_qr"`** — OpenAPI 3.1 to zero-dependency `.sapp` SDK synthesis, ISO-13616 `IBAN` MOD-97 verification + ISO-20022 `pain.001.001.03` SEPA credit transfer XML generation, and ISO/IEC 18004 Reed–Solomon QR Code `<svg>` encoding.
- **`mode: "quantum_full_stack"`** — 100% local offline `Google Willow` 105-qubit QVM simulation (native `PhasedXZ` + `CZ` ISA transpilation & Hellinger fidelity) + photonic Hong–Ou–Mandel bunching, `1,000`-qubit Aaronson–Gottesman packed stabilizer `GHZ` benchmark, and Rotated `Surface-17` ($d=3,5,7$) QEC syndrome extraction & MWPM decoding.
- **`mode: "cleanroom_v020_spectral"`** — `PB Cleanroom v0.2.0` 2D `8x8` DCT-II + 2D Haar DWT + 2D Radix-2 FFT spectral watermark anomaly detection (`cryptographic_certainty: false`), adaptive mid-band shrinkage cleaning, and Telea Fast-Marching Eikonal + joint bilateral edge-preserving inpainting.

## `v0.4.0` — Tarski CAD, Cooper Presburger, Lean-4-Class CIC Proof Kernel, Neural Handwritten 2D Math OCR & Native SIMD/OpenCL HPC (`PBLang v2.7.0`)

`pb-mcp-server` **`v0.4.0`** upgrades to **`PBLang v2.7.0`** (`stdlib:mathematics.sapp`) and exposes the deterministic, 100% offline Sovereign MCP tool **`pblang_formal_prover_cad_and_hpc`** (`src/formal_prover_cad_hpc_tools.sapp`) with zero network, cloud, or SSH effects:

- **`mode: "cad"`** — Tarski–Collins–Hong Cylindrical Algebraic Decomposition quantifier elimination and decision over $\mathbb{R}$ (`formula`, optional `vars`) via exact Subresultant PRS & Sturm-D5 isolation.
- **`mode: "presburger"`** — Cooper's exact quantifier elimination and decision over $\mathbb{Z}$ (`formula`, optional `vars`) with divisibility certificates and witnesses.
- **`mode: "cic_prove"`** — Lean-4-class De Bruijn Calculus of Inductive Constructions (`CIC`) dependent type kernel proof verification (`goal` or standard library theorem name, optional `tactics` array or `;`-delimited script, or `"--library"` returning the 37-theorem `PBLib` summary with `sorry_count == 0`).
- **`mode: "diophantine_lll"`** — Diophantine local Hasse–Minkowski / Hensel modular obstruction audit (`equation`) and exact-rational `LLL` integer relation / $\overline{\mathbb{Q}}$ algebraic minimal polynomial recovery (`values` or `expr`).
- **`mode: "handwriting_ocr"`** — Offline 154D MLP Neural Handwritten 2D Math OCR (`bitmap`, `strokes`, or `synthesize_expr` freehand roundtrip) with automatic step-by-step symbolic CAS solution.
- **`mode: "hpc_pde"`** — Local workstation C99 SIMD (`AVX-512`/`AVX2`/`SSE2`) + Multi-Core + OpenCL GPU device probe and 2D/3D MG-PCG Poisson PDE solver (`nx`, `ny`, `nz`, `tol`).

## `v0.3.0` — Universal 10-Domain Math Concept Cards, Symbolic 9D SI + Currency + Information Dimensional Analysis & Exact Buckingham Pi (`PBLang v2.6.0`)

`pb-mcp-server` **`v0.3.0`** integrates **`PBLang v2.6.0`** (`stdlib:mathematics.sapp`) and exposes the deterministic, 100% offline MCP tool **`pblang_universal_math_concept_and_si_card`** (`src/math_concept_si_tools.sapp`):

- **`mode: "concept_card"`** *(default)* — Universal 10-Domain Interactive Math Concept Card analyzer (`function_1d`, `equation_inequality`, `linear_algebra`, `statistics`, `calculus_ode`, `probability`, `complex_analysis`, `discrete_number_theory`, `geometry_vectors`, `dimensional_si`). Returns compact structured JSON by default (`include_svg: false`) to prevent context bloat, and renders a self-contained publication-grade `<svg>` when `include_svg: true`.
- **`mode: "si_dimensions"`** — Symbolic 9D SI (`kg`, `m`, `s`, `A`, `K`, `mol`, `cd`) + Currency (`EUR`/`USD`/`GBP`) + Information (`bit`/`B`/`KiB`/`MiB`/`GiB`/`TiB`/`bps`/`Mbps`/`Gbps`) dimensional consistency checker, coherent SI evaluator, and unit-invariance auditor.
- **`mode: "buckingham_pi"`** — Exact rational Gaussian-elimination Buckingham $\Pi$ dimensionless group solver (e.g. Reynolds number $\mathrm{Re}$, aerodynamic drag coefficient $C_D$) from `buckingham_vars: [{ name, unit }]`.
- **`mode: "convert_unit"`** — Coherent and affine (`degC` $\leftrightarrow$ `degF` $\leftrightarrow$ `K`, `EUR` $\leftrightarrow$ `USD`, `GiB` $\leftrightarrow$ `MiB`, `Gbps` $\leftrightarrow$ `B/s`) unit converter with exact dimensional verification.

## Inert browser document review and multi-step literal table transform pipeline

Offline source 0.32.0 adds `browser_document_review` (inert `<article>` HTML import/export, canonical `pblang-browser-document` validation, and CSP-locked standalone page rendering via `stdlib:browser_document.sapp`) and `data_table_transform` (`1..16` step atomic pipeline of `trim`, `deduplicate`, `filter`, `select`, and `sort` over a `1..32` by `1..8` literal Sheet via `stdlib:table_transform.sapp`). See [the browser document contract](docs/BROWSER_DOCUMENT_REVIEW.md), [the table transform contract](docs/TABLE_TRANSFORM.md), and examples ([browser_document_review.sapp](examples/browser_document_review.sapp), [table_transform.sapp](examples/table_transform.sapp)).

## Literal table category count totals and cross-tabulation margins

Offline source 0.31.0 added `data_table_group_totals`: build a 1D category count Sheet with a collision-free `Total` row (`<=30` categories) or a 2D cross-tabulation Sheet with collision-free row, column, and grand total margins (`<=30` row categories by `<=6` column categories) over a caller-supplied literal Sheet (`1..32` rows by `1..8` columns). See [the contract](docs/TABLE_GROUP_TOTALS.md) and [example](examples/table_group_totals.sapp).

## Literal table column profiling and filtering

Offline source 0.30.0 added `data_table_profile`: profile every column of a caller-supplied literal Sheet (`1..32` rows by `1..8` columns) for empty, numeric, and text counts, distinct non-empty values, sum/mean/min/max/population variance, and exact duplicate data rows, with optional case-sensitive literal substring row-index selection (`filter_column` + `filter_query`). See [the contract](docs/TABLE_PROFILE.md) and [example](examples/table_profile.sapp).

## Single-column table key quality

Offline source 0.29.0 added `data_table_key_quality`: inspect one zero-based key column of a caller-supplied literal Sheet (`1..32` rows by `1..8` columns) for blank (`str_trim_empty`) and exact literal duplicate keys without returning cell text or header strings. See [the contract](docs/TABLE_KEY_QUALITY.md) and [example](examples/table_key_quality.sapp).

## Literal table transpose

Offline source 0.28.0 added `data_table_transpose`: transpose a caller-supplied literal Sheet (`1..8` rows by `1..8` columns) while preserving exact UTF-8 cell strings, leading zeros, surrounding whitespace, and formula strings without evaluation. See [the contract](docs/TABLE_TRANSPOSE.md) and [example](examples/table_transpose.sapp).

## Literal table lookup

Offline source 0.27.0 added `data_table_lookup`: enrich a caller-supplied left Sheet with selected columns from a reference right Sheet by exact literal string key matching (`left` or `inner` mode), with explicit provenance (`row_matches`, `source_rows`, `reference_rows`, `unmatched_source_rows`). See [the contract](docs/TABLE_LOOKUP.md) and [example](examples/table_lookup.sapp).

## Literal table unpivot

Offline source 0.26.0 added `data_table_unpivot`: unpivot selected zero-based measure columns of a literal Sheet into `Variable`/`Value` rows while retaining unselected identifier columns in source order. See [the contract](docs/TABLE_UNPIVOT.md) and [example](examples/table_unpivot.sapp).

## Literal CSV import

Offline source 0.25.0 added `data_table_from_csv`: strict comma/semicolon/tab text to a detached literal Sheet, preserving empty cells, zeros, Unicode and formula-shaped strings. No header/type inference or formula evaluation. See [the contract](docs/TABLE_CSV.md) and [example](examples/table_csv.sapp). Candidate verification does not activate an installed client.

## Exact-header row append

Offline 0.24.0 adds `data_table_append_rows`: concatenate two literal Sheets with identical ordered headers, retain one header, preserve row order and duplicates, and return detached rows. That release exposed 82 tools. Both inputs together are limited to 8,192 UTF-8 cell bytes and the result to 32 rows including the header. Caller cells and headers remain private (`safe_to_log:false`). See [the contract](docs/TABLE_APPEND.md). Source delivery and candidate verification do not activate an installed client.

## Named column projection and simultaneous rename

Offline0.23.0 adds `data_table_project_columns`: exact header-name selection, caller-ordered columns and simultaneous renaming with ambiguity/collision rejection. The bounded profile now exposes81 tools; all80 previous descriptors remain unchanged. Output byte limits include renamed headers, and caller text remains private (`safe_to_log:false`). See [the contract](docs/TABLE_COLUMNS.md). Earlier versioned sections below retain historical evidence.

## Typed table ordering and exact integer groups

Offline0.22.0 adds `data_table_sort_rows` and `data_table_group_integer_stats`, bringing the bounded offline profile to80 tools. Existing78 descriptors are unchanged. Explicit multi-key stable sorting and composite-key integer count/sum/min/max preserve literal caller data; numeric cells use strict signed integers up to1e9. See [the full contract](docs/TABLE_ORDER.md) for limits, privacy, examples and verification boundaries.


The offline profile also includes [bounded GPS/board, touch/pen and NFC tools](docs/CONNECTIVITY_INPUT_ACCESS.md), with optional operator-owned per-client tool/target restrictions. Full-server tenant role-count metrics are separate; SSO and physical NFC/pen adapters are not claimed.
The local offline profile now includes four [bounded native archive tools](docs/ARCHIVE_TOOLS.md): standard ZIP packing, full verification/listing, unpacking to named bytes and inert byte previews. No implicit filesystem effects.

The offline source package **0.32.0** exposes **91 tools**, including bounded helpers for people and language-model agents:


- [Inert browser document review & CSP-locked page rendering](docs/BROWSER_DOCUMENT_REVIEW.md)
- [Multi-step literal table transform pipeline](docs/TABLE_TRANSFORM.md)
- [Literal table category count totals and cross-tabulation margins](docs/TABLE_GROUP_TOTALS.md)
- [Literal table column profiling and filtering](docs/TABLE_PROFILE.md)
- [Single-column table key quality](docs/TABLE_KEY_QUALITY.md)
- [Literal table transpose](docs/TABLE_TRANSPOSE.md)
- [Literal table lookup](docs/TABLE_LOOKUP.md)
- [Literal table unpivot](docs/TABLE_UNPIVOT.md)
- [Literal CSV import](docs/TABLE_CSV.md)
- [Exact-header row append](docs/TABLE_APPEND.md)
- [Exact composite-key duplicate groups and counts](docs/TABLE_GROUPS.md)
- [Literal table quality and explicit row previews](docs/TABLE_REVIEW.md)
- [Typed JSON differences and numeric tolerance comparisons](docs/DATA_COMPARISON.md)
- [JSON structure and literal header previews](docs/OFFLINE_STRUCTURE.md)
- [Bounded lexical term and identifier frequencies](docs/OFFLINE_FREQUENCY.md)
- [Inline line analysis: repetitions, lengths and prefixes](docs/OFFLINE_LINE_ANALYSIS.md)
- [Unicode edit distance for short inline texts](docs/OFFLINE_DISTANCE.md)
- [Inline text overlap for context comparison](docs/OFFLINE_SIMILARITY.md)
- [Keyword-ranked inline context selection](docs/OFFLINE_TEXT_TOOLS.md#keyword-ranked-context-offline-0130)
- [Caller-priced turn budgets and the complete 1 MiB offline response cap](docs/AI_TURN_BUDGET.md)
- [RAG context, Unicode feature embeddings and Agent Skills inspection](docs/AGENT_KNOWLEDGE.md)
- [Explicit bounded session memory: add, search, forget, clear, inspect quotas](docs/AGENT_MEMORY.md)
- [Workflow dependency and citation-presence checks](docs/AGENT_ASSISTANCE.md)
- [Research observation windows](docs/RESEARCH_WINDOWS_TOOLS.md)

Start with `ai_workflow_check` to validate declared steps, `ai_rag_context` to
assemble cited caller-supplied text, and `ai_evidence_check` to find missing
citation IDs. These checks support an agent or human; they do not verify factual
truth, generate answers or grant authority. Feature embeddings are deterministic
lexical vectors, not neural inference. Memory is explicit and process-local,
with no disk persistence or automatic conversation collection. A separate local
process is required per client/user; the multi-user router excludes session memory.

Current security, functional-completeness, and dual-implementation evidence is
tracked in
[`docs/SECURITY_QUALITY_REVIEW_2026-08-12.md`](docs/SECURITY_QUALITY_REVIEW_2026-08-12.md)
and
[`docs/DUAL_IMPLEMENTATION_READINESS_2026-08-12.md`](docs/DUAL_IMPLEMENTATION_READINESS_2026-08-12.md).

This folder is the PBLang-native product and migration target for the retained
Rust reference at `../../library/tools/rust/pb-mcp-server`.

The current Linux x86-64 frozen-worker isolation slice, build and trust-anchor
workflow, verified launch contract, tests, and limitations are documented in
[`docs/HTTP_WORKER_ISOLATION.md`](docs/HTTP_WORKER_ISOLATION.md).

The Rust server is a large systems MCP daemon with hundreds of handlers, async
runtime integration, cross-platform process execution, P2P networking, media
tools, security gates, and gateway binaries. A literal one-shot translation
would be lower quality than a staged port, so this pblang version starts with
the parts that can run safely and correctly in pblang today:

- generated catalog of the Rust `#[tool]` handler surface
- native pblang catalog/status/search APIs
- native pblang versioned product-health source implementation;
  `pblang_product_health` now exposes bounded local/caller-data checks through full MCP,
  with explicit non-attestation flags
- native pblang resource-budget evaluation through `pblang_resource_budget`;
  it accepts only known profiles/metrics, performs no work, and returns remaining
  capacity, violations, pressure, and adaptive backpressure actions
- native pblang lifecycle-policy evaluation through `pblang_resilience_policy`;
  it returns bounded attempts/backoff/deadline/cancellation/circuit contracts,
  fails closed on unknown profiles or misspelled options, and never executes or sleeps.
  Both public policy contracts and their source-versus-installed boundaries are in
  [Runtime policy tools](docs/RUNTIME_POLICY_TOOLS.md)
- read-only `pblang_execution_plan` source implementation of the shared bounded
  interpreter limits and platform backend plan; its public contract is plan-only
  and it cannot compile or execute supplied source. See [runtime status contracts](docs/RUNTIME_STATUS_TOOLS.md)
- shared pblang product-runtime admission around every public tool dispatch;
  worker/token reservations and memory lifetimes are released on every result,
  and `server_runtime_status` exposes a defensive diagnostic snapshot
- bounded O(1) handler dispatch cache, capped to the number of handler groups;
  cache metrics are included in `server_runtime_status`, and tool names longer
  than 256 bytes are rejected before cache lookup or handler scanning
- native pblang safe core file/search/text tools
- one bounded PBLang-native search engine shared by file discovery, grep,
  snippets, and structural JSON validation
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
- fourteen bounded content-signal tools backed by the PBLang-only PB Cleanroom
  engine: capabilities, inspection, conservative cleaning, rewrite evaluation,
  opt-in local-model rewriting, model-free candidate selection, explicit or
  generated-mask PNG inpainting, deterministic local PNG regeneration, and
  verification of external regeneration candidates, privacy-reviewed offline
  Codex handoff, and a shared-policy in-memory inspect/clean batch. They accept canonical base64, reject path-shaped
  filenames, preserve unrelated attribution, and have no filesystem or process
  effects. Only live rewriting can use loopback Ollama, and requires the explicit
  `PB_MCP_CONTENT_REWRITE_ENABLE=1` capability. The batch accepts at most 32
  items within 8 MiB total and removes source text, cleaned text, content
  fingerprints, credentials, and paths from its reports.
- native pblang persisted code-index and manifest tools under `.mint-mcp/`
- native pblang context packing, dry-run debug traces, agent asking, and
  IDE/editor command-plan helpers
- native PBLang deterministic AI fallbacks and bounded, phase-accurate quantum
  state-vector, Grover, and period-finding simulations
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
PB_MCP_PRINCIPAL=alice \
  pblang run main.sapp --allow-all -- serve 8090
```

Standard MCP clients can use either transport:

```sh
# Standard newline-delimited JSON-RPC over stdin/stdout. Set the immutable
# principal when the client needs users/organizations tools.
PB_MCP_PRINCIPAL=alice pblang run main.sapp --allow-all -- stdio

# Stateless Streamable HTTP endpoint at http://127.0.0.1:8090/mcp.
PB_MCP_HTTP_TOKEN="$(pblang run main.sapp -- token)" \
PB_MCP_PRINCIPAL=alice \
  pblang run main.sapp --allow-all -- serve 8090
```

The native protocol layer implements `initialize`, `ping`, `tools/list`,
`tools/call`, and accepted client notifications. It validates JSON-RPC ids,
method/parameter shapes, request size, `Content-Type`, `Accept`,
`MCP-Protocol-Version`, and browser `Origin`; HTTP binds remain loopback-only.
Live HTTP startup also requires a 32-512 character `PB_MCP_HTTP_TOKEN` and a
canonical `PB_MCP_PRINCIPAL`, and
uses the PBLang bounded native listener with strict duplicate-header/framing
validation, a two-second absolute request deadline, eight in-flight connection
slots, a 896 KiB body ceiling, and a 1 MiB response ceiling. Bearer or IAM
identity preflight runs from validated headers before body admission, while the
handler repeats authorization as defense in depth. This listener currently
requires the supported Linux NativeTcp backend and fails closed elsewhere.
Authenticated-request admission is enabled by default. The bounded defaults are
120 requests per 60 seconds and can be changed only with valid values in
`PB_MCP_RATE_LIMIT_MAX_REQUESTS` (1..10000) and
`PB_MCP_RATE_LIMIT_WINDOW_MS` (100..3600000). Invalid values refuse startup.
The limiter uses a server-owned authenticated identity, never
`X-Forwarded-For` or another caller-controlled header. Every live HTTP route
requires the exact Bearer value. Keep the token outside source, shell history,
logs, and client-visible tool arguments. Stdio mode does not use this network
admission layer and remains preferable when the client can launch the server
directly.
Invalid Bearer attempts have a separate default budget of eight failures per
60 seconds, configurable only through valid `PB_MCP_AUTH_MAX_FAILURES` and
`PB_MCP_AUTH_WINDOW_MS` values. This budget never locks out a request carrying
the valid token. Every response includes a server-generated `X-Request-Id`,
`Vary: Origin`, `nosniff`, a deny-by-default CSP, and `no-referrer`; no request
body or credential is recorded in admission telemetry.

### Users and organizations

The PBLang server now has a real bounded identity domain rather than accepting
identity labels from tool arguments. It includes users, organizations,
memberships, `owner`/`admin`/`member`/`viewer` roles, explicit permissions,
system administrators, user/profile updates, organization updates, global or
tenant-scoped user listing, tenant-scoped organization listing,
role-escalation checks, explicit system-admin assignment, user and organization
lifecycle controls, immediate credential revocation, and last-owner/last-admin
protection. The generic rules live in PBLang's
`stdlib:iam.sapp`; `src/identity_tools.sapp` adds private persistence and MCP
transport integration.

Identity state is stored outside the repository under
`$XDG_CONFIG_HOME/pb-mcp-server/identity` or
`$HOME/.config/pb-mcp-server/identity`. Linux storage is opened through held
directory descriptors, requires verifiable `0700`/`0600` modes, uses a bounded
advisory lock, and publishes validated JSON atomically. A filesystem that
cannot preserve those permission postconditions is refused instead of silently
downgrading security.

The first authenticated principal bootstraps an empty store once through
`identity_bootstrap`. Start that instance with both explicit mutation
capabilities:

```sh
export PB_MCP_HTTP_TOKEN="$(pblang run main.sapp -- token)"
export PB_MCP_PRINCIPAL=alice
PB_NETWORK_PROFILE=local PB_IAM_ADMIN_ENABLE=1 PB_IAM_WRITE_ENABLE=1 \
  pblang run main.sapp --allow-all -- serve 8090
```

Then call `identity_bootstrap` with `display_name`, `organization_id`, and
`organization_name`. It creates the first user, the first system administrator,
and an organization owned by that user. Subsequent calls fail closed. Global
`user_create` requires both `PB_IAM_ADMIN_ENABLE=1` and the persisted system
administrator role. Organization and membership mutations require
`PB_IAM_WRITE_ENABLE=1` plus the appropriate organization role. Read and
authorization results are scoped to the authenticated principal; schemas reject
`principal`, `_principal`, tokens, and unknown fields.
Global identity counts are visible only to a persisted system administrator;
organization-scoped credentials receive only their organization summary.

`user_update` lets a user change only its own display name; only a persisted
system administrator with the explicit admin capability may update another
account. `user_list` returns all users only to a system administrator, while an
organization-scoped credential receives only that organization's member list.
`organization_update` requires the `organization.update` permission and remains
bound to the organization encoded in the authenticated credential. Persisted
users, organizations, memberships, credentials, timestamps, names, and IDs are
fully revalidated before each read and atomic publication.

`user_status_set` and `organization_status_set` use reversible soft-disable
rather than deletion, preserving audit references while immediately denying
authorization. Disabling a user revokes all of that user's active credentials;
disabling an organization revokes every active credential scoped to it. A later
reactivation never revives old tokens. `system_admin_set` explicitly manages
global administrators. All three operations require global context, a persisted
system-administrator principal, `PB_IAM_ADMIN_ENABLE=1`, and the normal
`PB_IAM_WRITE_ENABLE=1` mutation gate. The final active system administrator and
the final active owner of an active organization cannot be disabled or demoted.

The live HTTP server now supports multiple users and organizations in one
listener. `identity_credential_create` returns one high-entropy Bearer token
once; only its SHA-256 digest is persisted. Each credential is bound to one
user and one organization. `identity_credential_list` exposes only the current
user's secret-free metadata, and `identity_credential_revoke` invalidates the
credential immediately. Removing a membership also atomically revokes active
credentials for that user and organization.

Bootstrap remains an explicit compatibility step: start one loopback instance
with both `PB_MCP_HTTP_TOKEN` and `PB_MCP_PRINCIPAL`, create the initial identity
domain, then issue organization-scoped credentials. Restart without those two
variables to enable multi-user credential resolution. The server derives the
principal and organization only from the private credential store. It enforces
`tools.read` for discovery and `tools.execute` for ordinary calls; identity
operations keep their stricter owner/admin/system-admin rules. A token for one
organization cannot inspect another organization, even when its user belongs
to both. The legacy static-token mode remains available only when both variables
are explicitly configured together.

The pure PBLang example can be run without credentials or filesystem effects:

```sh
pblang run examples/users_and_organizations/main.sapp --allow-all
```

Web feeds use the shared `stdlib:feed.sapp` parser. RSS 2.0 and Atom input is
bounded to 512 KiB and 100 records, field text is normalized deterministically,
and `DOCTYPE`/`ENTITY` declarations fail closed. `web_rss_fetch` and arXiv
search use the hardened HTTPS adapter with public-address DNS validation,
connection pinning, TLS verification and no redirects. arXiv downloads validate
canonical modern or legacy identifiers and use the same atomic, digest-reported
publication path as `web_download_file`; all network and download capability
gates remain required.

`notify_webhook` accepts only a bounded JSON object/array and `POST`, `PUT`, or
`PATCH`. It uses HTTPS only, rejects credentials in URLs, validates every DNS
answer as public, pins the selected address, verifies TLS, follows no redirects,
and has no caller option to weaken SSRF policy. It requires the separate
`PB_NOTIFY_WEBHOOK_ENABLE=1` capability and never returns the serialized payload.

Local notification effects also use closed PBLang policies. `notify_desktop`
admits only held `notify-send` with literal `--urgency ... -- title body` argv;
`notify_email` admits only held `sendmail -t -oi` with bounded stdin and rejects
mailbox/subject header injection. Both use process-group deadlines and bounded
output, never invoke a shell, and require `PB_NOTIFY_DESKTOP_ENABLE=1` or
`PB_NOTIFY_EMAIL_ENABLE=1` respectively.

Web diagnostics are real, private, capability-gated PBLang adapters rather than
command plans. `web_dns_lookup` validates every resolved address as public and
uses only a closed `dig` argv shape. `web_tls_inspect` pins a public resolved
address while retaining SNI, hostname verification, certificate verification,
bounded output, and process-group deadlines. `web_search` fetches only the
bounded DuckDuckGo HTML endpoint through the hardened HTTPS transport and
normalizes redirect targets, titles, snippets, and duplicates without running
page scripts. They require `PB_WEB_DNS_ENABLE=1`, `PB_WEB_TLS_ENABLE=1`, or
`PB_WEB_SEARCH_ENABLE=1`; all three remain absent from public MCP discovery.

`web_screenshot_url` uses the same hardened HTTPS fetch and renders the bounded
HTML snapshot with the PBLang-native flow layout, bitmap font, RGB raster and
PNG encoder. It executes no page scripts and fetches no subresources, publishes
atomically with no-replace by default, and returns a SHA-256 digest. This is an
honest readable native snapshot (`css_dom_pixel_parity=false`), not Chromium
CSS/DOM/JS pixel parity. It requires `PB_WEB_SCREENSHOT_ENABLE=1` and
`confirm=true`.

The Rust-compatible `net_dns_lookup` and `net_tls_inspect` names reuse these
same hardened implementations with their original narrow argument contracts.
They add no second command path and inherit public-address validation, DNS
pinning, hostname/certificate checks, process bounds, and private capabilities.

`net_ping` resolves once and passes only the selected IP to a closed bounded
`ping` argv, then returns Rust-compatible packet-loss and RTT statistics. Public
targets require `PB_NET_PING_ENABLE=1`. Private LAN targets additionally require
both `allow_private=true` and `PB_NET_PRIVATE_ENABLE=1`; mixed public/private DNS
answers fail closed to prevent trust-zone rebinding.

`net_serial_list` is a shell-free Linux inventory over a held `/dev` directory
handle. It returns only bounded, sorted serial-device name families and never
expands a glob or exposes unrelated device nodes. It requires
`PB_NET_SERIAL_ENABLE=1`; non-Linux platforms fail honestly until equivalent
native directory/SetupAPI/IOKit backends are implemented.

`net_serial_read`, `net_serial_send`, `iot_serial_read`, and
`iot_serial_write` now use the shared PBLang-native Linux serial backend. It
opens only an allowlisted device family through a held `/dev` directory
descriptor with `O_NOFOLLOW`, verifies that the result is a TTY, applies an
exact supported baud rate in raw nonblocking mode, bounds every transfer to
65,536 bytes and restores the original termios state before reporting success.
Reads and writes use four independent default-deny capabilities; writes also
require `confirm=true`. Binary data is represented losslessly as base64. The
automated contract uses an isolated PTY and never opens physical hardware.

`net_vpn_status` implements the documented `auto`, `wireguard`, and `openvpn`
modes with closed, bounded provider probes. Unlike the Rust reference, it never
returns WireGuard peer endpoints, handshake details, or key material: only
validated interface and service names are exposed. The private diagnostic
requires `PB_NET_VPN_ENABLE=1`; unavailable providers are distinguished from
inactive providers and non-Linux platforms fail honestly.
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

The reusable pure handler rejects malformed JSON, missing tool names, and
request bodies larger than 3,000,000 Unicode characters or 10 MiB of UTF-8
before dispatch. The current live NativeTcp transport intentionally applies the
stricter 896 KiB body ceiling described above; larger payload workflows must use
stdio or wait for a bounded streaming-body transport. CORS defaults to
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
- all seven `plan_*` templates above now use the canonical Rust-compatible
  fields, strict array/text/output bounds, deterministic formatting, and exact
  public MCP schemas. Direct PBLang callers retain the old handoff/test aliases,
  while public MCP rejects them to prevent ambiguous contracts.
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
- read-only codebase/find/extract tools: `codebase_path_list`, `list_files`,
  `find_files`, `find_files_by_name`, `grep_code`,
  `codebase_largest_files`, `codebase_duplicate_basenames`,
  `codebase_index`, `codebase_word_index`, `codebase_cargo_dependency_names`,
  `codebase_shallow_hash`, `extract_snippets`, `extract_snippets_from_file`,
  `grep_snippets`, and `json_validate_file`.
  The eight general search tools share strict schemas, bounded traversal and
  output, one descriptor-held Linux project root, binary/non-UTF-8 refusal,
  and backward-compatible array responses unless `detailed=true` is requested.
  Their `respect_gitignore` compatibility option currently applies the built-in
  private/VCS/secret/common-generated policy; it does not parse arbitrary
  repository `.gitignore` syntax. Structural JSON validation never returns
  values from the inspected file.
  Codebase inventory is binary-inclusive and descriptor-confined, with a
  deterministic private/generated-path policy and no per-entry subprocesses.
  `codebase_shallow_hash` now uses one binary-safe SHA-256 over a
  length-prefixed path/size/raw-prefix domain instead of text-only DJB2; it remains a drift
  fingerprint, not a whole-file integrity guarantee. Inspection requires
  `PB_CODEBASE_READ_ENABLE=1` in a trusted profile. Persisting
  `codebase_manifest_write` additionally requires
  `PB_CODE_INDEX_WRITE_ENABLE=1` and atomically publishes a self-excluding
  JSONL payload with its exact SHA-256.
- workspace scratch tools under `.mint-mcp/agent-temp`: `workspace_temp_write`,
  `workspace_temp_read`, `workspace_temp_list`, and `workspace_temp_delete`.
- read-only Git tools: `git_status`, `git_remote_list`, `git_branches`,
  `git_tag_list`, `git_worktree_list`, `git_describe`, `git_last_commit`,
  `git_log`, `git_reflog`, `git_shortlog`, `git_ls_files`, `git_diff_stat`,
  `git_diff`, `git_show`, `git_rev_parse`, `git_merge_base`, `git_log_or_diff`,
  `git_diff_snippets`, `git_blame`, plus safe `gk_git_status`,
  `gk_git_log_or_diff`, and `gk_git_blame` aliases.
  These operations now use a PBLang-only clean-environment executor with held
  executable/repository descriptors, literal argv, complete per-subcommand
  read-only grammar, disabled optional locks/pagers/hooks/external diffs,
  bounded split output, timeout and process-group termination. Remote inventory
  returns names only so credentials embedded in URLs cannot escape. The 15
  mutating or network Git/GitKraken operations remain explicitly blocked.
- deterministic conversion/data tools: `convert_format`, `convert_encoding`,
  `convert_binary_hexdump`, read-only `convert_archive_list`, capability-gated
  transactional `convert_archive_extract`, native `compress_gzip_base64` /
  `decompress_gzip_base64`, `data_json_flatten`, and `db_json_query`.
- log tools: `log_level_summary`, `log_search`, `log_tail`, `log_parse_json`,
  `log_parse_nginx`, `log_parse_syslog`, `log_error_cluster`,
  `log_time_range_filter`, `log_export`, and `log_audit_query`. Reads use one
  bounded descriptor-held snapshot, expose truncation/malformed-record
  metadata, and require an explicit trusted-profile capability. Export is
  confined to `.pb-mcp-private/log-exports`, applies CSV formula and Markdown
  HTML hardening, and uses atomic no-replace creation unless overwrite is
  explicitly requested. These tools remain absent from public MCP discovery.
- pure output chart tools: `chart_bar`, `chart_histogram`, `chart_line`,
  `chart_scatter`, `chart_timeseries`, `chart_pie`, `chart_gantt`, and
  `chart_dependency_graph`. These return SVG or DOT text directly; they do not
  shell out to renderers. SVG output is responsive and accessible, with
  bounded data/series sizes, signed numeric ranges, escaped labels, actual
  pie/donut sectors, preserved Gantt start offsets, and no external assets.
  Dependency graphs use Graphviz-specific string escaping and require every
  edge endpoint to be declared.
- agent bus tools: `agent_ping`, `agent_bus_status`, `agent_recent`,
  `agent_get_message`, `agent_bus_search`, `agent_inbox`, `agent_multi_inbox`,
  `agent_thread`, `agent_list_topics`, `agent_roster`, `agent_bus_compact`,
  `agent_coordination_snapshot`, `agent_coordination_playbook`, `agent_send`,
  `agent_handoff`, `agent_subagent_task`, `agent_subagent_done`,
  `agent_fan_out`, `agent_send_pipeline`, `agent_patch_plan`,
  `agent_prompt_pack`, `agent_task_packet`, and `agent_session_summary`.
- bounded coordination tools: public read-only `agent_inbox_wait` and
  `agent_topic_wait`, plus trusted-only persisted `agent_sync_all_tool` and
  `agent_sync_confirm_tool`. Confirmations use a versioned HMAC-SHA256
  transcript over the synchronization identity, participant, snapshot hash,
  and deadline. Server-generated participant keys live outside the project in
  a mode-0700 private configuration root with mode-0600 keyring storage; public
  sync state contains commitments, not private keys.
- descriptor-confined file previews use a bounded prefix snapshot before UTF-8
  decoding. Large sources return explicit truncation and source-size metadata
  without a whole-file allocation; see `examples/bounded_file_read/main.sapp`.
- all project-facing filesystem tools use the shared descriptor-confined
  boundary on Linux and macOS; `stdlib:fs.sapp` imports are rejected in product source by a
  semantic inventory test. Durable JSONL append is bounded, lock-serialized,
  atomically published, rejects symlink targets, and has a two-process lost-
  update regression test.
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
  `mcp_manifest_validate`. Twelve additional PBLang-native interoperability
  tools provide protocol/capability negotiation, bounded catalog merge/diff/
  conflict detection, retry/rate/timeout policy, lossless batching, structured
  error normalization, output redaction, and deterministic tool ranking. They
  are designed to ingest catalogs from Windows, macOS, Claude-compatible, and
  other MCP servers without copying unsafe host-specific execution behavior.
  Run `examples/mcp_interoperability/main.sapp` for a no-I/O example.
- history/consensus tools: `history_bus_replay`, `history_tool_calls`,
  `history_search_past_calls`, `history_diff_timeline`, `consensus_propose`,
  `consensus_vote`, `consensus_tally`, `consensus_list`, and `consensus_close`.
- read-only system tools: `system_process_list`, `system_disk_usage`,
  `sys_hardware_info`, `system_env_get`, `system_network_interfaces`, and
  `sys_cron_list` are complete trusted-profile tools. Process rows omit argv
  and environment data; environment values use name/shape redaction without
  length leakage; network inventory exposes only interface name/state; cron
  inventory exposes schedules but not commands or assignments. Docker,
  journal, and Kubernetes probes remain blocked from MCP discovery pending
  secret-aware structured log filtering. No system adapter constructs shell
  command strings.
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
  `app_skill_template_generate`, `app_skill_document_parse`,
  `app_skill_compatibility_matrix`, `app_skill_security_review`,
  `app_skill_bundle_generate`, `app_agent_extension_catalog`,
  `app_skill_pack_catalog`, `app_skill_pack_generate`,
  `app_slash_command_expand`,
  `app_task_queue_plan`, `app_tool_recipe`, `app_worktree_session_plan`,
  `workflow_template_generate`, `workflow_validate`, and
  `workflow_execution_plan`.
  `coding_agent_toolchains_catalog` is a deterministic, effect-free integration
  reference with Rust-compatible fields plus strict `kind`/`query`/`limit`
  filters. It explicitly distinguishes compatibility metadata from installed,
  authenticated, trusted, or executable external products.
  `app_fullstack_spec_generate` returns a complete one-file pblang CLI + GUI +
  web starter. It is side-effect free, defaults to preview and loopback, and a
  live starter selects exactly one blocking surface so concurrent event loops
  cannot freeze the desktop.
  The original six plugin/skill helpers enforce bounded nested manifests, reject
  unknown fields and duplicate capabilities, provide stable relevance ranking
  and deterministic templates/routes, and remain local zero-effect operations;
  they do not load or execute third-party plugins.
  Seven additional Agent Skills interoperability tools parse real in-memory
  `SKILL.md` documents, report Codex/Claude Code/OpenCode compatibility and
  lossy fields, classify effect indicators, generate portable bundles, and
  publish supported extension surfaces plus eight original curated PBLang
  workflow packs for review, security, MCP, release, data, CI, UI and product
  slices. They never discover local user
  directories, write files, expand placeholders, or execute skills. See
  [`docs/AGENT_SKILL_INTEROP.md`](docs/AGENT_SKILL_INTEROP.md) and
  `examples/agent_skill_interop/main.sapp`.
  Task-queue planning now rejects duplicate/unknown/self/cyclic dependencies
  and uses deterministic linear adjacency scheduling. Worktree-session plans
  reject unsafe refs and path traversal and never execute git operations.
- deterministic review helpers: `review_diff_risk`, `review_focused_review`,
  `review_missing_tests`, `review_pr_packet`, and `review_rulebook_check`.
- bounded wait helpers: `server_sleep`, `wait_until_timestamp`, and
  `wait_for_path`.
- project command/intake helpers: `project_cargo_check`, `project_cargo_test`,
  `project_pytest`, `project_pblang_test`, `project_safe_idea_survey`, `project_gap_audit`, and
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
  All three analysis tools are now discoverable PBLang-native extensions with
  strict path, record, per-text, total-text, finding, and suppression bounds.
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
  The outer process now runs through PBLang's `linux_process` supervisor: argv
  is encoded directly for `execve`, stdout/stderr are file-size and read bounded,
  cancellation targets the private process group, and termination is verified
  before the MCP result is returned. No shell or new Rust implementation is used.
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
- project test runners: `project_cargo_check`, `project_cargo_test`,
  `project_pytest`, and `project_pblang_test`. They execute only in a trusted
  profile with `PB_PROJECT_TEST_ENABLE=1`, terminal execution enabled, and the
  exact runner in the terminal allowlist. Every runner uses a held executable
  and cwd, literal argv, bounded output/timeout, and verified process-group
  completion. `project_pblang_test` honors explicit `PBLANG_BIN`, avoiding a
  stale system compiler; JavaScript execution is intentionally not hidden
  behind network-fetching `npx`.
- deterministic protection helpers: `protect_secret_scan`,
  `protect_file_reputation`, `protect_dependency_audit`,
  `protect_integrity_check`, `protect_yara_scan`, `protect_scan_file`,
  `protect_scan_directory`, `protect_permissions_scan`,
  `protect_world_writable_find`, `protect_suid_find`, and the complete
  `protect_quarantine_file` / `protect_quarantine_list` /
  `protect_quarantine_restore` / `protect_quarantine_delete` lifecycle. The
  quarantine uses descriptor-held parents, a PBLang-generated
  `renameat2(RENAME_NOREPLACE)` helper, SHA-256 metadata, explicit restore and
  ID-bound delete confirmations, and never silently replaces a destination.
  On filesystems such as exFAT that cannot persist Unix modes, namespace
  confinement remains active but confidentiality is explicitly reported as a
  filesystem mount-policy boundary rather than owner-only mode.
  `protect_firewall_status` independently probes nftables, iptables-save and
  UFW through held executables and bounded process groups; inaccessible rules
  are reported as permission-denied rather than inactive, and policy-allowed
  ports are never mislabeled as listening sockets. `protect_process_anomaly`
  collects a bounded descriptor-held Linux process snapshot without argv,
  environment, raw output, or full executable paths. Its zombie, ephemeral or
  deleted executable, CPU/memory-pressure, and double-`/proc` visibility results
  are explicitly heuristic and never claim confirmed malware or a hidden
  process. `protect_cron_audit` covers the current-user crontab, `/etc/crontab`,
  `cron.d`, and the standard hourly/daily/weekly/monthly directories. System
  files use bounded descriptor-held no-follow reads; returned findings contain
  source, line, reason, and permission evidence but never command text,
  environment values, or raw process output. `protect_ssh_key_audit` confines
  inspection to the current `HOME/.ssh`, refuses symlink components, validates
  authorized-key wire blobs and exact RSA modulus size, checks directory/file
  permissions and duplicate public-key hashes, and never returns key material,
  comments, raw lines, or the home path. `protect_network_anomaly` directly
  snapshots the current network namespace's held procfs TCP/UDP tables with no
  subprocess. It returns address scopes and ports rather than raw IP addresses
  or process identities, does not label high ports as C2, and supports explicit
  expected-listener and denied-remote-port policies. `protect_rootkit_check`
  completes the 17-tool Protection category with one held filesystem-root
  walk, redacted `ld.so.preload` state, and the same double-`/proc` visibility
  contract. It never treats PID gaps as evidence and never claims that a host
  is clean or compromised. Optional held `rkhunter`, `chkrootkit`, and `unhide`
  adapters require both inspection and scan capabilities; their bounded,
  redacted output remains heuristic. The dependency audit
  parses bounded PBLang, Cargo, npm, and Python manifests/lockfiles, reports
  reproducibility and lifecycle-hook policy findings, and can match extracted
  components against a caller-supplied, versioned advisory snapshot. It never
  claims a vulnerability-clean result when no advisory snapshot was supplied
  or when any read/parse/budget error occurred. Permission/SUID scans use
  descriptor-bound Linux metadata and fail closed on platforms where an
  equivalent directory-handle backend is not yet available. Project-reading
  protection tools require a trusted profile plus
  `PB_PROTECT_INSPECT_ENABLE=1`.
  ClamAV/YARA execution additionally requires `PB_PROTECT_SCAN_ENABLE=1`.
  Their fixed system binaries run through bounded PBLang process groups with
  no inherited environment, while targets, YARA rules, and scan lists are
  passed only as verified write/grow/shrink-sealed Linux `memfd` descriptors.
  Caller paths and mutable temporary payload files never reach either engine.
  The fast scanner contract runs YARA on every normal test pass; set
  `PB_MCP_EXTERNAL_SCANNER_LIVE=1` to add the slower ClamAV file and directory
  release lane.
- terminal/GitHub/GitLab probes: `terminal_which`,
  `terminal_program_version`, `terminal_run`, `terminal_run_stdin`,
  `ollama_list_models`, `gh_pr_list`, `gh_pr_view`, `glab_mr_list`, and
  `glab_mr_show`. All nine are implemented as trusted-profile PBLang tools.
  They use literal argv without a shell, held executable and working-directory
  descriptors, separate bounded stdout/stderr, bounded optional stdin, and
  verified process-group termination. They remain absent from public MCP
  discovery and are gated by `MINT_TERMINAL_ENABLE`/`PB_TERMINAL_ENABLE` plus
  the exact bare-program allowlist in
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
  `jetbrains_lsp_code_action`, and `jetbrains_run_configuration`. These are no
  longer command-plan placeholders. Editor opens and diffs use a closed argv
  policy, held executable/project descriptors, bounded process groups, and the
  explicit `PB_IDE_OPEN_ENABLE` capability. Extension inventory/install uses
  `PB_IDE_INSPECT_ENABLE`/`PB_IDE_EXTENSION_WRITE_ENABLE`; install also requires
  `confirm=true` and a marketplace identifier, never a local VSIX path. Android
  inventory, bounded logcat and diagnostic commands use separate
  `PB_ANDROID_INSPECT_ENABLE`, `PB_ANDROID_LOG_READ_ENABLE`, and
  `PB_ANDROID_DIAGNOSTIC_ENABLE` gates. The ADB diagnostic grammar admits only
  a small argument-vector policy and never invokes `sh -c`. JetBrains code
  actions use the native PBLang diagnostics/formatter instead of an
  unauthenticated localhost REST endpoint. Saved run configurations require
  `confirm=true` and `PB_IDE_RUN_CONFIGURATION_ENABLE`.
  `zed_context_attach` and `zed_search_workspace` are editor-independent,
  descriptor-confined PBLang operations with hard content/search limits.
  `cursor_composer_send` keeps content out of argv and the host clipboard.
  `ide_find_references` and
  `ide_goto_definition` are complete PBLang-native read tools: they validate an
  exact identifier, scan descriptor-confined bounded snapshots, enforce one
  global match/file/byte budget, and avoid substring and duplicate-pattern
  false positives. `pblang_source_diagnostics`, `vscode_get_diagnostics`, and
  `zed_get_diagnostics` now run the PBLang self-hosted parser, AST and semantic
  analyzer instead of returning placeholders. `pblang_format_preview` is a
  bounded read-only preview; `ide_format_document` uses the native formatter,
  an explicit `PB_IDE_WRITE_ENABLE` gate, a cooperative writer lock, and atomic
  no-follow publication. `ide_run_test` is a real bounded runner for PBLang,
  Rust, Python, JavaScript, and TypeScript under `PB_IDE_TEST_ENABLE` plus the
  terminal allowlist. They fail closed outside Linux until equivalent handle
  and process-lifecycle backends exist.
- deterministic AI fallbacks: `ai_zero_shot_classify`,
  `ai_few_shot_classify`, `ai_semantic_search`, `ai_cluster_texts`,
  `ai_embed_text`, `ai_structured_extract`, `ai_verify_factual`,
  `ai_rewrite_style`, `ai_self_critique`, `ai_chain_of_thought`,
  `ai_debate`, `ai_multi_model_compare`, `ai_context_pack_smart`, and
  `ai_stack_probe`. These are lexical/rule-based pblang fallbacks and do not
  call Ollama or a provider. Separately, `ai_ollama_generate` and
  `ai_ollama_embed` are real local-model operations implemented through the
  bounded PBLang loopback client. They require a trusted profile plus
  `PB_AI_MODEL_ENABLE=1`, reject cloud model tags and arbitrary hosts, and are
  intentionally absent from public MCP discovery.
- quantum helpers: `quantum_circuit_simulate`, `quantum_grover_search`, and
  `quantum_shor_factor`. The first is a deterministic phase-accurate state-vector
  simulator for a strict OpenQASM 2 subset (`H/X/Y/Z/S/T/CX`, at most 10 qubits,
  4096 gates and 100000 shots). Grover is an exact bounded analytic simulation
  up to 1024 states; Shor uses bounded modular period finding plus an explicit
  classical fallback up to 1000000. These are verified educational simulators,
  not quantum hardware or a high-performance quantum runtime.
- web/research/notification tools: `web_dns_lookup`, `web_tls_inspect`,
  `web_search`, `web_api_call`, `web_download_file`, `web_rss_fetch`,
  `web_screenshot_url`, `research_arxiv_search`, `research_arxiv_download`,
  `notify_desktop`, `notify_email`, and `notify_webhook`. All now perform their
  bounded effect behind an explicit private capability. HTTPS tools pin public
  DNS answers, follow no redirects,
  and keep credentials and payloads out of argv; local tools use closed argv,
  held executable descriptors, deadlines, and bounded output.
- media/OCR/speech tools: all catalogued `audio_*`, `image_*`, `ocr_*`,
  `screenshot_*`, and `speech_*` names have PBLang routes. Audio, image, OCR,
  screenshot, discovery, TTS, STT, language detection, translation,
  diarization, enhancement, and word-timestamp operations execute bounded
  native or fixed-adapter behavior. Speech discovery inspects only fixed system
  roots through held directory descriptors and exposes neither model contents
  nor absolute paths. Effectful routes remain private, capability-gated, and
  fail closed when their fixed engine or physical input is unavailable.
- network/IoT tools: all catalogued `net_*` and `iot_*` tools have native
  PBLang routes and complete functional records. Verified routes can open
  bounded sockets, serial devices, I2C buses, provisioned GPIO pins, and CAN
  sockets only behind independent explicit policies. SMS uses a bounded
  AT-modem state machine with confirmation. MQTT, SSH/SFTP, packet capture, and
  quick network discovery have bounded PBLang-native implementations with
  explicit authorization, address, input, output, and resource limits. Tests
  use controlled backends where physical hardware is unavailable and do not
  claim live compatibility with every device.
- reverse-engineering helpers: all catalogued `re_*` tools now have native
  pblang handlers. `re_binary_info` parses bounded ELF, PE/COFF and Mach-O
  headers, `re_hexdump` performs descriptor-bound random-access reads, and
  `re_entropy` measures actual bytes and bounded blocks. `re_strings` supports
  ASCII, strict UTF-8 and UTF-16 with exact byte offsets; `re_pattern_search`
  uses linear-time overlapping byte search; and `re_diff_binary` provides
  complete-or-explicitly-partial size/byte comparison with optional SHA-256.
  These six require a trusted profile plus `PB_RE_INSPECT_ENABLE=1`, use no shell or external
  binary utilities, and remain private MCP tools. `re_carve` adds bounded
  preview or atomic no-replace extraction with a separate
  `PB_RE_WRITE_ENABLE=1` publication capability. `re_struct_parse` decodes a
  strict bounded format grammar with exact bigint integers, IEEE-754 floats and
  raw bytes through the same descriptor-confined inspection capability.
  `re_binwalk_scan`, `re_sections`, `re_dependencies`, `re_symbols`, and
  `re_disassemble` also parse bounded native binary structures. Linux
  `re_strace` runs only through the capability-gated namespace/process
  supervisor. There are no remaining plan-only reverse-engineering actions.
- sandbox source/container execution: `sandbox_eval_code` and `sandbox_script`
  execute only PBLang source in the bounded PBLang VM under
  `PB_SANDBOX_SOURCE_ENABLE`; they expose no host process, filesystem, network,
  or syscall capability and create no temporary scripts. `sandbox_docker_run`
  executes only an already-local, explicitly tagged/digested image with
  literal argv, `--pull=never`, no network or workspace mount, a read-only root,
  dropped capabilities, no-new-privileges, and CPU/memory/PID/output/deadline
  limits. It requires `confirm=true`, `PB_SANDBOX_DOCKER_ENABLE`, and the normal
  Docker terminal admission; shell interpreters are rejected. `sandbox_exec`,
  `sandbox_file_watch`, and `sandbox_network_request` are the separately bounded
  trusted effects described above; none is published to public MCP discovery.
- final catalog-completion handlers: the remaining agent wait/sync tools,
  thinking-session log tools, advanced `algo_*` helpers,
  `code_*` heuristics, gzip/archive/PDF/QR/document conversion plans,
  CSV/JSONL/timeseries data helpers, SQLite mutation plans, remaining archive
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

### Capability counts and evidence

A fresh source inventory for offline0.21.0 (2026-10-09) separates discovery,
declarations and execution. Two composite-key grouping implementations reuse shared Sheet admission.

| Quantity | Count | What it establishes |
|---|---:|---|
| Generated reference names | 556 | Historical reference scope, not current replay |
| Distinct full catalogue names | 721 | Fresh assembled inventory |
| Declared implementation names | 730 | Name union, not proven working implementations |
| Handler callbacks | 73 | One callback can serve multiple names |
| Public / synthetic authenticated discovery | 431 /757 | Complete source inventory; no deployed identity acceptance |
| Installed offline baseline0.20.0 | 76 | Existing active profile; owner makes no config changes |
| Qualified workspace candidate0.21.0 | 78 | Previous76 descriptors unchanged; staging/activation separate |
| Fully working/end-to-end PBLang total | Unknown | Whole-catalogue runtime/adapter matrix not performed |

Names outside the offline profile are not automatically unimplemented. Aliases
are not separate semantic capabilities. Plan-only runtime tools remain plan-only;
a native declaration does not prove absence of Python, FFI or retained runtime
boundaries. See [capability evidence](docs/CAPABILITY_EVIDENCE.md) for concrete
execution counts and limitations. Discovery does not grant execution: schemas,
organization permissions, profiles and capability gates still apply.

The following generated-reference and release measurements are **historical
2026-08-14 evidence**, not new cycle21 execution or a current all-product verdict:

- `catalog_routing_coverage_percent: 100` (`catalog_completion_percent` remains
  a backward-compatible alias for routing coverage, not functional completion)
- `functional_completion_measured: true`
- `functional_classification_coverage_percent: 100`
- Historical generated registry (2026-08-14):
  `556 complete`, `0 plan-only`, `0 blocked`, and `0 missing`, for
  `100%` measured generated-reference functional completion and `0` remaining
  reference tools. This is Rust-catalog parity, not a claim that every product
  backend is production-ready. The exact counts are published in the parity manifest.
  Regenerate the machine-readable manifest before relying on these values.
  Regenerate these values with `tools/generate_parity_manifest.sapp`; do not
  infer functional parity from routing coverage.
- `generated_registry_ready: true`, while global `production_ready` remains
  false. Linux and macOS have descriptor-held backends and Windows now has a
  PBLang-native root-relative `NtCreateFile` backend using the generated packed
  Win64 ABI bridge. It supports no-reparse traversal, bounded exact/prefix/range
  reads (including non-zero offsets), atomic handle-relative replacement,
  exclusive create, metadata/listing, locks, and removal. The remaining blocker
  is current physical Windows x86-64 execution evidence for the exact stdlib,
  runtime, bridge, and canonical test digests. Unsupported hosts still fail
  closed; lexical or path-reopened `CreateFileW` checks are not substitutes.
- Historical clean release evidence (2026-08-14): the bounded semantic matrix
  passes `235/235` with zero failures and `production_gate_passed=true` for the
  tested Linux implementation. The report binds 382 PBLang source, semantic
  test, fixture, release-tool, and lock inputs to SHA-256
  `5ddefef6b1a3654637334ffce7a98da6ce06d58c2010d3c8e3ca9018dc0340ce`.
  Eight workers were used only for independent tests; live socket/device,
  fixed-path, nested-VM, and high-cost crypto contracts ran in exclusive lanes.
  The run completed in 2,915,441 ms with peak process-group RSS 516,932 KiB.
  Product-wide `production_ready` remains false solely because the physical
  Windows evidence report is absent.
- The 30 PBLang-only `desktop_*`, `device_*`, and `remote_*` tools publish
  exact responsive geometry, input/Unicode validation, WCAG/accessibility,
  thermal/power/resource, session, transport, file-transfer, and audio/video
  policy contracts. They do not capture screens, actuate input, or claim a
  Windows/macOS backend. Real platform effects remain fail-closed until a
  native backend and live platform evidence exist.
- All eleven `ocr_*` tools now execute real bounded PBLang-owned behavior:
  descriptor-held Tesseract/Poppler adapters receive canonical image or PDF
  bytes over stdin, TSV and box output is parsed into typed bounded records,
  PDF calls are capped at 4 MiB and 32 pages, and batch calls are capped at 32
  images. `ocr_preprocess` is entirely PBLang-native and supports grayscale,
  threshold, median despeckle, sharpen, and bounded 2x resize. Clipboard and
  screen OCR remain separate explicit capabilities and no live private screen
  or clipboard data is used by the normal semantic suite.
- Four read-only Linux inventory tools now execute instead of publishing plans:
  `net_arp_scan` reads only the kernel neighbor cache, `net_wifi_scan` requests
  NetworkManager's cached list with `--rescan no`, `net_bluetooth_scan` lists
  only already-known devices, and `iot_device_inventory` uses held directory
  handles for serial, I2C, input, and USB inventories. They never initiate a
  radio scan, pairing, connection, or hardware write. Independent capabilities
  keep network, radio, and IoT inventory default-deny. The focused release gate
  passes with a peak group RSS of 109,904 KiB; deterministic parsing of 384
  records measures 2.421 ms median and 2.677 ms p95 on this host.
- The shared PBLang standard library now includes a real bounded Linux
  character-device handle for exact I2C/GPIO namespaces. Its PTY lifecycle
  contract verifies no-follow open, binary reads/writes, deadlines, ioctl
  allowlisting, ceilings, and close semantics. GPIO read/write now execute on
  explicitly provisioned sysfs pins with separate capabilities, no implicit
  export, and confirmed writes. Classic CAN receive now uses a native bounded
  `PF_CAN` socket and typed parser instead of `candump`. I2C address probing and
  confirmed AT-modem SMS now have bounded protocol-level adapters and focused
  negative/security evidence. Physical compatibility still depends on the
  selected bus controller or modem and is not inferred from simulated tests.
- `net_port_scan` now performs native PBLang nonblocking TCP inspection with
  per-connection deadlines, DNS pinning, a 64-port ceiling and a second explicit
  opt-in for private targets. Its contract verifies a real ephemeral open port
  and a real closed port without touching a public host. `net_ssl_grade` layers
  deterministic fail-closed protocol/cipher grading over the existing verified,
  DNS-pinned TLS inspection; an unverified endpoint can never receive a passing
  grade.
- `net_whois` no longer depends on a system `whois` executable. It implements
  bounded TCP/43 exchange in PBLang, starts from the fixed IANA registry,
  validates and follows at most one public DNS-pinned referral, and caps every
  response. A new native TCP read-to-EOF primitive has deadline, UTF-8 and byte
  ceilings with loopback regression coverage. Live `example.com` verification
  passes. WHOIS remains correctly labeled plaintext and unauthenticated.
- `net_modbus_read` implements read-only Modbus TCP functions 1, 2, 3, and 4
  through a PBLang-native MBAP codec and nonblocking client. It validates
  transaction, protocol, unit, function, lengths, exception frames, DNS pins,
  and function-specific quantity ceilings while clearly reporting that the
  transport is plaintext and intended for a trusted network or tunnel.
- `net_wake_on_lan` constructs the canonical 102-byte magic packet in PBLang
  and sends exactly one native UDP datagram. It accepts only exact six-octet
  MAC addresses and explicit local/link-local/limited-broadcast IPv4 targets,
  has no guessed fallback, and requires `PB_NET_WAKE_ENABLE`. Its tests receive
  and verify the binary datagram on loopback without waking a real device.
- `net_http_benchmark` executes exact bounded HTTPS request counts through at
  most eight supervised PBLang worker processes. Every request independently
  enforces public-address DNS pinning, TLS verification, no redirects, timeout
  and response ceilings. Transport failures and non-2xx responses remain
  distinct, and the public MCP route is private/default-deny behind
  `PB_NET_HTTP_BENCHMARK_ENABLE`. The deterministic contract uses only injected
  local fixtures; it does not load-test an external service.
- `net_traceroute` performs one policy-checked resolution and invokes a fixed
  descriptor-bound `tracepath` executable only with the selected IP address.
  It disables reverse DNS, caps paths at 64 hops, bounds time/memory/output,
  rejects mixed trust zones, and requires separate capability approval for
  private targets. The contract executes a real loopback path without probing
  an external network.
- `net_dns_zone_transfer` is an explicitly confirmed, capability-gated AXFR
  diagnostic for zones the operator is authorized to assess. It discovers and
  deterministically selects an NS when omitted, pins one resolved address,
  invokes fixed `dig` without shell, caps output at 512 KiB/500 records, and
  recognizes success only with `NOERROR` plus two SOA boundary records. Tests
  validate policy and parsing but intentionally perform no public AXFR probe.
- `net_bandwidth_test` replaces the reference plaintext default with bounded
  HTTPS-only download measurement. It verifies TLS, pins DNS, refuses redirects
  and private targets, caps transfer size at 8 MiB, discards payload directly
  to `/dev/null`, and returns only peer-validated byte/time/throughput metrics.
  It is private/default-deny behind `PB_NET_BANDWIDTH_ENABLE`.
- The four serial read/write aliases execute one shared Linux-native PBLang
  implementation with held-directory confinement, no-follow opens, TTY
  verification, exact baud validation, poll-based deadlines, binary-safe
  64-KiB ceilings and mandatory termios restoration. Network and IoT aliases
  have distinct read/write capabilities, and every write requires explicit
  confirmation. A real bidirectional PTY contract covers all four routes; the
  focused release gate passed 1/1 with 77,112 KiB peak process-group RSS. A
  64-byte round trip in each direction measured 0.4430 ms median and 0.5032 ms
  p95 across 20 warm samples, with 18,656 KiB process peak RSS.
- `net_mqtt_publish` and `net_mqtt_subscribe` now use a PBLang-native MQTT
  3.1.1 binary codec and nonblocking TCP client instead of `mosquitto_*`
  subprocesses. CONNECT/CONNACK, QoS 0/1/2 publish, SUBSCRIBE/SUBACK and inbound
  QoS 0/1/2 acknowledgement state machines are validated with real loopback
  broker dialogues. Packet, payload, message-count and deadline bounds are
  enforced; DNS is resolved once and pinned. Because this slice is plaintext
  MQTT, it fails closed for public brokers and requires explicit private-target
  opt-in, an authenticated trusted network/tunnel, and independent publish or
  subscribe capabilities. Publishing additionally requires `confirm=true`.
  It does not claim MQTT-over-TLS or broker authentication.
- `net_nmap_quick` now works without an installed `nmap` binary. It parses a
  bounded comma/range grammar into at most 128 unique TCP ports, pins one DNS
  result, applies a deadline to every native nonblocking connection and reads
  at most 512 passive banner bytes per open service. Active version probes,
  CIDR ranges, UDP, OS fingerprinting and NSE scripts are deliberately outside
  this quick scanner. Execution requires `confirm=true`, a dedicated capability
  and private-target double opt-in where applicable. Its real loopback contract
  distinguishes an SSH-like open banner endpoint from a closed port.
- `net_ssh_exec`, `net_sftp_upload`, and `net_sftp_download` now execute through
  a fixed system OpenSSH transport with PBLang-native policy and orchestration.
  They require explicit independent capabilities and confirmation, pin one DNS
  result while retaining strict host-key identity, disable password/agent/proxy/
  forwarding paths, and pass keys plus known-host data through sealed anonymous
  mode-0600 kernel objects. SFTP is used directly, outputs and process groups
  are bounded, downloads default to descriptor-confined no-replace publication,
  and temporary descriptor/root cleanup is an asserted success postcondition.
  This does not claim a PBLang-native SSH cryptographic implementation.
- `net_packet_capture` now performs bounded Linux packet capture through fixed
  system `tcpdump` with PBLang-native admission, closed protocol/port filters,
  process and file ceilings, strict classic-PCAP parsing, and data-minimized
  results. Raw PCAP, payload bytes and source/destination addresses are never
  returned. The real contract captures two loopback packets only inside an
  isolated network namespace. Normal endpoints still need an explicitly
  provisioned least-privilege capture capability or broker.

Screenshot capture is default-deny and privacy-preserving in automated tests. For an
explicit live verification on a trusted local Linux session, set
`PB_MCP_SCREENSHOT_LIVE=1`, `PB_SCREEN_CAPTURE_ENABLE=1`,
`PB_MEDIA_WRITE_ENABLE=1`, and optionally `PB_MCP_SCREENSHOT_LIVE_OUTPUT` before
running `tests/semantics/pb_mcp_screenshot_live_test.sapp`. The normal release matrix
never captures the operator's screen.

- `neural_inference` now runs a descriptor-confined ONNX snapshot through the
  PBLang-native `stdlib/onnx.sapp` CPU executor. It does not invoke Python,
  ONNX Runtime, or a subprocess. The current deterministic subset covers
  `Identity`, arithmetic with NumPy-style broadcasting, `Relu`, `Sigmoid`,
  `Tanh`, rank-2 `MatMul`/`Gemm`, `Softmax`, `Reshape`, `Flatten`, `Transpose`,
  `Concat`, and tensor `Constant`; malformed protobuf, unknown domains/operators,
  dynamic shapes without explicit input shape, non-finite values, and exceeded
  model/tensor/operation limits fail closed. The private capability is
  `PB_AI_INFERENCE_ENABLE=1`.
- `ml_convert_to_gguf` converts bounded dense `F32`, `F16`, and `BF16`
  Safetensors snapshots into deterministic GGUF v3 entirely in PBLang. It
  validates both container directories, offsets, shapes, alignment, padding,
  duplicate names, metadata, atomic publication, and the published SHA-256.
  Architecture-specific tensor naming and metadata remain explicit caller
  inputs rather than guessed semantics; quantized source tensors currently
  fail closed. The private capability is `PB_AI_MODEL_CONVERT_ENABLE=1`.
- `tools/parity_remaining_report.sapp` prints a bounded PBLang-native summary
  grouped by category and status, without requiring `jq`.
- `data_parquet_read` uses `stdlib:parquet.sapp` to parse the real Thrift
  Compact footer and data-page headers from one descriptor-confined snapshot.
  Its current complete contract is flat REQUIRED columns using uncompressed
  PLAIN pages, with bounded metadata, rows, columns, strings and file size.
  Nested/optional/repeated schemas, dictionaries and compressed codecs fail
  closed; no Python, pandas, DuckDB, SQL interpolation or subprocess is used.
- `sys_cron_add` validates the complete five-field cron grammar (or a bounded
  standard macro), gates risky command patterns, and installs through literal
  `crontab -` argv with bounded stdin. It uses an idempotent content marker,
  cooperating-writer lock, post-install verification and best-effort rollback.
  It remains private and default-deny behind `PB_CRON_WRITE_ENABLE=1` plus the
  explicit terminal/crontab allowlist. The legacy crontab CLI has no portable
  compare-and-swap primitive against independent external writers.
- Docker/container, journald, and Kubernetes observation tools now use strict
  schemas, literal argv, bounded process groups, structured minimized output,
  and separate capabilities for inventory versus log content. Log bodies are
  hash-only by default; explicit disclosure redacts credential-shaped lines.
  `sys_process_kill` no longer follows the Rust reference's `pkill` behavior:
  it requires `confirm=true` and `PB_PROCESS_CONTROL_ENABLE=1`, rejects PID 1
  and the server itself, and signals one kernel-held Linux pidfd after checking
  process name plus start time. There is deliberately no PID-reuse fallback.
- All 15 Git/GitKraken mutation names share one PBLang implementation instead
  of duplicated aliases. Local writes require `confirm=true` and
  `PB_GIT_WRITE_ENABLE=1`; fetch/pull and push use separate capabilities plus
  `PB_GIT_REMOTE_ALLOW`. Execution uses a closed exact-argv policy, disabled
  hooks, repository serialization, bounded process groups and operation-specific
  postconditions. Pull is fast-forward-only and force push is not accepted.
- `sys_service_control` accepts only bounded systemd unit names and a fixed
  action enum. `status`, `is-active`, and `is-enabled` use one bounded
  `systemctl show` snapshot and require only `PB_SYSTEM_INSPECT_ENABLE=1`;
  mutations require the separate `PB_SERVICE_CONTROL_ENABLE=1`, execute one
  literal-argv action, suppress command output, and query the resulting unit
  state before reporting success. Mutations are serialized among cooperating
  PB-MCP writers and are never exercised against live services by the contract
  suite. Both paths also require explicit terminal enablement and a
  `systemctl` allowlist entry.
- `sys_docker_exec` improves on the reference `sh -c` behavior: callers use a
  structured argv array or a strictly parsed compatibility string, while shell
  interpreters, operators, substitutions, redirects and control characters
  are rejected. The in-container program must appear exactly in
  `PB_DOCKER_EXEC_ALLOW`; execution additionally requires
  `PB_DOCKER_EXEC_ENABLE=1`, the trusted profile, and the explicit
  terminal/docker allowlist. A running-container preflight, in-container
  TERM/KILL deadline, outer process-group deadline, bounded output and
  default output redaction are enforced. Output is returned only with
  `include_output=true`.
- `sys_docker_build` snapshots a bounded project context through no-follow
  directory handles, excludes VCS/private/secret/generated roots, normalizes
  metadata, creates deterministic ustar in PBLang, and sends it to
  `docker build -` as bounded binary stdin. Build networking is off by default
  and requires the additional `PB_DOCKER_BUILD_NETWORK_ENABLE=1` opt-in. The
  tool requires `PB_DOCKER_BUILD_ENABLE=1` plus the terminal/docker allowlist,
  caps context bytes/entries/depth and wall time, suppresses build logs, and
  verifies that the returned immutable image ID equals a post-build inspect.
  The current complete context ceiling is 512 KiB encoded tar; larger contexts
  fail explicitly instead of switching to a mutable pathname build.
- `sys_k8s_apply` snapshots one bounded UTF-8 YAML/JSON manifest through a
  held descriptor and sends the same immutable bytes over stdin to client
  dry-run, apply, and post-apply `get`. Resource names are parsed into a
  bounded structured set; manifest contents, kubectl stderr, and free-form
  output are never returned. It requires `PB_K8S_APPLY_ENABLE=1` plus the
  terminal/kubectl allowlist. Kubernetes multi-resource apply is not atomic:
  any failure after mutation reports `partial_apply_possible=true` rather
  than claiming rollback or transactionality.
- `convert_document` now extracts bounded text from TXT, Markdown, HTML, RTF,
  DOCX, and ODT through held project snapshots. `convert_qr_generate` provides
  PBLang-native L/M/Q/H QR text, SVG, and PNG rendering. `convert_pdf_extract`
  passes a descriptor-confined PDF snapshot over stdin to a fixed, bounded
  Linux `pdftotext` process. PDF reads and QR artifact writes remain explicit,
  default-deny capabilities; no project path is passed to the PDF child.
- `agent_send`, structured handoff/subagent lifecycle, fan-out and ordered
  pipeline writes now enforce strict identity/body/recipient bounds and an
  explicit `PB_AGENT_BUS_WRITE_ENABLE=1` capability. Fan-out and pipeline
  preflight every row, then publish the entire batch under one descriptor-held
  lock and one atomic replacement, so an invalid later row cannot leave a
  partial bus mutation. These six tools are complete but intentionally absent
  from public MCP discovery.
- `ai_ollama_generate` and `ai_ollama_embed` use a PBLang-only HTTP/1.0
  loopback transport with 16 KiB headers, 256 KiB requests, 1 MiB responses,
  strict JSON/vector validation, socket cleanup, and explicit local-model
  capability admission. The deterministic transport contracts and a live
  generation smoke against the local daemon pass; live model loading remains
  opt-in in the normal test suite.
- See `release/PB-MCP-rust-pblang-parity.json` for current counts and percentage.
- `tool_readiness_dashboard` exposes the same canonical counts through bounded
  status/category/query filters. Its immutable process-local readiness index
  avoids rebuilding category aggregates on every query.
- `workflow_template_generate`, `workflow_validate`, and
  `workflow_execution_plan` now provide five non-executing starter graphs,
  bounded node/edge schemas, duplicate/dangling-edge detection, cycle rejection,
  and deterministic sorted parallel levels.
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

On Linux and macOS, project reads now resolve every component with `openat` plus
`O_NOFOLLOW` and copy only the requested byte range into an anonymous descriptor
before the VM loads it. The same boundary provides held-root listing, metadata,
atomic replacement, removal and lock-serialized updates. This prevents symlink/
namespace escape and pre-quota whole-file allocation. Windows and unsupported
systems fail closed until a native root-relative directory-handle backend exists;
they do not silently downgrade to lexical-only confinement. macOS still requires
physical release-host verification. The completed
`format_prefix_lines` contract also has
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
In multi-user bearer mode, agent-bus data is now stored below a private,
descriptor-held organization namespace derived only from the authenticated
credential. Reads, writes, exact message lookup, waits, synchronization state,
and history replay cannot select another organization or fall back to the
legacy project bus. Agent labels remain caller-provided coordination metadata,
not authenticated user identities. Direct/internal calls retain the historical
single-operator bus for compatibility. Other stateful product stores are not
yet organization-isolated, so this does not establish complete product tenancy.
Generic multi-user path/file arguments are denied for `.mint-mcp` and
`.pb-mcp-private`, closing read-tool access to stale compatibility data.
Effectful organization dispatch writes bounded private start/finish audit
records; history and `log_audit_query` read only that organization journal.
Raw and projected audit readers require the distinct `audit.read` permission,
which the IAM policy grants only to organization admins and owners. Audit
records use one stable non-secret pseudonymous actor field for compatible
filtering. Identity-management tools retain their operation-specific IAM checks
and are not written to this pre-dispatch journal, preventing denied identity
calls from rotating it.
The raw audit reader processes the bounded 1 MiB journal and returns the newest
complete records within its response budget rather than an old prefix; projected
history also preserves the canonical millisecond timestamp.
Topic, roster, compact, and coordination aggregates now derive from one
immutable bus snapshot per request. Topics are ordered by most recent activity
with exact first/last timestamps; roster output retains compatibility maps and
adds per-sender kind counts plus recent activity rows; compact responses cap
included body text at 100,000 characters. Deterministic single-snapshot output
avoids the inconsistent multi-read views produced by the former implementation.
Agent-bus writes no longer use race-prone path append. On Linux they acquire a
descriptor-bound kernel lock and append one validated UTF-8 batch directly to
the held mode-0600 file with a hard 1 MiB storage ceiling. Append work is
proportional to the new batch rather than the existing journal. This is one
lock-serialized append, not a crash-atomic whole-journal replacement. IDs use secure entropy, and
`extra` fields cannot replace canonical identity, timestamp, routing, kind,
topic, or body fields. The lock file contains no payload; its mode-verification
state is observable because some removable/shared filesystems do not persist
Unix mode bits even after successful `fchmod`.

`agent_inbox_wait` and `agent_topic_wait` perform an immediate first probe,
then bounded adaptive polling between 50 and 2,000 ms. Public-profile waits are
capped at 45 seconds and return structured ready/timeout state. Client-side
polling remains preferable when the caller can avoid holding one MCP request.
The sync tools implement a persisted two-phase prepare/confirm round. Legacy
direct calls use `.mint-mcp/agent-sync/`; multi-user calls expose only
`organization-private:/agent-sync/...`. They enforce unique explicit participants, deterministic ordering,
deadlines, idempotent confirmations, participant authorization, atomic state,
kernel-lock serialization, and prepare/confirm audit records. Any failed
prepare publication aborts the round. Snapshots are capped at 65,536 characters
and obvious secret-bearing payloads are rejected. Per organization, sync state
is capped at 128 files and 4 MiB, with one-day bounded cleanup of expired or
terminal rounds. This is same-host durable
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

`convert_encoding` and `convert_binary_hexdump` are now complete native PBLang
tools. Encoding conversion supports strict UTF-8, UTF-16, UTF-32, ASCII,
ISO-8859-1, Windows-1252, Windows-1251, and IBM437 without `iconv` or silent
replacement characters. Non-UTF-8 output is returned losslessly as hexadecimal
and Base64; legacy source text uses a documented one-scalar-per-byte
U+0000..U+00FF envelope. Binary hexdump reads one bounded prefix from a held
regular-file descriptor, reports source size and truncation, and never converts
the input through UTF-8. See `examples/convert_binary/main.sapp` and
`bench/convert_binary_bench.sapp`.

`convert_archive_list` is also complete for bounded ZIP, TAR, and TGZ parsing
in pure PBLang. BZip2-, XZ-, and Zstd-compressed TAR streams use fixed absolute
executables through the shell-free bounded PBLang process supervisor when
available. Format detection uses magic bytes, not extensions. The result
publishes duplicate/traversal/absolute/link/special-entry findings, declared
expansion, limits and truncation without extracting anything. See
`examples/archive_list/main.sapp`.

`convert_archive_extract` is a private, default-deny local tool requiring
`PB_NETWORK_PROFILE=local` and `PB_CONVERT_WRITE_ENABLE=1`. It preflights every
entry, rejects traversal, duplicates, case collisions, links, special files,
encrypted/inconsistent ZIP records and unsupported ZIP64, then verifies every
file's size and ZIP CRC before filesystem mutation. On Linux it stages through
descriptor-held no-follow operations and publishes the destination atomically
without replacement; failure rolls back the random staging directory. ZIP,
TAR, TGZ, TAR.BZ2, TAR.XZ, and TAR.Zstd have executable contract coverage. See
`examples/archive_extract/main.sapp` and `bench/archive_extract_bench.sapp`.

`compress_gzip_base64` and `decompress_gzip_base64` are complete public native
PBLang tools. Compression accepts exactly one non-empty UTF-8 value or bounded
project file (256 KiB); file input uses a descriptor-confined Linux snapshot.
Decompression requires canonical standard Base64 and exactly one GZIP member,
verifies header flags, optional FHCRC, payload CRC and ISIZE, rejects trailing
members/data, and caps output at 2 MiB. Non-UTF-8 output uses the Rust-compatible
JSON Base64 envelope. See `examples/gzip_base64/main.sapp` and
`bench/gzip_base64_bench.sapp`.

The catalog is now fully covered by native pblang handlers, but not every
handler has Rust-equivalent execution depth. The remaining work is deeper
runtime parity:

1. Replace command-plan handlers with real execution only after pblang has the
   Rust server's command allowlist, argv validation, profile gates, and audit
   logging fully ported.
2. Move the next coherent low-risk tool group from `missing` or `plan-only` to complete only
   after strict schemas, bounded native behavior, focused tests, and benchmarks.
3. Extend the native Parquet reader with pure-PBLang dictionary decoding and
   bounded Snappy/Zstd/LZ4 codecs, and continue replacing external PDF/document
   boundaries where a native implementation is viable. SQLite query and schema inspection now use a stable, descriptor-
   confined snapshot and bounded read-only worker. SQLite mutation uses a
   separate trusted capability, parameter binding, a private transaction worker,
   optimistic conflict checks, atomic publication, rollback tests, and remains
   private to local PBLang callers rather than public MCP.
   Archive inventory and transactional extraction have bounded native
   implementations plus fixed-program compressed-TAR adapters.
4. Add runtime async/task primitives so the completed bounded wait tools can
   suspend without occupying one synchronous VM worker between probes.
5. Add stronger binary byte APIs for reverse-engineering tools so pblang can
   analyze arbitrary binary data without treating it as text.
6. Keep the semantic suite as the gate: no generated catalog entry should ever
   regress to `catalog-only`.

The read-only media slice no longer shells out for basic inspection.
`image_info`, `audio_info`, and the PBLang-only `media_info` read at most a
1 MiB descriptor-held snapshot, retain the same-inode source size, identify
common image/audio/video/container formats, and decode PNG/JPEG/GIF/BMP/WEBP/
PSD/ICO dimensions plus WAV/FLAC audio parameters where available. Unknown or
wrong media kinds are explicit results, and no extension-based or external-tool
fallback can turn malformed content into a successful inspection.

PBLang-native media generation includes `image_generate`,
`audio_tone_generate`, `audio_sound_effect_generate`, `music_generate`, and
`video_generate`, with `media_generation_capabilities` providing an honest
machine-readable boundary. Native image/music/video prompts seed deterministic
procedural output; they are not claimed as semantic neural inference. The
credential-free `media_generation_hook_create` and
`media_generation_hook_accept` pair supports explicit-consent handoff to an
operator or model agent with digest binding, canonical Base64, MIME/structure
validation, strict byte limits, and atomic publication. See
[`docs/MEDIA_GENERATION.md`](docs/MEDIA_GENERATION.md) and the runnable
[`examples/media_generation/main.sapp`](examples/media_generation/main.sapp).

The ten `image_*` transform and analysis tools are now complete bounded
operations rather than command plans. PNG decode/encode, resize, crop,
grayscale, flip, rotation, thumbnailing, histogram, exact comparison, and
bitmap watermarking execute through `stdlib:image_pipeline.sapp`. Alpha is
preserved and all dimensions, pixels, input bytes, and output bytes are
bounded. Non-PNG codecs are optional private Linux effects behind
`PB_MEDIA_CODEC_ENABLE=1`; they pass descriptor-snapshotted bytes through a
fixed ImageMagick executable/argument policy with process-group, memory, time,
thread, and output limits. Caller paths never cross that codec boundary.
Read, write, and codec permissions are independent and default-deny. The
current warm 16x16 microbenchmark is documented in
`bench/results/2026-08-13-image-pipeline/REPORT.md`; it explicitly does not
claim production-size image throughput.

The thirteen remaining `audio_*` transforms and analyzers are also complete
bounded operations. `stdlib:audio_pcm.sapp` provides strict PCM16 WAV
decode/encode, frame-exact segment/trim, saturating volume/mix, channel-safe
reverse, bounded speed resampling and normalization, compatible merge/split,
single-pass waveform, and single-pass silence detection. Inputs use
descriptor-held snapshots and outputs publish atomically. Compressed formats
and video audio extraction use one fixed ffmpeg byte-stream decode/encode per
input/output behind `PB_MEDIA_CODEC_ENABLE=1`; project paths never enter codec
argv. Read, write, and codec permissions remain independent and default-deny.
Current native microbenchmarks are in
`bench/results/2026-08-13-audio-pcm/REPORT.md`. This host has no fixed ffmpeg
binary, so compressed/live video paths are currently verified fail-closed, not
claimed live-success.

`image_extract_exif` is also a real PBLang implementation. It reads at most a
4 MiB descriptor-held snapshot, validates little- and big-endian TIFF plus JPEG
APP1 wrappers, follows bounded IFD graphs, rejects cycles, duplicate EXIF
segments and malformed offsets, and publishes typed metadata without launching
an EXIF utility. GPS, timestamps, free-text identity fields, owner/copyright,
serial/unique identifiers and non-standard undefined vendor payloads are
redacted before they can leave the tool boundary. XMP presence is reported but
its untrusted payload is not published. The current parser deliberately does
not claim HEIF/AVIF EXIF box support or arbitrary XMP parsing.

Current verification uses the PBLang-only process-isolated release runner in
`tools/run_release_semantic_matrix.sapp`. The historical 2026-08-13 baseline
passed all 73/73 semantic files in 783,667 ms with no failure, a 510,380 KiB
peak sampled worker-process-group RSS, and a 453,652 KiB peak coordinator RSS.
Every worker had a 768 MiB inherited address-space limit, aggregate
process-group monitoring, bounded retained output, timeout/cancellation, and an
atomic checkpoint. The current EXIF/media/security slice has a fresh focused report at
`release/PB-MCP-semantic-matrix-focused.json`; no current full-matrix artifact
is claimed after an intentionally interrupted full rerun. Neither result
overrides the incomplete functional-parity registry.
Filtered runs publish `release/PB-MCP-semantic-matrix-focused.json`, set only
`focused_gate_passed`, and cannot overwrite or satisfy the complete production
matrix gate. In-progress full and focused runs use separate `*-checkpoint.json`
files, so interruption cannot replace a completed gate report.
The shared PBLang semantic suite passes 772/772 from the previous full baseline;
focused current runs also pass `linux_dirfs`, legacy PTY, and the extended
`linux_process` lifecycle contract.

The strict entry audit for the coordination slice reports zero findings and
zero unresolved module edges across seven modules. Its whole-program result
still remains fail-closed because recursive JSON and secure-file paths exceed
the bounded AST budget; the report records 28 recursion skips and therefore
does not claim semantic or interprocedural completeness. The native DIRFS FFI
dispatcher accepts only fixed symbol/signature pairs, so caller-controlled
native-symbol dispatch is not part of this slice's trust boundary.
Strict entry scans for `terminal_tools.sapp` and `functional_registry.sapp`
also report zero findings and no malformed suppressions. The dependency-wide
terminal graph resolves all eight modules and reports zero findings, but its
linked taint pass reaches the 200,005-step bound; that result therefore remains
explicitly incomplete and is not presented as a successful whole-program
security audit.
The watcher change test still launches a fixed PBLang mutator through `/bin/sh`
only as legacy test orchestration. Production watcher code never invokes a
shell. New code should use `stdlib:linux_process.sapp`, which now supplies a
bounded nonblocking lifecycle and verified process-group cancellation.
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

## Local n8n management

The optional [n8n profile](docs/N8N.md) adds 14 PBLang MCP tools for fixed-local
workflow management, execution metadata, granted webhooks and Docker lifecycle.
It requires local account grants and existing Docker access; it does not replace
the n8n engine or provide every n8n feature. See the contract and limits before enabling.

Exact supplied-text edits can be checked with [`text_edit_preview`](docs/AGENT_EDIT.md), without file access. This is a portable MCP preview, not a claim that another client lacks editing.

[Revision-bound acceptance checking](docs/AGENT_ACCEPTANCE.md) distinguishes current declared checks from stale or missing observations; it does not execute or authenticate tests. [Client portability](docs/CLIENT_TOOL_PORTABILITY.md) explains the limits of tool parity.

`diagnostics_compare` compares exact-ID diagnostic snapshots without running a compiler or treating missing findings as proven fixes; see [the offline contract](docs/OFFLINE_MCP.md#diagnostic-snapshot-comparison-0110).

### Optional instruction catalog

The offline `ai_rag_context` tool can discover and read an operator-installed private
skill catalog using bounded, revision-bound chunks. It adds no tool names or execution
rights and ships disabled. External providers remain external dependencies. See
[the catalog contract](docs/SKILL_CATALOG.md); original caller-document RAG remains supported.

---

## Current Status, Verification Boundary & Roadmap

- **Verified Scope**: Features documented above reflect the pure-PBLang (`.sapp`) codebase and local test/verification flows present in this repository. Local host runs do not imply untested external-platform, hardware, or production cloud certifications.
- **Future Ideas & Unimplemented Concepts**: Tracked separately in [`docs/IDEAS_AND_FUTURE_ROADMAP.md`](docs/IDEAS_AND_FUTURE_ROADMAP.md) to keep verified capabilities distinct from roadmap plans.
- **Security & Responsible Disclosure**: See [`SECURITY.md`](SECURITY.md).
