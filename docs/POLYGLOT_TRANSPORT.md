# PBLang polyglot transport

Every source in `transport/` is now a PBLang `.sapp` file: fourteen reviewed
`@python` boundaries and one `@c` GTK ABI boundary. The shared stdio,
documentation and desktop modules join the six browser modules migrated earlier.
Product dispatch, tool semantics, permissions, normalization and PNG validation
continue to be implemented in PBLang.

## Build contract

`src/transport_polyglot.sapp` uses the existing PBLang
`stdlib:polyglot_build.sapp` extractor. It accepts only these fixed profiles:

| Profile | Boundaries | Emitted language |
| --- | ---: | --- |
| `offline` | 1 | Python |
| `documentation` | 4 | Python |
| `browser` | 8 | Python |
| `desktop` | 4 | Python |
| `desktop_abi` | 1 | C |

Shared boundaries appear in more than one profile. The source map must contain
exactly the expected names. Each source must contain exactly one block of the
expected language and fit the 262,144-byte reviewed-source budget. That budget
is specific to these build inputs; it is not a PBLang program-size limit.
The host builder also refuses source symlinks and non-files.

Extraction runs in a temporary PBLang package with effect capabilities denied
and imports enabled. It returns code as data and does not execute the foreign
blocks. The four release builders emit Python artifacts into their new release
directories. The desktop builder compiles the extracted C in its temporary
build directory with the existing compiler flags. Frozen release inventories,
hash verification and PBLang-published portable locks remain in force.

These are build-time polyglot boundaries, not a rewrite of Python/C in pure
PBLang. Installed `.py` files and the GTK shared library are generated runtime
artifacts. Python and the platform ABI are still required. The finite
`polyglot.run_block` capture interface does not replace a persistent MCP pipe.
The underlying block extractor has not been generalized in this change;
byte-for-byte round trips are established for these reviewed source files.

## Verification, 2026-09-18

- Seven of the nine newly migrated bodies extract byte-for-byte to their former
  Python/C contents. Two Python bodies have comment-only wording adjustments:
  the retained native PBLang masker mistakes apostrophes in Python comments for
  string delimiters. Independent Python AST comparisons confirm unchanged
  executable syntax. A regression test now runs native lint on every boundary.
- 110 transport/packaging tests passed, including real PBLang extraction,
  inert-source fixtures, malformed-block/profile/path refusals, generated Python
  syntax checks and C syntax checks with warnings treated as errors. Sixteen
  PBLang files passed lint with unused-export/style warnings.
- Four complete releases were built. Before the two comment adjustments, the
  browser, documentation and desktop manifests matched their installed versions
  exactly, including the compiled GTK shared library. The final packages differ
  only in those comments, with unchanged Python ASTs. The C library remains
  byte-identical. File counts are unchanged; source comments slightly alter size.
- The newly built offline package has 11 payload files. Its
  installed predecessor had an older shared stdio guard; the only payload
  difference is that pre-existing guard update plus a comment adjustment.
  The four current packages were installed in Codex while preserving other
  settings and previous packages as rollback. The exact configured command passed
  initialization, eight-tool enumeration, numerical calls, malformed-input
  recovery and clean shutdown. It requires no OpenAI API key.
- Offline verification passed three PBLang suites, 25 independent generated
  source-graph comparisons, actual MCP calls and a filesystem-denial positive
  control. The Graphify interoperability check consumed an explicit PBLang
  source graph; Graphify's own source scanner still does not parse `.sapp`.
- Live documentation verification passed twelve requests, including five fixed
  official sources and continuation, with six HTTPS GETs. No provider account
  or deployment service was connected.
- Ten real isolated-browser tests passed, including screenshots, invalid-input
  recovery, cancellation, deadlines and process/connection termination.
- The frozen desktop launcher passed the private authenticated Xvfb tests,
  including disconnect and termination cleanup. Personal desktop control was
  not exercised. The package remained unchanged after execution.

This migration adds no runtime parsing step: runtime artifacts are generated
at build time. Identical executable syntax supports preserved behavior for these boundaries,
not a general speedup or zero-overhead claim. New benchmark
comparisons were not needed for source relocation; prior documented screenshot
costs still apply. Cross-platform runtime parity is not established by Linux
tests.

## Remaining work

The eighteen build/provisioning/verification helpers have since moved to
PBLang polyglot sources with a tested bootstrap and exporter; see
[maintenance preparation](POLYGLOT_MAINTENANCE.md). The fourteen test modules now also use [PBLang polyglot extraction](POLYGLOT_TESTS.md).

Live browser navigation/actions, provider-account adapters, desktop enrollment
and actual-client acceptance, broader native/platform testing and other PB-MCP
roadmap items also remain open. ChatGPT connectivity is deferred in favor of
the local Codex setup. No EnterpriseOrg server or protected reference project was
used or changed by this migration.

The separate [service metadata profile](SERVICE_METADATA.md) adds reviewed
`services_https`, `services_guard` and `services_child` polyglot boundaries.
