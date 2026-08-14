# Unified Search Tools Correctness And Performance

Date: 2026-08-13

## Implemented slice

Eight Rust-catalog tools now use one PBLang-native implementation:
`list_files`, `find_files`, `find_files_by_name`, `grep_code`,
`extract_snippets`, `extract_snippets_from_file`, `grep_snippets`, and
`json_validate_file`.

Filesystem operations hold one Linux project-root descriptor and refuse
symlinks and special files. Traversal, file bytes, total bytes, matches,
snippet context, output characters, and parse inputs have explicit bounds.
Private, VCS, secret-shaped, and optionally common generated paths are skipped
before content reads. JSON validation returns only structural metadata, never
the parsed values.

## Verification

- Unified search contract and public MCP dispatch: pass.
- Functional registry contract: pass.
- Catalog quality contract: pass.
- Rust/PBLang parity manifest contract: pass.
- Registry status: 308 complete, 107 missing, 21 blocked, 120 plan-only.
- No Rust source was added.

The test host filesystem did not support creation of the external symlink
fixture. Symlink refusal is covered by the shared `linux_dirfs` contract and
the search test exercises it when the fixture can be created.

Concurrent verification also exposed that the retained bootstrap
`pblang --lock` writer can briefly expose a truncated lockfile. Verification
was switched to serial lock generation followed by the PBLang-native
`pblock.sapp` atomic publication, which produced the final relative lockfile.
The direct bootstrap writer itself remains a separate migration blocker and
must not be invoked concurrently.

## Benchmark

Fixture: 1,000 deterministic in-memory lines, ten regular-expression matches,
one warm-up, and nine in-process samples. Each sample extracts one line of
context around every match and verifies exact results.

| Metric | Result |
|---|---:|
| Median | 10.835 ms |
| p95 | 11.299 ms |
| Minimum | 10.734 ms |
| Maximum | 11.515 ms |
| CV | 2.02% |
| Outliers | 1 |

This isolates warm regex/snippet construction. It does not measure filesystem
traversal, cold PBLang import, page cache effects, or compare unlike tools in
other languages.

## Reproduce

```sh
PB_NETWORK_PROFILE=local PB_CODEBASE_READ_ENABLE=1 \
  ../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_search_tools_contract_test.sapp --allow-all

../pblang/target/release/pblang run bench/search_tools_bench.sapp --allow-all
```
