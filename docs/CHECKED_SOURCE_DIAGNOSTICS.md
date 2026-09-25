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

## Dependency reduction follow-up (2026-09-25)

PBLang diagnostics now use the source-only parse/type facade instead of loading
the full execution frontend. The IDE tools keep the same API and checks; no
result cache, permission change or source execution was introduced. Upgrade
the PBLang dependency to receive the change.

With the same 30-call workload, one warmup and seven alternating samples, CPU
was 2.50 -> 2.23 s and peak RSS 44860 -> 41876 KiB (about 11% and 7% less).
Observed CPU p95 was 2.99 -> 2.34 s. A separate paired comparison against the
earlier lint-only tool measured 2.44 -> 2.24 s CPU and 44808 -> 41828 KiB RSS,
covering the earlier 6.7% cost in this workload while retaining type checks.
These are whole-process direct-tool measurements including module loading, not
a guarantee for all inputs or long-lived MCP services. Seven-sample p95 is the
observed maximum. Absolute historical timings are not directly comparable.

The installed desktop bundle's inventory lacks these analysis/IDE modules.
It was not replaced; there is no demonstrated Live View benefit from this work.
