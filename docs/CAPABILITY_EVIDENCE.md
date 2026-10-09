## Named column projection and simultaneous rename

Offline0.23.0 adds `data_table_project_columns`: exact header-name selection, caller-ordered columns and simultaneous renaming with ambiguity/collision rejection. The bounded profile now exposes81 tools; all80 previous descriptors remain unchanged. Output byte limits include renamed headers, and caller text remains private (`safe_to_log:false`). See [the contract](TABLE_COLUMNS.md). Earlier versioned sections below retain historical evidence.

## Typed table ordering and exact integer groups

Offline0.22.0 adds `data_table_sort_rows` and `data_table_group_integer_stats`, bringing the bounded offline profile to80 tools. Existing78 descriptors are unchanged. Explicit multi-key stable sorting and composite-key integer count/sum/min/max preserve literal caller data; numeric cells use strict signed integers up to1e9. See [the full contract](TABLE_ORDER.md) for limits, privacy, examples and verification boundaries.

# Capability evidence, not a single tool total

Cycle25 source basis: `52f26aae31f978d6ca0dce6b04ed50f176aab13d` (2026-10-09).
Two executable PBLang composite-key grouping tools reuse existing shared Sheet admission. These
surfaces are separate; they are not a total of proven working capabilities.

| Scope | Observed count/status | Evidence and limits |
|---|---|---|
| Generated reference catalogue | 556 | Existing generated names unchanged |
| Full catalogue | 721 | Fresh runtime inventory; two distinct entries |
| Declared implementation names | 730 | Historical native_handler_count field is a name union, not callback/execution count |
| Router callbacks | 73 | Shared grouping callback serves two names |
| Public full-MCP discovery | 431 | Fresh source inventory, complete pagination |
| Synthetic authenticated discovery | 757 | Catalog-auditor fixture; no deployed identity acceptance |
| Installed offline baseline0.20.0 | 76 descriptors /81 payloads | Owner changes no installed package or config |
| Qualified workspace candidate0.21.0 | 78 descriptors /82 payloads | Previous76 descriptors identical; source-hidden execution |
| New table tools | 114 real guarded calls | 42positive/72negative, independent tuple-key oracle |
| Full-MCP table routes | 114 real stdio calls | 42positive/72negative plus native route parity/privacy/policy checks |
| Prior table tools | 82 regression calls | Source-hidden literal quality/row selection, previous76 descriptor parity |
| Prior comparison tools | 142 regression calls | No whole-profile replay claim |
| All working/end-to-end PBLang tools | Unknown | Whole-catalogue adapter/runtime matrix not performed; no1000+ completion claim |

Workspace candidate manifest: `afb7edf9094416866b4393db31836d8f6f241f2239f3599e4318ede6bc3e0aea`.
Contracts: [TABLE_GROUPS.md](TABLE_GROUPS.md). Production adapter and table
computation are PBLang; existing Python transport/build/test boundaries remain.
The new family adds exact selected-column duplicate coordinates and complete key counts,
not the CSV parsing/type inference of `data_csv_analyze` or first-line header labels.
Duplicate coordinates and returned keys are private (`safe_to_log:false`).

The guarded candidate command is also tested using both clients' launcher shape;
workspace qualification is separate from root staging, activation and open-client
refresh. No hardware-efficiency, physical deletion, universal containment or
all-platform claim follows from these bounded tests. Aliases and plan-only tools
remain distinct; a per-ID execution/adapter evidence generator remains future work.
