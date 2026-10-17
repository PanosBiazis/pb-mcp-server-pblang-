# Sovereign LLM Cognition, Idiom Mentor, Orientation, Epistemic & Cyber/PQC Suite (`v0.35.0`)

`pb-mcp-server` `v0.35.0` provides **12 pure offline PBLang tools** backed by `stdlib:llm_cognition_suite.sapp` (`109` total offline tools) that solve Large Language Model (ΜΜΤΝ), Legacy Migration, Cyber-Defense, and Post-Quantum Cryptography challenges across the PBLang ecosystem:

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
   - Detects GUI window overflow on target screens (e.g. `1200x920` on `1366x768` $\rightarrow$ `152px` vertical overflow) and clipped widgets, and validates serial multi-layer contract DAG order (`L1_AST_COMPILER -> L1_STDLIB -> L2_MCP_SCHEMA -> L3_SHARED_SERVICE -> L4_GUI_PRODUCT`).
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
