# Bounded system probe benchmark

Date: 2026-08-12

The PBLang system adapter no longer builds shell command strings. Every probe
uses a held executable descriptor, literal argv, a held cwd, private process
group, timeout and bounded split output through `stdlib:linux_process.sapp`.

## Results

Ten warm samples were measured for each live trusted probe.

| Probe | Median | p95 | CV |
|---|---:|---:|---:|
| disk usage | 9.803 ms | 10.649 ms | 5.64% |
| process metadata | 21.674 ms | 22.853 ms | 2.77% |
| hardware composite | 31.596 ms | 34.875 ms | 6.30% |

The hardware composite intentionally launches `uname`, `lscpu` and `free`
independently. Process metadata omits full argv and environment values. These
are on-demand diagnostics, not request hot-path operations; no host snapshot is
silently cached.

## Security boundary

- Public profile and missing enable/allowlist state fail closed.
- No shell parser is used.
- `system_process_list`, `system_disk_usage`, `sys_hardware_info`,
  `system_env_get`, `system_network_interfaces`, and `sys_cron_list` have
  complete-private registry status and focused evidence.
- Environment lookup redacts sensitive names and value shapes without exposing
  secret lengths. Network inventory drops IP/MAC/raw output. Cron inventory
  drops command text, comments and environment assignments.
- Docker, journal and Kubernetes tools remain blocked from MCP discovery
  pending secret-aware structured log filtering.

At the end of this historical system-probe slice, the 556-tool functional
registry reported 116 complete, 133 plan-only, 7 blocked and 300 missing
entries. The later Git slice supersedes these aggregate counts. Cached classification remains
0.000732 ms median; argument validation is 0.008057 ms median and the first MCP
tools page is 0.252930 ms median.

## Reproduction

```sh
PB_TERMINAL_ENABLE=1 PB_TERMINAL_ALLOW=ps,df,uname,lscpu,free \
  ../pblang/target/release/pblang run bench/system_probe_stages.sapp --allow-all
../pblang/target/release/pblang test tests/semantics --filter pb_mcp_system_contract --allow-all --quiet --jobs 1
```
