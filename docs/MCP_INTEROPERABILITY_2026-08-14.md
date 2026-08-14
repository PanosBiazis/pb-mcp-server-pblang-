# MCP interoperability and 600+ tool inventory

Verified: 2026-08-14

The PBLang implementation exposes 670 unique authenticated MCP tool names, 363
least-privilege public names, 635 unified catalog entries, and 644 routed native
handlers. `tools/catalog_inventory.sapp` paginates both discovery views and
recomputes these counts without relying on README constants.

The server includes 12 PBLang-native interoperability operations for safely
combining catalogs and clients inspired by Windows, macOS, Claude-compatible,
and other MCP ecosystems:

- protocol and least-capability negotiation;
- bounded catalog merge, diff, and conflict detection;
- deterministic retries, fixed-window admission, and exact timeout allocation;
- lossless ordered batch partitioning;
- stable JSON-RPC error normalization;
- explicit output/header secret redaction;
- deterministic model-free tool ranking.

These operations consume MCP data contracts; they do not copy another server's
source and do not silently grant host capabilities. Existing filesystem,
process, network, desktop, device, IDE, AI, media, database, Git, analysis, and
organization tools retain exact schemas and independent capability gates.

Twenty additional `computer_*` operations provide a portable computer-use
contract inspired by useful Windows and macOS automation MCP shapes: click,
move, drag, scroll, type, shortcuts, wait conditions, screenshots, UI queries,
multi-display geometry, frame pacing, permissions, and bounded action batches.
They execute real validation, geometry and policy logic but deliberately perform
no host effect. Input actuation, accessibility inspection and capture remain
separate capabilities with explicit operator approval and verified platform
backends. This naming prevents a plan result from being mistaken for a
successful click or capture. Run `examples/computer_use_contracts/main.sapp`
for an effect-free example.

Windows/macOS-style host effects are not advertised merely because their tool
shape can be represented. Linux and macOS have descriptor-held project
filesystem backends. A PBLang-native Windows root-relative handle backend now
exists, but Windows readiness remains fail-closed until the physical release
matrix verifies it on a real Windows x86-64 host.

Focused correctness evidence is in
`tests/semantics/pb_mcp_interop_contract_test.sapp` and
`tests/semantics/pb_mcp_protocol_test.sapp`. Performance evidence is in
`bench/results/2026-08-14-mcp-interop/REPORT.md`.
