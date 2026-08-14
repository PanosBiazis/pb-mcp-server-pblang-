# SSH Key Audit Correctness And Performance

Date: 2026-08-13

## Implemented slice

`protect_ssh_key_audit` is now a complete private PBLang-native audit for the
current Linux user's `HOME/.ssh`. The boundary is deliberately fixed to the
current home directory; arbitrary paths and other-user requests fail closed.

The implementation holds every path component and final file with no-follow
descriptors, checks `.ssh`, authorized-key, and conventional private-key file
permissions, and refuses symlinked key files or directories. Authorized key
entries support OpenSSH options, validate base64 and the embedded wire key type,
calculate SHA-256 public-key fingerprints, detect duplicates and deprecated DSA,
and derive RSA strength from the actual wire mpint modulus.

No private key file is read. Results never return public-key material, comments,
raw authorized-key lines, or the home path.

## Verification

- OpenSSH wire framing, exact 1,024-bit RSA modulus, options, duplicate, DSA,
  malformed entry, and type/blob mismatch contracts: pass.
- Key/comment/raw-line redaction: pass.
- Isolated `/tmp` HOME with a real weak private-key mode: pass.
- Real symlinked `HOME/.ssh` fail-closed lane: pass.
- Default-deny capability and exact registry/catalog contracts: pass.
- The real operator `~/.ssh` was not read.
- No Rust source was added.

## Optimization benchmark

Fixture: 500 deterministic duplicate Ed25519 public-key entries, one warm-up,
seven measured parser samples. The baseline decoded and hashed every duplicate.
The optimized implementation retains only validated public metadata in a
bounded per-call cache and hashes each distinct key once.

| Metric | Before | After |
|---|---:|---:|
| Median | 417.621 ms | 11.365 ms |
| p95 | 420.027 ms | 11.471 ms |
| CV | 0.63% | 0.80% |
| Outliers | 0 | 0 |

Median latency decreased by approximately 36.75x (97.28%). This is a warm
PBLang parser/SHA-256 regression benchmark, not a filesystem benchmark.

## Reproduce

```sh
../pblang/target/release/pblang bench/ssh_key_audit_parser_bench.sapp

PB_NETWORK_PROFILE=local PB_PROTECT_INSPECT_ENABLE=1 \
  ../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_ssh_key_audit_contract_test.sapp --allow-all
```
