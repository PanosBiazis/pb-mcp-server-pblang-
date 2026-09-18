# PBLang maintenance helpers

The [retained implementation migration](IMPLEMENTATION_MIGRATION.md) records the
explicit PBLang enable/disable/selection seam and the current dependency inventory.
Existing helpers below remain polyglot; their replacements are not yet complete.

All eighteen former Python helpers under `tools/` now live in `.sapp` files as
reviewable `@python` blocks. Builders, verifiers, fixture generators and
benchmarks are emitted as Python artifacts before use. They retain Python OS
boundaries; they are not claimed to be pure PBLang implementations.

## Prepare and use

Run these commands from the PB-MCP source checkout on the verified Linux host.
The initial entry is the retained PBLang `build-polyglot` command. It extracts
the small bootstrap block and syntax-compiles it without running it. The next
explicit command runs that generated bootstrap, which assembles a private
temporary PBLang package and invokes the PBLang exporter.

```sh
PB_BOOTSTRAP_DIR=$(mktemp -d)
export PB_MCP_MAINTENANCE_DIR="$PB_BOOTSTRAP_DIR/helpers"
env -i PATH=/usr/bin:/bin ../pblang/target/release/pblang build-polyglot maintenance/bootstrap.sapp --out-dir "$PB_BOOTSTRAP_DIR"
python3 -I -B "$PB_BOOTSTRAP_DIR/bootstrap_unnamed.py" "$PB_MCP_MAINTENANCE_DIR" --check --test
```

The helper directory must not already exist. Keep it available while running
commands that import other generated helpers. For example:

```sh
python3 -B "$PB_MCP_MAINTENANCE_DIR/build_offline_release.py" /absolute/new/release-directory
python3 -B "$PB_MCP_MAINTENANCE_DIR/verify_source_graph.py"
```

The fourteen transport test modules are now `.sapp` sources as well.
`--test` exports them and runs the complete declared suite. Use `--tests` to
export without running, or `--run-tests` to verify and rerun an existing snapshot:

```sh
python3 -I -B "$PB_BOOTSTRAP_DIR/bootstrap_unnamed.py" "$PB_MCP_MAINTENANCE_DIR" --run-tests
```

After changing source, export to a fresh directory. A rerun checks the existing
snapshot, not subsequently edited source. Direct Python discovery against
`tests/transport` is no longer the entry point: Python skips `.sapp` files and
can report zero tests. The checked runner refuses empty or incomplete discovery.
See [the transport test migration](POLYGLOT_TESTS.md) for the exact contract.

Helpers use the current working directory for the source checkout, and their
own artifact directory for sibling helper imports. Run them from the checkout,
not from the generated directory. When finished, remove only the temporary
directory created above. The native bootstrap command places its local source
path in its temporary `polyglot.toml`; do not publish that bootstrap directory.
Final helper artifacts and their completion manifest contain no stored source
root or machine-specific dependency paths.

## Implementation and admission

`maintenance/catalog.sapp` is the fixed eighteen-member catalog.
`maintenance/export.sapp` uses the existing PBLang polyglot extractor, requires
exact source names and one Python block per source, and computes artifact
digests in PBLang. The exporter worker has all effect capabilities denied,
except imports. Foreign helper source is processed as data and never executed
during extraction. Python performs an additional syntax-only check and an
independent digest comparison before output is created.
The manifest's `foreign_code_executed` field describes the exported helper
bodies; the bootstrap itself is an explicitly executed Python OS boundary.

`maintenance/bootstrap.sapp` contains the temporary Python OS boundary needed
to stage dependencies, run the retained PBLang executable, and publish files.
It checks source type/size without following a final source symlink, bounds the
fixed source set, and uses a newly created private output directory with
descriptor-relative exclusive writes. The completion manifest is written last.
An interrupted or failed export may leave an incomplete private directory;
tests refuse artifacts without a valid manifest. Existing output is not replaced.

This is trusted local maintainer tooling, not an exposed MCP tool or a sandbox
for an arbitrary repository. It does not download an engine, launch a browser,
run desktop actions, enroll a user, change Codex configuration, or execute a
generated helper during preparation. Each effectful helper is invoked explicitly
afterward. Artifact hashes detect accidental/tampered files relative to the
local manifest; they are not a publisher signature against the owning account.

The source budget is 262,144 bytes per reviewed helper and 2 MiB for the JSON
source batch. These are maintenance protocol budgets, not PBLang application
size limits. Runtime imports into a nested maintenance package were not reliable
with the retained loader, so the bootstrap copies the literal dependency closure
into an independent temporary package. Its lock is published by the canonical
PBLang lock publisher. The unrelated source-checkout lock remains untouched.

## Evidence, 2026-09-18

- Eighteen independent Python AST comparisons confirm that helper executable
  syntax changed only for source-root and sibling-artifact lookup. Apostrophes
  in Python comments were normalized for the retained native polyglot masker.
- All eighteen helper sources and six maintenance sources pass native PBLang
  lint. Foreign syntax is checked separately during export.
- 112 transport/packaging tests pass using the generated helpers, including a
  full native bootstrap round trip and artifact tampering/refusal checks.
- The pure PBLang exporter suite covers inert foreign source, malformed source
  types/languages/block counts, source budgets and exact catalog membership.
- Independent preparation checks verify repeatability, unchanged existing
  output, linked input/output refusal and malformed-language refusal before
  publication.
- Generated offline tooling passes three PBLang suites, 25 independent graph
  comparisons, real eight-tool MCP calls, and the filesystem-denial positive
  control. Its rebuilt package exactly matches the installed offline manifest.
- Generated desktop tooling passes the full private authenticated Xvfb
  launcher/operator/enrollment/service acceptance. The package matches the
  installed desktop manifest and remains unchanged after execution.
- Browser and documentation packaging checks establish repeatable fixed
  inventories and portable locks. This source migration adds no code to the
  installed runtime packages, so no installation change was needed.

Preparation adds temporary build work and artifact storage; this change does
not include a before/after performance benchmark or a zero-overhead claim.
The emitted installed runtime packages are unchanged.

These checks establish this Linux maintenance path, not universal OS support,
an overall speedup, or completion of PB-MCP. The transport test modules have since moved to PBLang polyglot sources;
two `.py` files under `tests/fixtures/` remain passive parser-input samples. Live browser navigation/actions, service
account integrations, broader platform acceptance and other roadmap items
remain open. No EnterpriseOrg server or protected reference project was used.

The fixed metadata builder also supports the [Supabase services profile](SERVICE_METADATA.md)
with `--profile services`; its default documentation output is unchanged.
