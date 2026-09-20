# Viewer resource scopes: validation and limits

This change integrates PBLang's resource-scope library into the PB-MCP GTK
viewer. It improves failure reporting and makes release ownership explicit;
it is not a claim of general performance improvement or completed runtime GC.

## Reproduction

Use a clean local staging package containing the viewer's complete literal
import closure and PBLang stdlib from commit `4d35860`. Build the staged package
and publish its lock with the PBLang-native `tools/pblock.sapp`; dependency paths
must remain relative. Do not rewrite a live desktop enrollment or pinned bundle.
The tests operate on synthetic state, with no personal screen, input or account.

Run these scripts with the retained PBLang runner in that stage:

- `tests/integration/desktop_viewer_resources_test.sapp`: ten injected modes,
  including setup/allocation failures, individual and combined release failures,
  a body failure plus two release failures, and a disconnected Stop pipe.
- `tests/integration/desktop_viewer_test.sapp`: existing model/protocol regression.
- `tests/integration/desktop_context_test.sapp` and `desktop_memory_test.sapp`:
  normalized context and maintenance/live-root regression.
- PBLang `resource_scope_test`, `resource_scope_selfhost_test`,
  `latest_updates_test` and `latest_updates_selfhost_test` under `tests/semantics`.

All eight suites passed. The changed viewer and two new tests passed retained
lint and self-hosted `--check --via-pblang`. Lint retains a pre-existing unused
loop-index warning in the viewer and reports `cleanup_failed` as unused in the
fault-injection test even though the assertions use it. This is source checking, not self-hosted GTK
execution. The staged viewer entry also passed the retained package build.

For native lifecycle validation, build the existing `operator_gtk_abi` fixture
from the preserved C polyglot block, with `-shared -fPIC -O2 -Wall -Wextra -Werror`
and linker `-z relro -z now`, linking `libgtk-4.so.1`. No new C/Rust product code
is part of this change. Run `desktop_viewer_gtk_resources_test.sapp` only on an
owned authenticated Xvfb display (1024x768x24, no TCP listener), with the fixed
reviewed native libraries. The fixture uses real GTK windows and libc buffer
allocation; only the transport is replaced by EOF plus a checked Stop sink.
It asserts one Stop, one native close and four finalizer attempts.

Isolate the session bus, cache, config and Xauthority from the user's desktop.
Use `GSK_RENDERER=cairo`, `GDK_BACKEND=x11`, `GDK_DISABLE=gl,vulkan`,
`LP_NUM_THREADS=1`, `GTK_A11Y=none`, `NO_AT_BRIDGE=1`. Stop and reap only the
owned Xvfb process after the test. The reviewed fixture was run with local
native grants; these are maintainer test privileges, not MCP client permissions.

## Measurements

Baseline: `4fb128a:src/desktop_viewer_gtk.sapp`, changing only the test seam to
accept an already-open native facade, as the new version does. Use the same
native test, omitting only its new scope-result assertions for the old version.
Both paths must still assert exactly one Stop and one native close. Two warmups
per variant, followed by seven samples per variant, alternate execution order.
This is 18 real GTK process lifecycles, all passed. GNU time format
`%U %S %e %M %I %O` measures each viewer process, not the X server/supervisor.

[All samples](../bench/results/2026-09-20-viewer-resources/lifecycle.json):

| Metric | Before median / p95 | After median / p95 |
| --- | --- | --- |
| CPU seconds (user + system) | 0.07 / 0.08 | 0.07 / 0.09 |
| Wall seconds | 0.10 / 0.11 | 0.10 / 0.11 |
| Peak RSS KiB | 110908 / 111084 | 110992 / 111612 |
| Filesystem input blocks | 0 / 0 | 0 / 0 |
| Filesystem output blocks | 0 / 0 | 0 / 0 |

Nearest-rank p95 of seven samples is the maximum. Time resolution is coarse
relative to this short workload. Median RSS changed by about +0.08%; this is
not evidence of reduced RAM or equivalence for sustained streaming. Zero process
block-I/O counters do not prove no disk activity or reduced executable size.
No physical GPU, NPU, accelerator, peripheral or whole-system power measurement
was made. The Xvfb fixture deliberately uses software rendering.

## Review and remaining work

The source review checked callback ownership/order, no duplicate release attempts,
body-plus-cleanup failure classification, disconnected Stop, and unchanged render
and protocol behavior. No private fixture payloads or native error strings are
included in reports. This is a targeted review, not a project-wide security audit.

Remaining limitations include partial native acquisition before the scope starts,
and `desktop_gtk.close()`'s sequential internal library closes: one internal close
failure can prevent later ones, although the outer scope reports failure. Abrupt
process termination, allocation failure inside the cleanup machinery and hanging
native calls are not guaranteed cleanup cases. Generic cyclic-memory collection,
external resources/FFI across backends, other applications and all polyglot blocks
are not completed by this integration. GTK/system libraries and the existing
foreign boundary remain in use. The pinned desktop installation is not updated
by this source commit; its packaging and live acceptance are still pending.

Graphify completed its AST update (172 supported files). This does not establish
semantic analysis of PBLang `.sapp` code. No EnterpriseOrg server was used.

Subsequent update: [native library lifetime and installed desktop package](NATIVE_LIBRARY_LIFETIME.md)
resolves the partial native-library acquisition/close gap and installs the viewer
scope integration for the next connection. Other limitations above remain.
