# Releases

This project uses named source snapshots so a checkout can be reproduced and compared without replacing a working installation.

## `v0.4.0` · 2026-11-13 (`PBLang v2.7.0` Tarski CAD, Cooper Presburger, Lean-4 CIC Proof Kernel, Neural Handwritten Math OCR & Native SIMD/OpenCL HPC)

- **New deterministic offline Sovereign MCP tool (`pblang_formal_prover_cad_and_hpc`):** Added `src/formal_prover_cad_hpc_tools.sapp` wired into `src/catalog.sapp`, `src/router.sapp`, `src/functional_registry.sapp`, and `main.sapp` `selftest`, exposing `cad` (Tarski–Collins–Hong RCF quantifier elimination & decision), `presburger` (Cooper exact $\mathbb{Z}$ quantifier elimination), `cic_prove` (Lean-4-class De Bruijn `CIC` dependent type kernel & 37-theorem `PBLib` with `sorry_count == 0`), `diophantine_lll` (local modular/Hensel obstruction & `LLL`/$\overline{\mathbb{Q}}$ minimal polynomials), `handwriting_ocr` (154D MLP handwritten 2D math OCR + symbolic CAS), and `hpc_pde` (local C99 SIMD + Multi-Core + OpenCL 2D/3D MG-PCG Poisson solver).
- **Sovereign runtime & lockfile upgrade:** Upgraded `stdlib` portable `pblang-package-tree-v2` lock digest to `PBLang v2.7.0` and bumped package/MCP `serverInfo` version from `0.3.0` to `0.4.0`.

## `v0.3.0` · 2026-11-13 (`PBLang v2.6.0` Universal Math Concept Cards, 9D SI/Currency/Bit Dimensional Analysis & Buckingham Pi)

- **New deterministic offline MCP tool (`pblang_universal_math_concept_and_si_card`):** Added `src/math_concept_si_tools.sapp` wired into `src/catalog.sapp`, `src/router.sapp`, `src/functional_registry.sapp`, and `main.sapp` `selftest`, exposing `concept_card` (compact JSON default + optional `<svg>`), `si_dimensions` (9D SI + `EUR`/`USD`/`GBP` + `bit`/`B`/`KiB`/`MiB`/`GiB`/`TiB`/`Gbps`), `buckingham_pi` (exact rational dimensionless $\Pi$ groups), and `convert_unit` (including affine `degC`/`degF`/`K`).
- **Sovereign runtime & lockfile upgrade:** Upgraded `stdlib` lock digest to `PBLang v2.6.0`, added sovereign runtime relative package fallback in `src/content_signal_tools.sapp` and `src/desktop_stream.sapp`, and bumped package/MCP `serverInfo` version to `0.3.0`.

## `v0.2.0` · 2026-11-06 (Full de-embedding from `pblang` `v1.3.0` & reconciliation)

- **Consolidated standalone repository:** Reconciled all `src/*.sapp` handlers and migrated the remaining `pb_mcp_*` semantics tests (`pb_mcp_http_admission_test.sapp`, `pb_mcp_selftest_test.sapp`, `pb_mcp_server_cors_test.sapp`, `pb_mcp_web_ssrf_test.sapp`) and documentation out of `pblang` (`v1.3.0`).
- **SSRF & manifest fixes:** Ported `_last_at`, WHATWG backslash/userinfo authority stripping, and `parse_number` SSRF private-host guard fixes into `src/web_tools.sapp`, and added the explicit `pbremote = { path = "../pbremote" }` dependency to `pblang.toml`.
- **Reconciliation audit:** Documented in [`docs/RECONCILIATION_2026-11-06.md`](docs/RECONCILIATION_2026-11-06.md).

## Source snapshot · 2026-10-11

- **Application source base:** [`5fb70bffba2233bf2c9470b7038e97555062520f`](https://github.com/PanosBiazis/pb-mcp-server-pblang-/commit/5fb70bffba2233bf2c9470b7038e97555062520f). The snapshot adds repository navigation and this guide; it does not change application behavior.
- **Snapshot tag:** [`snapshot-2026-10-11`](https://github.com/PanosBiazis/pb-mcp-server-pblang-/releases/tag/snapshot-2026-10-11). The GitHub release resolves to the exact documentation commit on `main`.
- **Distribution:** prerelease source snapshot. GitHub provides source archives; no installable binaries or platform packages were built or attached for this snapshot.

### Start here

The [README](README.md) remains authoritative for commands, supported modes and current limitations. Use the compatible PBLang runtime and dependencies it specifies. A version label alone does not establish runtime or backend compatibility; record the actual runtime revision and binary hash when reproducing a result. This snapshot does not select or certify a new runtime installation.

### Dependency record

These files are preserved from the source base, without dependency upgrades:

- [`pblang.toml`](pblang.toml), SHA-256 `c49f0277beed42689b908beacda2eb4ab626374ccb1835013469c375085d2999`.
- [`pblang.lock`](pblang.lock), SHA-256 `09fa447028ce1b420f5906dd0698d72932aeea9350075943a9cd21a7d3f4d527`.

Sibling dependencies may require separate repositories and are not automatically included in GitHub source archives. Follow the documented dependency setup before running the product.

### Validation and limits

The documentation refresh checks the newly added relative links, intended two-file change, whitespace, and newly added content for local paths or credentials. It verifies the repository remains private and the delivered commit reaches remote `main`.

No new runtime, installation, hardware or cross-platform tests are performed for this documentation snapshot. Existing test and audit results remain scoped to their original revisions and environments. This release does not convert unavailable, blocked or unrun hosted CI into a pass, and does not certify production readiness.

### Reproduce or return to an earlier snapshot

Check out the release tag in a separate working directory and follow the README. Preserve uncommitted work before switching versions. Existing installations are unchanged by downloading this snapshot.
