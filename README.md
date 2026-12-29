<div align="center">

<img src="assets/brand/icon.svg" width="92" height="92" alt="PB-MCP-Server Icon" />

# PBMCP (`100%` Pure `PBLang`)

**Zero-Dependency Sovereign Model Context Protocol (`MCP 2025-06-18`) Server & Cross-OS Web Dashboard — written `100%` in Pure [`PBLang`](https://github.com/PanosBiazis/pblang) (`.sapp`)**

[![Release](https://img.shields.io/badge/release-v1.0.0%20Universal%20Edition-0A84FF?style=for-the-badge)](https://github.com/PanosBiazis/pbmcp/releases/tag/v1.0.0)
[![Live MCP Tools](https://img.shields.io/badge/MCP%20Tools-1%2C033%20Live%20(%201%2C185%20Handlers)-10B981?style=for-the-badge)](#tool-ecosystem-overview)
[![Protocol](https://img.shields.io/badge/MCP-2025--06--18%20Tools%20%7C%20Resources%20%7C%20Prompts%20%7C%20SSE-6366F1?style=for-the-badge)](#http-sse--web-dashboard-endpoints)
[![Web UI](https://img.shields.io/badge/Web%20UI-Zero--JS%20%7C%2010%20Languages%20%7C%20WCAG%20AAA%20A%2B-F59E0B?style=for-the-badge)](#10-language-zero-js-wcag-aaa-web-dashboard)
[![Windows DirFS](https://img.shields.io/badge/Windows%202025%20DirFS-11%2F11%20PASS-16A34A?style=for-the-badge)](#honest-verification-matrix--security)
[![License](https://img.shields.io/badge/License-Apache--2.0-00C7B7?style=for-the-badge)](LICENSE)

[Quick Start](#quick-start) · [Universal Downloads](#universal-multi-os--multi-device-downloads-v100) · [Architecture](#architecture) · [Tool Ecosystem](#tool-ecosystem-overview) · [Web Dashboard](#10-language-zero-js-wcag-aaa-web-dashboard) · [Security & Verification](#honest-verification-matrix--security) · [Releases](https://github.com/PanosBiazis/pbmcp/releases)

</div>

---

## Why PB-MCP-Server?

**`PB-MCP-Server`** is a self-contained, zero-dependency implementation of the **Model Context Protocol (`MCP 2025-06-18`)** written exclusively in pure `pblang` (`.sapp`) — with **zero** Node.js, Python, Docker, external packages, or telemetry.

- **Full MCP `2025-06-18` Transport & Surface:** `tools/list` (`1,033` live tools, `11` pages, `0` duplicates), `tools/call` (`1,185` native handlers, `100%` routed), `resources/list` & `resources/read` (`5` read-only `pb-mcp://*` resources), `prompts/list` & `prompts/get` (`5` structured prompts), and Streamable **SSE** (`GET /events`, `GET /mcp`).
- **Two Deployment Modes Out of the Box:**
  1. **Full Server (`main.sapp`):** `stdio` MCP server or `HTTP + SSE + Web Dashboard` (`1,033` live tools).
  2. **Sealed Offline Stdio (`tools/offline_stdio.sapp`):** `275` strictly zero-network sovereign tools (`0` outbound sockets, deterministic offline execution).
- **10-Language Zero-JS WCAG 2.1 AAA Web Dashboard (`/ui`):** Built-in responsive HTML/CSS/SVG interface (`EL, EN, DE, FR, ES, IT, PT, ZH, JA, AR` with `dir="rtl"`) that works everywhere — Desktop, Mobile, Tablet, and low-RAM embedded browsers — with **`0` `<script>` tags** and **Grade `A+`**.
- **Security & Privacy First:** Fail-closed capability gates, anti-SSRF guards, strict Content-Security-Policy, automatic secret/PII redaction, zero telemetry, and clean standalone portability (`src/cleanroom/` bundled fallback, verified inside an isolated **KVM Linux 6.14 VM**).

---

## Quick Start

### Prerequisites
Install the standalone [`PBLang`](https://github.com/PanosBiazis/pblang/releases/latest) binary (`v6.8.0+`) on **Linux, Windows, macOS, FreeBSD, ARM64, or Android**.

### Run Locally
```bash
git clone https://github.com/PanosBiazis/pbmcp.git
cd pbmcp

# 1. Inspect live tool catalog, protocol capabilities & security status
pblang run main.sapp -- status

# 2. Start MCP stdio server (for IDE / agent MCP clients)
pblang run main.sapp -- stdio

# 3. Start HTTP + SSE + 10-Language Zero-JS Web Dashboard
#    Open http://127.0.0.1:8090/ui in any browser
pblang run main.sapp -- serve 8090

# 4. Run sealed zero-network offline stdio server (275 sovereign tools)
pblang run tools/offline_stdio.sapp
```

> **Zero-Install Prebuilt Universal Bundles:** Download a self-contained bundle for **Windows (`x86_64`/`ARM64`/`x86`)**, **Linux (`x86_64`/`ARM64`/`RISC-V 64`/`ARMv7`/`x86`/MIPS32 Routers/PPC64le/MIPS64el)**, **macOS Universal2**, **FreeBSD (`x86_64`/`ARM64`)**, **Android (`.apk` & Dual-ABI)**, **iOS (`ARM64`)**, **WASM/WASI**, **32-bit MCUs**, or **16-bit/8-bit** from the [`v1.0.0` Universal GitHub Release](https://github.com/PanosBiazis/pbmcp/releases/tag/v1.0.0), extract, and run `./pb-mcp-server.sh` (or `pb-mcp-server.bat`) immediately — no separate `pblang` install needed!

### MCP Client Configuration (`stdio`)
```json
{
  "mcpServers": {
    "pbmcp": {
      "command": "pblang",
      "args": ["run", "/path/to/pbmcp/main.sapp", "--", "stdio"]
    }
  }
}
```

---

## Universal Multi-OS & Multi-Device Downloads (`v1.0.0`)

Every prebuilt bundle in [`v1.0.0`](https://github.com/PanosBiazis/pbmcp/releases/tag/v1.0.0) (`26` SHA-256 verified artifacts) is **self-contained** — extract and run `./pb-mcp-server.sh` (Unix) or `pb-mcp-server.bat` (Windows) with **zero external prerequisites**:

| Tier | Platforms / Devices | Release Bundle(s) |
| :--- | :--- | :--- |
| **64-bit Desktop & Server** | Linux (`x86_64`, `ARM64`, `RISC-V 64`, `PPC64le`/`MIPS64el`), Windows (`x86_64`, `ARM64`), macOS Universal2 (`ARM64`+`x86_64`), FreeBSD (`x86_64`+`ARM64`) | `pb-mcp-server-v1.0.0-{linux-x86_64,linux-arm64,linux-riscv64,linux-workstation-alt64,macos-universal,freebsd-x86_64-arm64}.tar.gz`, `pb-mcp-server-v1.0.0-{windows-x86_64,windows-arm64}.zip` |
| **Mobile** | Android Universal Dual-ABI (`.apk` & `ARM64`/`x86_64`), iOS (`ARM64`) | `pb-mcp-server-v1.0.0-android-universal.apk`, `pb-mcp-server-v1.0.0-android-arm64-x86_64.tar.gz`, `pb-mcp-server-v1.0.0-ios-arm64.tar.gz` |
| **WebAssembly** | `WASM32` / `WASI` | `pb-mcp-server-v1.0.0-wasm32-wasi.tar.gz` |
| **32-bit Desktop, Embedded & Routers** | Windows `x86`, Linux `x86`, `ARMv7hf`/`armel`, `MIPS32`/`PowerPC32` Routers | `pb-mcp-server-v1.0.0-windows-x86.zip`, `pb-mcp-server-v1.0.0-{linux-x86,linux-armv7-armel,linux-routers-classic32}.tar.gz` |
| **32-bit Bare-Metal MCUs** | ARM Cortex-M0/M4 & RISC-V `RV32IM` | `pb-mcp-server-v1.0.0-mcu-32bit-cortexm-rv32.tar.gz` |
| **16-bit & 8-bit Legacy** | 8086 DOS `.COM`, CP/M Z80 `.COM`, C64 6502 `.PRG`, Arduino AVR8 `.HEX` | `pb-mcp-server-v1.0.0-legacy-8bit-16bit.zip` |
| **Source, Offline & Supply Chain** | Full Source, 275-Tool Offline Sealed, CycloneDX 1.5 SBOM, Live Windows-2025 DirFS Evidence, Matrix JSON & Checksums | `pb-mcp-server-v1.0.0-source.tar.gz`, `pb-mcp-server-v1.0.0-offline-sealed.tar.gz`, `pb-mcp-server-v1.0.0.cdx.json`, `PB-MCP-windows-dirfs-matrix.json`, `pb-mcp-server-v1.0.0-universal-matrix.json`, `SHA256SUMS.txt` |

---

## Architecture

```mermaid
flowchart LR
    C1["MCP Clients (stdio / JSON-RPC 2.0)"] --> P["src/mcp_protocol.sapp (MCP 2025-06-18)"]
    C2["HTTP / SSE / Browsers (/ui)"] --> S["src/server.sapp + Zero-JS Dashboard"]
    S --> P
    P --> G["src/security.sapp (Fail-Closed Gates & Redaction)"]
    G --> R["src/router.sapp (1,033 Live Tools / 1,185 Handlers)"]
    R --> H1["Core & Catalog Tools (997 Entries)"]
    R --> H2["Sovereign Offline Suite (275 Sealed Tools)"]
    R --> H3["Bundled Cleanroom (src/cleanroom/*)"]
    C1 -. "Zero-Network Mode" .-> O["tools/offline_stdio.sapp (275 Tools)"]
```

---

## HTTP, SSE & Web Dashboard Endpoints

| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/mcp` | `POST` / `GET` | MCP `2025-06-18` JSON-RPC 2.0 (`tools`, `resources`, `prompts`) & Streamable SSE |
| `/events` | `GET` | Server-Sent Events (`text/event-stream`) live server status stream |
| `/ui`, `/dashboard` | `GET` | 10-Language Zero-JS WCAG 2.1 AAA Web Dashboard (`?lang=el\|en\|de\|fr\|es\|it\|pt\|zh\|ja\|ar&theme=dark\|light\|hc`) |
| `/ui/tool?name=...` | `GET` | Zero-JS interactive tool documentation & JSON Schema inspector |
| `/tools`, `/tools/search?q=...` | `GET` | Machine-readable catalog listing and keyword search |
| `/call` | `POST` | Direct schema-validated tool invocation |
| `/health`, `/selftest` | `GET` | Live boundary status and built-in self-test execution |
| `/openapi.json` | `GET` | OpenAPI `3.1.0` specification of the HTTP surface |

---

## Tool Ecosystem Overview

All **`1,033` live MCP tools** (`1,185` native handlers, `0` unrouted or missing entries) are pure `pblang` modules organized across major engineering domains:

| Domain | Representative Capabilities |
| :--- | :--- |
| **Compiler, Safety & Native Linker** | Unified `5`-profile compiler pipeline (`fast\|standard\|strict\|safety-max\|baremetal`), SHA-256 cache short-circuit, affine ownership & LIFO `0-GC` defer analysis, strict-int / `@nogc` / `@arena` / checked 3-ISA inline asm, and 8-target strict-`W^X` native executable linker (`Linux`/`FreeBSD` ELF64, `Windows` PE32+, `macOS` Mach-O 64) |
| **Formal Math, Provers & HPC** | Tarski CAD over $\mathbb{R}$, Cooper Presburger over $\mathbb{Z}$, Lean-4-class CIC proof kernel, Diophantine / LLL, Gröbner bases, persistent homology, and multi-target `@gpu` shader emission (`SPIR-V 1.5`, `WGSL`, `PTX 8.0`) |
| **Embedded ACID DB & Search** | Embedded B+Tree + WAL SQL engine (`PBDB`), inflectional `BM25` full-text search, and Apache `Parquet v1` binary columnar roundtrip |
| **Documents, Cleanroom & Media** | Archival `PDF/A-3b` synthesis with `PAdES` sealing, bundled spectral/text/container Cleanroom (`src/cleanroom/*`), responsive SVG charts (`8` chart families), and 3D Cook–Torrance PBR + SAH-BVH ray tracing |
| **Security, Privacy & Supply Chain** | Linear-time `PikeVM` regex (zero `ReDoS`), `CycloneDX 1.5` & `SPDX 2.3` SBOM generation, OPSEC redactor, anti-SSRF guards, and fail-closed project confinement |
| **UI Vision & Cross-Device QA** | Pure-`PBLang` temporal motion QA, WCAG 2.1 AAA layout/touch-scope/z-order auditing, semantic intent planning, and ROI zoom inspection |
| **Hardware, Radio & Embedded** | `0mW-TX` passive radio/broadcast tooling, GNSS/NMEA, NFC, microcontroller catalogs, and zero-external-tool multi-ISA verification |
| **AI, Memory & Knowledge Graphs** | Local vector search, rank fusion, context budgeting, graph traversal, structured data tables, diff/compression utilities, and offline reasoning verification |

---

## 10-Language Zero-JS WCAG AAA Web Dashboard

Built directly into `src/sovereign_web_dashboard.sapp` with **zero client-side JavaScript** (`0` `<script>` tags) and strict CSP:

- **10 Languages:** Greek (`el`), English (`en`), German (`de`), French (`fr`), Spanish (`es`), Italian (`it`), Portuguese (`pt`), Chinese (`zh`), Japanese (`ja`), and Arabic (`ar`, automatic `dir="rtl"`).
- **3 Accessible Themes:** Obsidian Dark (`dark`), Auto Light (`light`), and WCAG 2.1 `AAA+` High-Contrast (`hc`).
- **Interactive Without JS:** Native `<form>` search/filtering, inline responsive `<svg>` category distribution chart, and per-tool schema inspector (`/ui/tool?name=...`) — verified **Grade `A+` (`0` issues)** across all 10 locales.

---

## Honest Verification Matrix & Security

We strictly distinguish **live host/VM execution**, **built-in CPU emulation**, and **pending physical-host gates** — never spoofing verification results:

| Verification Tier | Status | Live Measured Evidence |
| :--- | :---: | :--- |
| **Linux `x86_64` Host Full Suites** | ✅ **PASS** | Full Catalog & 10-Lang Dashboard (`12/12`), Offline Sovereign Suite (`76/76`), Emulated Multi-OS & Micro-VM (`6/6`), MCP Protocol (`PASS`), Windows DirFS Evidence Contract (`PASS`), CI Source Validation (`ok=true`, `0` Python scripts) |
| **Isolated KVM Linux `6.14` VM (Clean Clone)** | ✅ **PASS** | **`114/114 PASS`** inside a fresh hardware-virtualized KVM VM (`qemu-system-x86_64 -enable-kvm -m 2048`) with zero sibling repos and zero host paths |
| **Pure-`PBLang` Multi-OS `x86_64`/`AArch64` Emulator & Micro-VM Prism** | ✅ **PASS** | All `8/8` OS×ISA strict-`W^X` binaries (`Linux`, `FreeBSD`, `Windows PE32+`, `macOS Mach-O 64` × `x86_64`/`AArch64`) executed in Pure `PBLang` + `4/4` Micro-VM Prism guests (`emulated: true, physical_host: false`) |
| **GitHub Actions CI (`ubuntu-24.04` & `windows-2025`)** | ✅ **PASS** | `Source validation` green on `main` (`0` Python, `0` host-path leaks); `Windows x86_64 NtCreateFile DirFS Matrix` (`windows-2025`) live verified |
| **Physical Windows `NtCreateFile` DirFS Gate** | ✅ **PASS (`11/11`)** | **Global handle confinement complete (`linux` + `macos` + `windows`)!** Verified live on Microsoft Windows Server 2025 `x86_64` (`NtCreateFile`, `OBJ_DONT_REPARSE` junction refusal, atomic replacement, descriptor locks, bounded reads, handle remove — cryptographic evidence in `release/PB-MCP-windows-dirfs-matrix.json`, `windows_physical_verification_pending: false`) |

See [SECURITY.md](SECURITY.md) for vulnerability reporting and security policy details.

---

## Project Layout

```text
pbmcp/
├── main.sapp                         # Primary CLI entrypoint (status | stdio | serve <port>)
├── pblang.toml / pblang.lock         # Package manifest & portable content-addressed lockfile
├── src/
│   ├── mcp_protocol.sapp             # MCP 2025-06-18 JSON-RPC 2.0 (tools, resources, prompts)
│   ├── server.sapp                   # HTTP + SSE + OpenAPI + /selftest + /ui server
│   ├── router.sapp                   # Unified schema-validated router (1,185 handlers)
│   ├── catalog.sapp                  # Tool catalog & readiness registry (997 entries)
│   ├── security.sapp                 # Fail-closed confinement, anti-SSRF & secret redaction
│   ├── sovereign_web_dashboard.sapp  # 10-language Zero-JS WCAG 2.1 AAA Web Dashboard
│   ├── noo_sovereign_ecosystem_tools.sapp # Sovereign offline ecosystem handlers
│   └── cleanroom/                    # Bundled standalone Cleanroom modules
├── tools/
│   ├── offline_stdio.sapp            # Sealed zero-network stdio MCP server (275 tools)
│   ├── ci_source_validation.sapp     # 100% Pure-PBLang CI hygiene & metadata validator
│   ├── build_universal_mcp_release.sapp # Universal release, SBOM & 8-target emulator builder
│   └── run_windows_dirfs_matrix.sapp # Physical Windows x86_64 DirFS verification runner
├── tests/                            # Full protocol, dashboard, sovereign, emulator & VM suites
├── docs/ & examples/                 # Architecture guides & usage examples
├── CHANGELOG.md / SECURITY.md / CITATION.cff / LICENSE
```

---

## Running Verification Locally

```bash
# Full catalog (1,033 tools), MCP 2025-06-18 & 10-language Grade A+ dashboard
pblang run --allow-all tests/pb_mcp_v070_full_catalog_and_web_dashboard_test.sapp

# Offline sealed sovereign suite (76/76)
pblang run --allow-all tests/noo_sovereign_ecosystem_and_desktop_remember_test.sapp

# Multi-OS 8-target emulator & Entelechon Micro-VM Prism verification (6/6)
pblang run --allow-all tests/pb_mcp_v075_emulated_multios_and_microvm_test.sapp

# Repository hygiene, 0-Python & metadata validation
pblang run --allow-all tools/ci_source_validation.sapp
```

---

## Release Artifacts, Citation & License

- **Latest Universal Release:** [`v1.0.0` Public Edition](https://github.com/PanosBiazis/pbmcp/releases/tag/v1.0.0) (`26` SHA-256 verified universal artifacts covering `64-bit` Desktop/Server/Mobile, `WASM/WASI`, `32-bit` Linux/Windows/Routers, `32-bit` Bare-Metal MCUs, `16-bit`/`8-bit` legacy, CycloneDX 1.5 SBOM, live Windows 2025 DirFS evidence, and `SHA256SUMS.txt`).
- **History:** See [CHANGELOG.md](CHANGELOG.md).
- **Citation:** See [CITATION.cff](CITATION.cff).
- **License:** Licensed under the [Apache License 2.0](LICENSE). Copyright © 2026 Panagiotis (Panos) Biazis (`@PanosBiazis`).
