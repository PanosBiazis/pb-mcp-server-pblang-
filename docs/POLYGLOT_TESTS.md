# Transport tests through PBLang polyglot

The fourteen transport test modules now reside in `.sapp` sources containing
reviewable Python polyglot blocks. The tests keep their assertions, fixtures and
OS-boundary checks. They are executed as generated Python artifacts by the
existing unittest runtime, not claimed as a pure PBLang test implementation.
Follow [maintenance preparation](POLYGLOT_MAINTENANCE.md) and use `--test` for a
fresh export and complete run, or `--run-tests` for an existing exported snapshot.

## Extraction and execution are separate

`maintenance/test_catalog.sapp` fixes the fourteen source names. The bootstrap
reads bounded regular files without following a final symlink, copies each
source into its private temporary package, and adds a PBLang metadata wrapper.
The wrapper reads the retained VM's `__polyglot_blocks` metadata under denial of
every effect capability, including imports. It does not run a Python block.
The retained native linter does not recognize that VM-injected global, so only
the temporary metadata wrapper accesses it; the committed test sources remain
ordinary lintable polyglot declarations.

This extraction route uses the native PBLang polyglot parser because the older
line-based self-hosted extractor counts braces inside Python fixture strings.
The test corpus deliberately contains incomplete JSON and polyglot examples.
Those fixtures must be preserved rather than rewritten to make extraction pass.
Python AST/syntax checks independently verify the generated bodies.

Each metadata worker has a 512 MiB virtual-address ceiling, ten CPU seconds,
fifteen seconds wall time, 64 descriptors and disabled core dumps. The runtime
could not start its worker thread under a tested 256 MiB virtual-address ceiling;
512 MiB matches the existing offline worker profile. This is a maintenance
worker budget, not a PBLang program-size or physical-RAM reservation policy.

`--tests` exports the test snapshot without running it. The test artifact
manifest records hashes and the fully qualified test method identifiers found
in the source AST. Its `tests_executed: false` describes preparation; it is not
a report of subsequent test runs. The existing eighteen-member helper manifest
is unchanged. Test files live in a separate private `tests` directory.

## Complete discovery is required

Before importing test code, the checked runner requires the exact listed file
inventory, regular bounded files, matching digests and a private unlinked test
directory. An additional Python module or subdirectory is rejected before
discovery. This avoids importing unlisted code just to find out afterward that
the discovery result was wrong.

The test interpreter runs in Python isolated mode with an explicit minimal
environment. It compares the discovered test identifiers with the source-derived
manifest and refuses empty or mismatched discovery before executing test methods.
It propagates test failures as command failures. Hashes are local artifact
integrity checks, not publisher authentication against a malicious owning user.
The source checkout remains trusted maintainer input.

Python discovery directly against the `.sapp` source directory is not supported
and may report zero tests. Canonical full-suite commands now use the checked
runner. Focused development runs may use unittest against the generated `tests`
directory, but they are not evidence that the complete suite passed.

## Verification, 2026-09-18

- The checked pipeline exported fourteen modules and discovered exactly the
  112 source-declared tests. All 112 passed, including the real frozen-package
  builders and subprocess/transport refusal and lifecycle checks.
- Thirteen module ASTs remain unchanged except source-root lookup. The
  fourteenth retains its tests and adds unlisted-artifact refusal coverage to
  an existing test. Comments were adjusted for native parser compatibility.
- Thirty-eight helper, maintenance and test PBLang sources passed lint. Native extraction of every
  reviewed block and independent Python syntax checks passed.
- Changing the declared discovery set caused a failure before test methods ran;
  an empty declaration was refused. An unlisted module was refused before any
  interpreter launch. Existing helper and test artifact manifests remained
  identical after adapting the metadata wrapper.
- The fixed release payloads and installed Codex profiles were not changed.
  These are Linux test-harness results, not new acceptance evidence for every
  operating system or completion of the broader PB-MCP roadmap.

Transport implementations, maintenance helpers and these test modules now use
PBLang/polyglot source ownership. `tests/fixtures/imports_sample.py` and
`tests/fixtures/outline_sample.py` remain passive Python input samples for the
language-analysis tools; they are not imported or executed as product code by
this pipeline. No EnterpriseOrg server or protected reference project was used.
