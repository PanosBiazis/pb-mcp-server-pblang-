# Quarantine Correctness, Security, And Performance

Date: 2026-08-13

## Implemented slice

The legacy `protect_quarantine_file` route is now a complete PBLang-native
quarantine lifecycle, extended with three new native tools:

- `protect_quarantine_file`
- `protect_quarantine_list`
- `protect_quarantine_restore`
- `protect_quarantine_delete`

The implementation replaces the Rust reference's check-then-rename and
unverified copy-delete fallback. PBLang now emits a sealed static Linux x86-64
ELF which performs `renameat2(RENAME_NOREPLACE)` over inherited, already-held
parent directory descriptors. Destination collision cannot replace an existing
entry. Quarantine metadata records the original path, object path, byte size,
timestamp, and SHA-256. Failed bounded validation or metadata publication
attempts an atomic no-replace rollback. Restore requires `confirm=true`; final
deletion requires the exact `DELETE:<id>` confirmation and a separate
`PB_PROTECT_DELETE_ENABLE` capability.

## Filesystem boundary

The measured workspace is on exFAT with `fmask=0022,dmask=0022`. It cannot
persist or verify Unix `0600/0700` modes. Descriptor confinement, no-follow
component resolution, atomic namespace movement and no-replace behavior remain
active, but confidentiality is honestly reported as
`filesystem-mount-policy`. On a Unix-mode filesystem it is reported as
`unix-owner-only` only after the postcondition is verified.

## Verification

- PBLang `linux_dirfs` semantic contract: pass.
- Quarantine default-deny contract: pass.
- Full quarantine/list/restore/delete contract: pass in 7.61 s, 60,064 KiB
  peak RSS.
- Failure cases covered: destination collision, bounded-size rollback,
  symlink refusal/rollback, missing capabilities, unknown arguments, false
  restore confirmation, wrong delete confirmation, and metadata integrity.
- No Rust source was added.

## Benchmark

Fixture: one deterministic small binary payload, one warm-up, seven measured
full quarantine-and-restore cycles. Each sample includes two generated syscall
helpers, SHA-256, record publication/validation, and exact restored-content
verification.

| Metric | Result |
|---|---:|
| Median | 7.469 ms |
| p95 | 8.233 ms |
| Minimum | 7.096 ms |
| Maximum | 8.509 ms |
| CV | 5.61% |
| Outliers | 1 |

The benchmark harness marks the final sample set stable. Caching the verified
host-architecture probe, publishing metadata through a complete atomic-new
stage, and retaining the same held parent descriptor through stage publication
reduced median latency by 7.02% from the initial 8.033 ms measurement.
These values remain a regression baseline, not a cross-language claim.

## Reproduce

```sh
PB_NETWORK_PROFILE=local PB_PROTECT_WRITE_ENABLE=1 \
  PB_PROTECT_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run \
  bench/quarantine_contract_bench.sapp --allow-all
```
