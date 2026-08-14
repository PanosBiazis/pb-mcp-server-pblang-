# Portable computer-use tools benchmark

Date: 2026-08-14

## Scope

This slice adds 20 PBLang-native computer-use contracts for multi-display and
region geometry, click/move/drag/scroll/type/shortcut validation, wait and UI
query policy, snapshot/screenshot budgets, frame pacing, action batches,
permission intersection, sensitive-action admission, and least-capability tool
packs.

They are deterministic operations and do not actuate input, capture content,
inspect an accessibility tree, launch a process, or call a network service.
Actual host effects remain behind separate verified platform backends and human
approval.

## Inventory

- generated Rust-reference tools: 556
- unified native PBLang catalog: 635
- routed native handlers: 644
- public discovery: 363 unique tools
- authenticated user/organization discovery: 670 unique tools

These values were recomputed with `tools/catalog_inventory.sapp` using complete
paginated discovery, not copied from documentation constants.

## Correctness

Focused release matrix:

- 5/5 passed
- duration: 134,179.966 ms
- peak process-group RSS: 187,508 KiB
- report: `release/PB-MCP-semantic-matrix-focused.json`

The matrix covers the 20-tool contract, MCP pagination/discovery, catalog
quality, the full PBLang port regression test, and the existing desktop/device
contract. Negative tests cover out-of-bounds clicks, control characters,
empty UI queries, duplicate normalized shortcuts, multiple primary displays,
unknown arguments, grant broadening, and missing explicit consent.

## Performance

Command:

```sh
../pblang/target/release/pblang run bench/computer_use_tools_bench.sapp --allow-all
```

The benchmark uses 50 warm samples, 100 iterations per sample, and five calls
per iteration. The mix includes rectangle intersection, a 20-point drag path,
permission intersection, frame pacing, and action-batch validation.

- median: 0.026740 ms/call
- p95: 0.029690 ms/call
- external processes: none
- host effects: none

This benchmark measures only the deterministic contract layer. It is not a
measurement of screenshot, accessibility, input-actuation, or remote transport
latency.
