# Incremental indexed-PNG validation

Large partial-palette PNGs now use a PBLang visitor that reconstructs only the current
and previous scanline, in addition to the bounded DEFLATE history. It carries
row/filter position across visitor chunks and resets previous-row state at each
Adam7 pass. Palette indices are validated after filter reconstruction; unused
padding bits in 1/2/4-bit images are not treated as pixels.

The existing full-array implementation is retained and selectable through
`streaming:false`. The self-hosted frontend still selects it because typed
visitor callables remain unsupported. No authorization, consent, capture budget,
input limit or user-selected session setting changed. Original compressed pixels
are preserved, and no image is returned before exact length and checksum checks.

The default retains full-array reconstruction when a partial palette's decoded
size is at most 131,072 bytes. Visitor/history copies raised peak RSS for the
small Paeth sample, so the default avoids that tradeoff. This threshold selects
an algorithm; it does not reject images or impose a language-wide size limit.
Explicit `streaming:false` continues to select the retained decoder at any size.

This is bounded temporary-image working memory, not general runtime collection.
Compressed input/output, PNG metadata processing, native UI resources and host
runtime registries still contribute to memory use. No GPU, disk, battery or
whole-desktop performance claim is inferred from the sanitizer measurements.

## Validation

- 174 independent valid-image pixel comparisons and 40 rejected fixtures pass.
  Each fixture also compares the complete new and retained sanitizer results.
- New fixtures cover all five filters with/without Adam7 beyond the decode
  window, an invalid palette index after the first window and partial 1/2/4-bit
  palettes with legal padding or illegal indices, including large packed images.
  Fixtures on either side of the selection threshold compare complete results.
- 193 small cases match through the actual self-hosted frontend (158 valid /
  35 rejected), with independent Pillow comparisons. Large window fixtures are
  deliberately excluded from that compatibility test; no large self-hosted
  image resource claim is made.
- Source review checked chunk boundaries, filter-only chunk tails, row/pass
  transitions, padding, palette bounds, exact final length and provisional
  callbacks. Test-only Pillow/zlib are independent reference implementations;
  the added product algorithm is PBLang.
- 244 transport/packaging tests and the final immutable-package Linux/X11
  capture/input/stream/viewer/Stop and signal-cleanup checks passed. Personal
  screens, enrollment and the personal desktop user service were not used.
  Lint and diff checks passed with existing style/unused-binding warnings.

## Broader memory limitation

The direct self-hosted VM/frontend APIs still lack deterministic cleanup for
every uncaught host error. A retained-host probe confirms that a deferred callback
does not run when a function throws into an outer catch. Catch does not expose
the original error, so catching and raising a replacement would change diagnostics.
No such substitution was introduced. Existing loader/emulator containment retains
its explicit cleanup. General reclamation, composite ownership and transparent
error-preserving unwinding remain open.

## Reproducible measurement

Use `bench/desktop_png_window.sapp` with the synthetic `palette8` fixture from
`tools/desktop_png_fixtures.sapp::benchmark_cases` and `PB_PNG_STREAMING=0/1`.
Two warmup pairs and seven alternating measured pairs run in fresh processes
using the same package, fixture and output digest. Measurements include imports,
one sanitizer invocation and digesting, excluding capture/UI/network/model work.
Raw samples are in `bench/results/2026-09-19-png-palette/measurements.json`.

For the final 1280 x 720 filter-0 palette fixture, median CPU falls from 1.99 to
0.68 seconds (65.8% lower); wall time falls from 1.9986 to 0.6872 seconds.
Peak RSS falls from 48,832 to 21,908 KiB (55.1% lower). CPU p95 is 2.29 versus
0.85 seconds. This is a specific synthetic indexed-image result, not a claim
that all captures or the entire desktop improve by these percentages.

For the 320 x 240 Paeth fixture the default selects the same full-array path as
the explicit retained mode: both have 0.24-second median CPU, with 15,652 versus
15,648 KiB peak RSS. The small differences do not establish an optimization.
The earlier always-visitor prototype used 17,840 versus 14,132 KiB for that
sample, motivating the conservative size-based selection. Its separate raw
samples are retained in `selection-study.json`; final results above come from
`measurements.json`. Neither sample proves optimal selection for all workloads.

## Local release

The final desktop package has manifest SHA-256
`7e0f3d976dd37bbaf637dc0e3300bb75f9b3d9d14580db6fbea8f62324a18bdf`,
91 files and 34,757,572 payload bytes. Local Codex desktop/viewer launch references
were updated after the isolated launcher test, with private backups and the
previous immutable release retained. Existing sessions were not restarted;
reconnection selects the new package. Credentials, remembered approvals and
other MCP profiles were preserved. No EnterpriseOrg server was used.
