# Checked source diagnostics

`pblang_source_diagnostics`, `vscode_get_diagnostics`, `zed_get_diagnostics`
and the JetBrains `inspect` adapter now use PBLang's
`stdlib:diagnostics.sapp.diagnose_checked`. They reuse the parsed AST for smart
diagnostics and gradual type checking. No inspected source is executed.

The existing response format and engine identifier are preserved. The additive
`type_checked` field tells whether the type pass ran. Parser or unresolved-name
errors skip that pass; warnings do not. Comment-only and empty programs are
rejected. Type diagnostics preserve their code, message and available location.

`ok` indicates a completed tool call. `analysis_ok` is the source-check verdict.
Severity filters and `max_diagnostics` only affect displayed results, never the
verdict or aggregate counts. Clients must not infer success from an empty
filtered diagnostics array. Returned counts can therefore exceed displayed
items. This corrects earlier false success for known incompatible types and
wrong argument counts; consumers that relied on lint-only acceptance must adapt.

File confinement, descriptor-based reads, source limits, refusal to analyze a
truncated snapshot, output caps and capability checks remain in place. This
change adds no network, editor launch, write or desktop-control permission.
Diagnostics are returned to the existing caller; this code adds no persistence.

The checker remains gradual: imported or dynamic values may be unknown, and
foreign declarations do not supply verified type signatures. This is not whole
program validation or proof of safe execution. Source size limits are not a
hard analysis CPU/heap bound. Runtime isolation and aggregate analysis resource
budgets remain broader work.

The PBLang dependency must include `diagnose_checked`; update compatible source
dependencies together. Direct tool and editor-adapter contract tests exercise
this integration on the retained Linux runtime. They do not establish a new
installed Codex tool, desktop release, Windows/macOS behavior or Live View gain.

Regression: `tests/semantics/pb_mcp_checked_diagnostics_test.sapp`.

## Validation and measured cost (2026-09-25)

Three retained-Linux suites passed: checked diagnostics, IDE quality contracts
and IDE integration contracts. The new regression checks type/arity rejection,
warning-only filters, capped output, malformed and empty input, nonexecution,
unchanged source, project confinement and rejection of truncated input. The
existing integration suite also exercises the JetBrains inspect route.

For 30 direct tool calls over the same synthetic 400-element-list source,
including startup, one warmup and seven alternating measured samples:

| Metric | Previous smart-lint-only tool | Checked tool |
| --- | --- | --- |
| Median process CPU | 2.40 s | 2.56 s |
| Median peak RSS | 44648 KiB | 44732 KiB |
| Observed CPU p95 | 2.93 s | 2.99 s |

The additional checking cost about 6.7% CPU here; RAM remained close. This is a
correctness improvement, not a measured MCP speedup. With seven samples, this
p95 is the observed maximum, not a reliable latency bound. These are direct
source-tool measurements, not end-to-end MCP transport or installed-app tests.
