# PBLang-native read-only Git hardening

Date: 2026-08-12

This slice replaces the command-string `exec()` implementation in
`src/git_tools.sapp` with a PBLang-only, argv-encoded process boundary. No Rust
source was added or modified. The Rust pb-mcp-server remained a read-only
behavior reference.

## Correctness and security changes

- The Git executable and repository cwd are held by descriptors before launch.
- The child receives an empty environment, so `GIT_EXTERNAL_DIFF`, `GIT_PAGER`,
  `GIT_CONFIG_*`, aliases and executable search variables cannot redirect it.
- A second low-level policy validates the entire argv grammar. It rejects
  write-capable forms such as `branch <name>`, `stash push`, `worktree add` and
  `diff --output`, even if a future internal caller bypasses high-level tools.
- Optional locks, pagers, hooks, fsmonitor, untracked cache, textconv and
  external diff helpers are disabled. Every process has bounded split output,
  timeout and verified process-group termination.
- Remote inventory returns names only; URLs and embedded credentials are not
  exposed.
- Rust-compatible `directory/path`, `style/action`, `commit_a/commit_b`, log
  filters and three GitKraken aliases are supported while older PBLang aliases
  remain accepted through mutually-exclusive strict schemas.
- `git_diff_snippets` now has a local bounded substring-window extractor. This
  removed an unnecessary `codebase_tools -> text_tools` dependency.

The canonical 556-tool registry moved from 116 complete, 133 plan-only, 7
blocked and 300 missing entries to **139 complete, 133 plan-only, 21 blocked
and 263 missing**. The 23 complete additions are local read-only Git routes.
Fifteen mutating/network Git and GitKraken operations are now explicitly
blocked instead of relying on route-level planning behavior.

## Verification

- PBLang checker: 0 errors and 0 warnings for the executor, Git module,
  functional registry, fixture and benchmark.
- `pb_mcp_git_readonly_test`: passed. The fixture executes all 23 registered
  routes and tests poisoned parent Git variables, shell metacharacters,
  option-like refs, conflicting selectors and four direct write-policy attacks.
- `pb_mcp_functional_registry_test`: passed.
- `pb_mcp_port_test`: passed, including existing history/review/router behavior.
- Strict entry scans for `git_tools.sapp` and `terminal_tools.sapp`: 0 findings.
- Dependency graph: complete, 9 modules, 0 pattern or taint findings, 0
  unresolved imports. The graph was reduced from 14 modules and 228,067 bytes
  to 9 modules and 162,053 bytes after removing the unnecessary dependency.

The dependency-wide analyzer remains conservatively failed because its linked
whole-program pass reached the global 200,002 AST-step bound in low-level
`linux_dirfs`/native-codegen dependencies. Per-module semantic analysis is
complete for the Git and terminal modules and found nothing; this is not a
claim of exhaustive whole-program proof.

## Benchmark

Ten warm samples per operation on Linux `7.0.0-28-generic`, x86-64,
11th Gen Intel Core i7-1195G7 (4 cores/8 threads), Git 2.55.0. PBLang binary
SHA-256: `3f5c6d8847a750803f6a053087f5904c3358b114207dcc8169c6a1fc2512348e`.

| Operation | Median | p95 | CV | Stability |
|---|---:|---:|---:|---|
| `git status` | 60.260 ms | 66.774 ms | 6.55% | stable |
| `git log -n 10` | 15.880 ms | 17.709 ms | 5.77% | stable |
| `git diff -- README.md` | 15.961 ms | 16.459 ms | 2.46% | excellent |

`git status` is slower because it scans the current dirty working tree and its
untracked files. These values include descriptor setup, generated process
supervisor, Git execution, bounded output collection and cleanup. They are not
cold-start, clean-repository, remote-network or cross-platform measurements.

## Reproduction

```sh
../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_git_readonly_test.sapp --allow-all
../pblang/target/release/pblang run \
  tests/semantics/pb_mcp_functional_registry_test.sapp --allow-all
../pblang/target/release/pblang run \
  bench/git_readonly_stages.sapp --allow-all
```

## Remaining scope

This slice does not enable commit, branch creation, checkout, stash mutation,
worktree mutation, fetch, pull or push. Those require a separate transactional
write policy, operator approval, pre/post-state verification, rollback design
and network trust controls. Git execution currently depends on the Linux
x86-64 descriptor/process backend; other operating systems remain fail-closed
until equivalent PBLang-native handle backends exist.
