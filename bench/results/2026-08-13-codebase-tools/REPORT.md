# Codebase Tool Correctness And Performance

Date: 2026-08-13

## Implemented slice

Eight Rust-reference routes are now complete PBLang tools:

- `codebase_path_list`
- `codebase_largest_files`
- `codebase_duplicate_basenames`
- `codebase_index`
- `codebase_word_index`
- `codebase_cargo_dependency_names`
- `codebase_shallow_hash`
- `codebase_manifest_write`

The shared inventory includes binary files, resolves all entries through the
descriptor-confined security layer, excludes private/VCS/dependency/cache/build
paths, orders paths deterministically, bounds depth and entry counts, and starts
no per-entry subprocesses. Reads require `PB_CODEBASE_READ_ENABLE=1` in a
trusted profile. Manifest publication additionally requires
`PB_CODE_INDEX_WRITE_ENABLE=1`.

The shallow fingerprint format is `pb_mcp.codebase.shallow-hash.v3`. It hashes
one domain-separated, length-prefixed byte stream containing each sorted path,
source size, inspected prefix length, and raw prefix bytes. It is explicitly a
drift fingerprint, not a whole-file integrity guarantee.

## Verification

- Typecheck: pass.
- Dedicated codebase contract: pass.
- Functional registry: pass.
- Parity manifest: `293 complete`, `263 remaining` of 556 tools.
- Bounded entry-source `pbsecure`: zero heuristic findings in
  `src/codebase_tools.sapp`. This is not a dependency-wide audit.

The contract covers binary inclusion, private path exclusion, safe refusal of
available special/symlink fixtures, deterministic ordering, truncation,
descriptor size ranking, duplicate names, text-only symbol/token processing,
native TOML parsing, binary-safe SHA-256, atomic self-excluding manifest output,
strict arguments, capabilities, and public MCP denial.

## Benchmark

Fixture: 120 deterministic `.sapp` files across six directories, seven measured
warm samples after one warm-up.

| Operation | Median | p95 | CV |
|---|---:|---:|---:|
| Descriptor inventory | 14.276 ms | 15.442 ms | 3.70% |
| Extension/byte summary | 14.954 ms | 15.731 ms | 2.97% |
| Binary prefix SHA-256 | 213.525 ms | 214.392 ms | 0.45% |

The original two-level hash design measured `356.273 ms` median for the same
fingerprint fixture. The single domain-separated aggregate pass reduced it to
`213.525 ms`, a `40.06%` reduction, while preserving binary safety and removing
separator ambiguity.

The remaining fingerprint cost is the pure-PBLang SHA-256 over approximately
the combined sampled payload. A future binary SHA-256 runtime intrinsic could
reduce this further, but this slice did not weaken correctness or add foreign
source code.

## Reproduce

```sh
PB_NETWORK_PROFILE=local PB_CODEBASE_READ_ENABLE=1 \
  ../pblang/target/release/pblang run \
  bench/codebase_contract_bench.sapp --allow-all
```
