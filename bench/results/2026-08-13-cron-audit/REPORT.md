# Cron Audit Correctness And Performance

Date: 2026-08-13

## Implemented slice

`protect_cron_audit` is now a complete private PBLang-native Linux audit tool.
It covers the current user's crontab, `/etc/crontab`, `/etc/cron.d`, and the
standard hourly, daily, weekly, and monthly directories.

System files and directories are resolved through component-by-component held
descriptors. Final symlinks are not followed, reads are prefix- and aggregate-
bounded, and world-writable file or directory modes are reported. The current
user crontab uses a held executable, literal `-l`, no shell or inherited
environment, bounded output/runtime/memory, and verified process-group cleanup.

Findings return only source, line, normalized reason identifiers, and mode
evidence. Cron commands, environment assignments, raw subprocess output, and
secret material are not returned. Pattern findings are explicitly heuristic
and set `compromise_confirmed=false`.

## Verification

- User, system, and periodic-script parser contracts: pass.
- Secret/command/environment redaction: pass.
- Entry/finding truncation and malformed-input contracts: pass.
- Default-deny capability contract: pass.
- Live seven-source host lane: pass in 8.02 s, 61,348 KiB peak RSS.
- No Rust source was added.

Systemd timers are intentionally reported as outside the cron tool's scope;
they require a separate held `systemctl`/unit-file adapter rather than being
silently conflated with cron completeness.

## Benchmark

Fixture: 1,000 deterministic user-crontab entries with ten expected redacted
download-to-shell findings. One warm-up and seven measured in-process samples.

| Metric | Result |
|---|---:|
| Median | 8.529 ms |
| p95 | 9.921 ms |
| Minimum | 8.005 ms |
| Maximum | 9.984 ms |
| CV | 8.20% |
| Outliers | 0 |

This is a parser/policy regression baseline. It excludes cold PBLang imports,
filesystem I/O, and the external `crontab` process.

## Reproduce

```sh
../pblang/target/release/pblang bench/cron_audit_parser_bench.sapp

PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 PB_MCP_CRON_LIVE=1 \
  ../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_cron_audit_contract_test.sapp --allow-all
```
