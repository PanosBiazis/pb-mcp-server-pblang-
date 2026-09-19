# PNG validation with bounded decoded history

The desktop sanitizer previously materialized every decoded PNG scanline in a
PBLang value array even for images that only needed filter-byte validation.
`src/desktop_png.sapp` now uses PBLang's `flate.zlib_visit` for direct-color and
full-palette images. It validates filter bytes by absolute scanline offsets,
including Adam7 passes, without keeping a full decoded image.

Chunks and local validation state remain provisional. No image is returned until
all compressed bytes, the checksum and the exact dimension-derived length pass.
CRC, chunk ordering, metadata removal, input/output quotas and consent checks
remain in their existing owners. Compressed image pixels are preserved exactly.
Unknown chunk payloads are not made executable or retained as application data.

The previous path remains present and selectable using `streaming:false` in the
local sanitizer options. `streaming` defaults to true and must be boolean.
Partial palettes now have a separate two-row visitor described in
[PNG_PALETTE_MEMORY.md](PNG_PALETTE_MEMORY.md). The current self-hosted VM
still selects the old path because its map-shaped
callables do not meet the typed visitor contract. Selection happens before
inflation, never as a retry after a failed validation. Neither path disables
checks, and the option is not exposed as new desktop MCP authority.

The change reduces decoded working memory, not every source of desktop resource
use. The compressed input, sanitized output, native image/rendering resources,
GTK/X11 boundaries and runtime itself still exist. General runtime collection,
full polyglot replacement and a persistent multi-client desktop broker remain
open. No permission, remembered approval, sharing default, event budget or session
duration was changed.

## Validation

- Existing PBLang flate/dynamic suites and a new visitor suite passed.
- Four independently generated zlib streams cover stored, fixed, dynamic and
  Huffman-only output beyond the retained window, with exact byte comparisons.
- 156 PNG pixel comparisons and 33 negative cases pass against Python zlib/Pillow.
  Every case also compares the new and retained paths. Added cases cross the
  window with Adam7 data and an invalid filter after the first flush boundary.
- Invalid visitor types/bounds, mutation, failed callback, bad checksum, trailing
  data, malformed dynamic trees and malformed streaming selectors are rejected.
- 244 transport/packaging tests pass. Actual frozen-release GTK/X11 capture,
  input, streaming/viewer and cleanup checks pass on a disposable authenticated
  display. Personal screens, enrollment and the personal user service were not
  used. Those tests are selected Linux evidence, not all-device validation.

Two warmup pairs and seven alternating measured pairs compare identical
synthetic PNGs in fresh processes, with exactly identical sanitized-output hashes.
Measurements include one sanitizer invocation, imports and result digesting;
they exclude real capture, GUI/GPU, network and model processing. Raw samples:
`bench/results/2026-09-19-png-window/measurements.json`.

Window-decoder delivery medians for 1280 x 720 fixtures (before the subsequent
partial-palette visitor):

| Fixture / path | CPU seconds | Wall seconds | Peak RSS KiB |
| --- | ---: | ---: | ---: |
| RGBA / retained | 1.49 | 1.5024 | 156872 |
| RGBA / visitor | 1.59 | 1.6002 | 20648 |
| Partial palette / retained | 2.25 | 2.2601 | 48692 |
| Partial palette / default fallback | 2.23 | 2.2461 | 48528 |

The RGBA case uses 86.8% less peak RSS with 6.7% more median CPU and 6.5%
more elapsed time. The visitor's p95 CPU is 1.95 seconds versus 1.55 seconds
for the retained path. This is a measured memory tradeoff, not a speedup or
zero-overhead claim. The partial-palette case executes the same retained
decoder in both modes; its small differences do not establish an optimization.
No GPU, disk-write, battery or whole-desktop resource saving is inferred.

Reproduce with `bench/desktop_png_window.sapp`, a fixture from
`tools/desktop_png_fixtures.sapp::benchmark_cases`, and `PB_PNG_STREAMING=0/1`
in an isolated desktop-package copy. No personal image is needed.

The original self-hosted frontend probe rejected the small PNG fixture with
both sanitizer paths. Subsequent diagnosis found that the flate module's mixed
fixed-encoder cache was inferred as optional booleans, rejecting assignments of
Huffman arrays and leaving its exports unresolved. An explicit heterogeneous
cache declaration fixes this module-loading failure without changing cache
contents or disabling type checking generally.

`tests/integration/desktop_png_selfhost_test.sapp` now compares complete results
for 187 cases against the retained runtime: 155 valid images and 32 rejected
inputs. Pillow independently verifies pixels, unchanged compressed data and
metadata removal. The two large window fixtures remain covered only by the
retained-host corpus (156 valid / 33 negative); large-image self-hosted resource
behavior has not been established. The self-hosted path still uses the full-array
decoder because its callable representation does not meet the visitor contract.
These are selected compatibility results, not full self-hosting or all-platform
support. The frontend's generic diagnostics for unresolved imports remain work.

## Local delivery

The tested immutable desktop package has manifest SHA-256
`b792713517484f6d439929d9057cef172c71619f3957ca024932e6445dba7b4a`
(91 files, 34,754,324 payload bytes). Local Codex desktop and viewer launch
references were updated with private configuration backups; other MCP profiles,
personal enrollment and remembered approvals were preserved. Existing sessions
are not restarted automatically and may continue using their previous package
until the client reconnects. The previous immutable release remains available.

Focused source review checked detached callback history, late-validation failure,
advertised-window and output bounds, Huffman rejection, selector typing and
the absence of callback external effects. The product implementation added here
is PBLang; Python remains in existing platform and independent test boundaries.
This delivery does not establish full polyglot replacement or a general security
certification. Lint and diff checks passed, with style/unused-binding warnings.

For the cache-declaration follow-up, 12 targeted PBLang suites and two PB-MCP
PNG suites passed, along with the frozen-release Linux/X11 launcher test. The
244 transport/packaging results above belong to the preceding window-decoder
delivery; that entire group was not rerun for the declaration-only product
change. No new performance claim or larger self-hosted image limit is introduced.
