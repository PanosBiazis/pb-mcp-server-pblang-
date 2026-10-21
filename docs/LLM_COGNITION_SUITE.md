# Sovereign LLM Cognition, Compiler/Runtime, Math & Clean-Room Suite (`v0.36.0`)

`pb-mcp-server` `v0.36.0` provides **20 pure offline PBLang tools** backed by `stdlib:llm_cognition_suite.sapp` and `stdlib:compiler_and_ecosystem_wave2.sapp` (`117` total offline tools) that solve Large Language Model (ΜΜΤΝ), Compiler/FFI/GC/LSP/Math, Legacy Migration, Cyber-Defense, Post-Quantum Cryptography, and Clean-Room Enterprise challenges across the PBLang ecosystem:

1. **`llm_idiom_mentor`** (`pblang.llm.idiom-mentor.v1`):
   - Eliminates Python/Rust/C#/JS syntax hallucinations in `.sapp` (`println(...)` $\rightarrow$ `print expr;`, `num_round(x)` $\rightarrow$ `num_floor(x + 0.5)`, braced `try/catch` $\rightarrow$ expression `try expr catch fallback`, `} else if ` $\rightarrow$ `} elif `, `map_keys` enumeration $\rightarrow$ bounded `allowed` key counter).
   - Verifies runtime contracts: O(1) `len(args)` pre-enumeration guard, `ordered_input: true`, and `write_text_atomic_result` / `parent_close_confirmed` (`fd_delta: 0`).
2. **`llm_orientation_brief`** (`pblang.llm.orientation-brief.v1`):
   - Synthesizes a concise `<30`-line `NOW.md` orientation summary (`now_line_count: 13`), decodes ecosystem shorthands (`L1`..`L4`, `OWN3-J02`, `R8-LOCAL-01/02`, `QZ-NEXT-03`, `STUDY-J01`), resolves rule hierarchy conflicts, and enforces home-Linux vs corporate-Windows project isolation.
3. **`llm_topology_truth_gate`** (`pblang.llm.topology-truth.v1`):
   - Audits L1 (`pblang`) $\rightarrow$ L2 (`pb-mcp-server`) $\rightarrow$ L3 (`pbwatermarks-remover`) $\rightarrow$ L4 (`pb-brave-addon` & product launchers) lockfile SHA-256 alignment, sealed release `MANIFEST.sha256.json` parity, dirty-worktree quarantine (`biapryx`, `sapphire`), and `--tmpfs` source-hidden execution readiness.
4. **`llm_epistemic_claim_gate`** (`pblang.llm.epistemic-gate.v1`):
   - Separates local Linux / Xvfb / modeled verification from physical hardware (`BME688`), physical Windows/macOS execution, and billing-blocked hosted GitHub Actions CI, blocking over-eager completion claims.
5. **`llm_dualstack_contract_check`** (`pblang.llm.dualstack-commercial.v1`):
   - Validates Greek 9-digit AFM Modulo-11 & wholesale/retail myDATA/ELP rules, SoftOne 11-column ledger & brought-forward math, `pbduallock` single-lock default & email quota thresholds (`90%` warning at `5,400/6,000`, `100%` hard-stop at `6,000/6,000`), White-Label brand sanitization, and `.sapp` $\leftrightarrow$ C#/.NET 10 field parity.
6. **`llm_gui_viewport_and_dag`** (`pblang.llm.viewport-and-dag.v1`):
   - Detects GUI window overflow on target screens (e.g. `1200x920` on `1366x768` $\rightarrow$ `152px` vertical overflow) and clipped widgets, and validates serial multi-layer contract DAG order (`L1_AST_COMPILER -> L1_STDLIB -> L3_MCP_SCHEMA -> L3_SHARED_SERVICE -> L4_GUI_PRODUCT`).
7. **`llm_delphi_blazor_migrator`** (`pblang.llm.delphi-blazor-migrator.v1`):
   - Extracts hidden business rules from Delphi VCL event handlers (`OnChange`, `OnClick`, `OnCalcFields`, `BeforePost`) and unit globals, flags synchronous `FieldByName` / `Application.ProcessMessages` hazards, verifies penny-exact 2-decimal EUR VAT (`24%`, `13%`, `6%`) & 12-digit GEMI equivalence, and emits a stateless async .NET 10 / Blazor DI blueprint.
