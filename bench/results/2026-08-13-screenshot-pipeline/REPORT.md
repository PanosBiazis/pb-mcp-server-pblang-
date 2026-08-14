# PBLang Screenshot Pipeline

Date: 2026-08-13

## Scope

This slice replaces all ten screenshot argv-only plans with real PBLang behavior.
Image comparison, pixel inspection, annotation rendering, PNG validation and atomic
publication are native PBLang. Host capture, display inventory, named-window lookup,
OCR and recording use fixed descriptor-held executables with literal argv, minimal
explicit display environment, process-group deadlines, memory ceilings and bounded
byte streams. No caller path is passed to those subprocesses.

Automated tests do not capture the operator's real screen. Live verification requires
the explicit `PB_MCP_SCREENSHOT_LIVE=1` opt-in and a trusted local profile.

## Verification

- `pb_mcp_screenshot_contract_test`: pass.
- Focused release matrix: 1/1 passed in 5,373.758 ms.
- Peak focused worker group RSS: 88,216 KiB.
- Canonical parity: 504 complete, 52 plan-only, 0 blocked, 0 missing.
- PBLang runtime process/environment tests: pass.

## Deterministic benchmark

Fixture: 64x64 RGBA, 9 measured samples after warm-up, 5 operations per sample.

| Operation | Median | P95 |
|---|---:|---:|
| Native RGBA compare | 27.333 ms/op | 27.710 ms/op |
| Native annotation render | 89.082 ms/op | 90.658 ms/op |

The annotation path is correctness-complete but not performance-complete. Its current
cost is a measured optimization target; no speed claim is made. Capture backend latency
is deliberately excluded because it depends on the compositor, display size and host.

## Remaining boundary

The current fixed host adapter is Linux x86-64. Other platforms remain fail-closed in
the functional classifier until equivalent descriptor/handle-held process, capture and
atomic-file backends have dedicated runtime evidence.
