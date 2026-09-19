# PBLang GTK read dispatch optimization

The common PBLang GTK facade used to construct a normalized argument array and
replace signature text before every read, although ordinary pointer, string and
integer reads ultimately used the original arguments. Frequent no-argument and
single-pointer boolean getters needed only the result ABI conversion.

The new paths call those getters without the unused temporary array. GTK
`gboolean` is still read as a C integer and converted to a PBLang boolean.
Other boolean signatures retain the original argument normalization. Setters,
complex ABI wrappers, foreground consent, Stop, polling intervals, frame cadence
and input authorization remain on their existing paths. Retained foreign
wrappers are not deleted; this change adds no new foreign implementation.

## Correctness and safety

`tests/integration/desktop_gtk_read_test.sapp` checks false and true values,
the PBLang boolean type, integer, pointer and string results, and the existing
boolean setter path. Seven assertions run per iteration. A hidden synthetic
window owns its widgets and is destroyed before libraries close. Periodic
maintenance is used only in this trusted outer-loop fixture after eager imports.
The existing native operator verifier runs the fixture automatically on its
owned authenticated Xvfb display. It never uses the personal desktop.

The review compared the complete facade, GTK callers, operator/viewer lifetimes
and tests. The early branches preserve the same library, symbol, ABI and
arguments; they do not retry effects, broaden an FFI allowlist or cache native
pointers. Remaining ABI signatures fall through to the existing implementation.

## Measurements

Raw data: `bench/results/2026-09-19-gtk-reads/measurements.json` and
`viewer-observations.json`. Baseline source is from commit `46bf378`; runtime,
compiled native libraries, dependencies and test workload are identical.

The read workload uses 50,000 iterations, seven checked reads and one setter per
iteration, two warmups per version and seven retained samples per version.
Before/after order alternates and reverses on each pair. Each sample is a fresh
process on the same authenticated synthetic X11 server. Whole-process times
include parsing and GTK initialization. No screenshot or live stream is taken.

| Read workload | Before median / p95 | After median / p95 |
| --- | --- | --- |
| CPU seconds | 1.73 / 2.12 | 1.17 / 1.20 |
| Wall seconds | 1.725 / 2.114 | 1.168 / 1.201 |
| Peak RSS KiB | 105,148 / 105,300 | 105,132 / 105,320 |

The tested read workload uses about 32% less CPU, with essentially unchanged
peak RSS. p95 uses nearest rank (maximum of seven samples); CPU timing resolution
is 0.01 seconds. These results do not establish a universal performance gain.

A separate full viewer observation requested synthetic frames at two fps, with
two one-second warmups and five one-second samples in one batch per version.
It was not interleaved. Median summed CPU was 660 to 580 ms per sample; median
summed RSS was 298,928 to 340,260 KiB. Maximum summed RSS was 349,292 to 350,968
KiB. Shared pages are counted repeatedly; X server and supervisor are excluded.
The changing sample phase and collection activity make this a limited
observation, not evidence of overall RAM savings. GPU/NPU and disk-I/O reduction
were not measured. Whole live-view performance remains unfinished.

## Reproduction and installation

Prepare the existing helpers as described in [POLYGLOT_MAINTENANCE.md](POLYGLOT_MAINTENANCE.md).
The automatic synthetic correctness entry is the exported
`verify_desktop_transport.py --operator-ui`. It assembles a temporary package,
publishes its portable lock, starts a private authenticated Xvfb display, and
runs the read fixture plus the existing local-control tests.

For the read benchmark, assemble two copies of the same desktop release; replace
only the baseline `pb-mcp-server/src/desktop_gtk.sapp` with the file from
`46bf378`. Copy the read fixture into each package. In each package directory,
run the retained executable with `run tests/integration/desktop_gtk_read_test.sapp
--allow-all` and local `PB_GTK_READ_ITERATIONS=50000`. Use an owned authenticated
Xvfb display, not the personal display. Measure each process with `/usr/bin/time`
(`%U`, `%S`, `%M`) and a wall timer. Discard two alternating warmup pairs, then
retain seven pairs, requiring `gtk_read_pass:350000` from every process. Freeze
and verify production artifacts separately from these mutable benchmark copies.

The verified production release has 91 files / 34,747,172 bytes and manifest
SHA-256 `8b076aa4bbf696e62a3f2b53c5dcd62f595a29910f6df414a291dfdd8722bac1`.
Its inventory differs from the prior release only in the PBLang GTK facade;
that source is 510 bytes larger. The retained executable and native libraries
are byte-identical. No executable-size saving is claimed.

Frozen launcher validation covers real synthetic capture/input, one-event
quota, streams, Stop, SIGTERM/SIGHUP and removal of owned processes. Stop during
the launcher check completed in 124.9 ms. Personal user-service tests are skipped
to preserve the existing session; no personal credential or capture is used.
This remains a Linux/X11 implementation with retained runtime/foreign boundaries,
not completion of cross-platform native PBLang desktop control.