8. **`llm_von_neumann_bpe_shield`** (`pblang.llm.von-neumann-bpe-shield.v1`):
   - Enforces hardware-like NX/DEP separation between `SYSTEM_INSTRUCTION_PLANE` and `UNTRUSTED_DATA_PLANE` (blocking Prompt Injection), bypasses BPE tokenization blind spots with deterministic character counting, string reversal, and arbitrary-precision string BigInt arithmetic, and refutes false user premises (Anti-Sycophancy Gate).
9. **`llm_attention_continual_guard`** (`pblang.llm.attention-continual-guard.v1`):
   - Mitigates Transformer $O(N^2)$ middle-context decay ("Lost in the Middle") by hoisting critical invariants from the `25%..75%` zone, prevents Catastrophic Forgetting of `prior_invariants` across updates, and detects synthetic AI-slop / Model Collapse.
10. **`llm_causal_world_alignment_gate`** (`pblang.llm.causal-world-alignment.v1`):
    - Distinguishes spurious correlation from `do(X)` causal intervention, detects Out-of-Distribution (OOD) Z-score anomalies, validates physical hardware tolerances (`thermal_drift_celsius`, `contact_resistance_ohm`, `rf_snr_db`), emits a 4-step white-box proof trace, and blocks Goodhart's Law reward hacking.
11. **`llm_cyber_pqc_user_shield`** (`pblang.llm.cyber-pqc-user-shield.v1`):
    - Protects internet users against lookalike phishing domains, unwatermarked voice-clone deepfakes, session cookie hijacking, and UI dark patterns while auditing SHA-256 dependency pinning, C/C++ memory hazards (`strcpy`/`sprintf`/`free` without `NULL`), and Post-Quantum Cryptography (`Harvest Now, Decrypt Later` `RSA`/`ECDSA` vs NIST FIPS 203/204 `ML-KEM-768` & `ML-DSA-65`).
12. **`llm_historical_cycle_resolver`** (`pblang.llm.historical-cycle-resolver.v1`):
    - Resolves historical cycle claims (`Cycles 1..27`, `113` historical requirements) against live `Cycle 28` runtime truth and quarantines dated handoff statements when mistakenly treated as live execution authority.
13. **`pblang_backend_semantics_audit`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Verifies uniform parser/typechecker/closure/exception semantics, fail-closed rejection of unverified native backends (`PB-02-002`), and exact 16-digit integer/float JSON roundtrip decoding via `stdlib:json_decode.sapp` (`PB-02-020`).
14. **`pblang_ffi_guarded_scope_check`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Enforces host/FFI primary-error preservation across secondary cleanup errors, zero leaked resource handles (`PB-02-005`), bounded C-string enforcement, and signature-verified process-isolated FFI tuple admission (`PB-02-008`).
15. **`pblang_polyglot_replacement_gate`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Enforces 100% PBLang replacement of legacy polyglot/FFI blocks with $\ge 1.0$ functional/visual parity while deactivating (never deleting) legacy blocks with SHA-256 archival (`PB-01-002`) and explicit boundary optimizations (`PB-02-015`).
16. **`pblang_cycle_gc_audit`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Runs deterministic root-trace and reference-cycle garbage collection with bounded incremental pause budgets and SMP safepoint epoch synchronization (`PB-02-006`).
17. **`pblang_lsp_debug_step`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Performs 100% PBLang LSP semantic diagnostics (undefined symbols, rename collision detection) and interactive debugger stepping (`PB-02-017`).
18. **`pblang_math_analytic_solver`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Solves linear/quadratic equations, $2\times 2$ matrix determinant/trace/inverse, and symbolic polynomial derivatives & definite integrals with step-by-step Greek analytic derivations (`PB-02-021`).
19. **`pblang_locale_matrix_sync`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Synchronizes multi-locale translation dictionaries (`PBLocaleMatrix`) against canonical keys and detects missing keys or `{0}` placeholder mismatches (`PB-06-001`).
20. **`pblang_contract_and_datasheet_guard`** (`pblang.compiler-ecosystem-wave2.v1`):
    - Generates SHA-256 sealed bilingual (EL/EN) B2B SaaS/GDPR/SLA contracts (`PBContractGuard`) and 2-page print-ready executive product datasheets (`PBDatasheetOnePager`) (`PB-06-001` / `PB-04-021`).

