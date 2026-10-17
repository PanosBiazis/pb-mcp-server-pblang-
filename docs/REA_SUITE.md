# Sovereign REA, Decompilation & Structured DOM Suite (`src/rea_tools.sapp` / `stdlib:rea_suite.sapp`)

`pb-mcp-server` v`0.33.0` and `pblang` include a 100% pure, offline Reverse Engineering, Decompilation, Protocol Reconstruction, and Structured Web/DOM Scraping suite (`stdlib:rea_suite.sapp` and `src/rea_tools.sapp`).

This suite eliminates the need for external third-party reverse-engineering or scraping dependencies such as **Ghidra**, **IDA Pro**, **Capstone**, **Hopper**, **Rizin**, **BeautifulSoup4 (`bs4`)**, **Scrapy**, **lxml**, or **`rea-agents`**.

## Security Guarantees

1. **Zero Target Execution (`target_executed: false`)**: Binary and source artifacts are analyzed strictly as byte/text data structures; target binaries and scripts are never executed.
2. **Zero Shell or External Subprocess Invocation (`shell_used: false`)**: All disassembly, CFG construction, binary format parsing, and HTML/DOM scraping run natively in PBLang.
3. **Explicit Prompt-Injection Screening (`prompt_injection_guard`)**: Extracted strings, source modules, and HTML documents are screened for embedded prompt-injection directives (`_meta.provenance.untrusted_content: true`).

## Offline MCP Tools (`6` Tools)

| Tool Name | Format Identifier | Replaces External Tools | Summary |
|---|---|---|---|
| `rea_binary_audit` | `pblang.rea.binary-audit.v1` | `readelf`, `pefile`, `binwalk`, `detect-it-easy` | ELF/PE/.NET CIL/Mach-O/WASM/DEX/SQLite3/EVM header & architecture recognition, Go/Rust/.NET/Flutter compiler provenance, static mitigations (`PIE`, `NX`, `RELRO`, `Canary`, `FORTIFY`, `CET endbr64`), Shannon entropy, AES/SHA-256/ChaCha20/UPX signatures. |
| `rea_decompile_cfg` | `pblang.rea.decompile-cfg.v1` | `ghidra`, `ida_pro`, `capstone`, `objdump`, `rizin` | Multi-architecture machine-code decoding (`x86_64`, `aarch64`, `evm`, `wasm`), basic-block Control-Flow Graph (CFG), cyclomatic complexity, call/jump cross-references (`xrefs`), and structured high-level pseudocode synthesis. |
| `rea_application_graph` | `pblang.rea.application-graph.v1` | `rea-agents`, `madge`, `electronegativity` | JS/TS/Electron/multi-language module dependency graph, IPC channels, HTTP routes, native bridges, storage entities, feature-seed tracer, Electron security posture score, and copyright-safe cleanroom blueprints. |
| `rea_protocol_reconstruct` | `pblang.rea.protocol-reconstruct.v1` | `mitmproxy`, `har-to-openapi`, `netzob` | HTTP/REST API template inference (`/{id}`, `/{uuid}`) and binary wire frame protocol analysis (magic prefix, fixed vs variable length, `u16be`/`u16le`/`u8` length fields). |
| `rea_dom_scrape_extract` | `pblang.rea.dom-scrape-extract.v1` | `beautifulsoup4`, `scrapy`, `lxml`, `cheerio` | Soup-tolerant HTML/XML DOM parser, `#id`/`.class`/`tag` selector engine, structured HTML `<table>`, `<form>`, link, and `JSON-LD` extraction, declarative `item_schema` pipeline, and `crawl_rules` frontier deduplication. |
| `rea_evidence_ledger` | `pblang.rea.evidence-ledger.v1` | `rea-agents`, `bindiff` | Facet-aware function/artifact dossier comparison (`pseudocode`, `assembly`, `comments`, `callers`, `callees`, `references`, `strings_names`, `cfg` — keeping unavailable facets `"unknown"`) and cleanroom readiness gate. |
