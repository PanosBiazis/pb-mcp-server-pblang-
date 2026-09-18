# Desktop image validation and resource evidence

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

The bridge now validates and sanitizes each new PNG before publishing an MCP
image. `src/desktop_png.sapp` is an independent PBLang implementation based on
the [W3C PNG specification](https://www.w3.org/TR/png-3/). It reuses the PBLang
DEFLATE/zlib library and does not execute or copy external codec source.

## Checks and metadata policy

The default desktop profile permits at most 98,304 input bytes, 1,280×720 pixels,
8 MiB of decoded scanlines and 1,024 chunks. The caller can select explicit bounds
for standalone library use; unknown options fail. These limits apply to this
untrusted image interface, not compilation or general PBLang programs.

Validation covers byte values, signature, chunk boundaries/names/CRCs, critical
chunk ordering, color/depth combinations, palette/transparency contracts, zlib
checksum and exact stream ending, dimension-derived decompression size, filter
types and palette indices. Both ordinary and Adam7 layouts are supported. Animated
PNG and unknown critical chunks fail. Discarded ancillary payloads are not decoded;
this is a sanitizer for a defined output profile, not a claim of complete semantic
validation of every PNG extension.

The output retains IHDR, PLTE, tRNS, IDAT, IEND and validated fixed-size gAMA/cHRM/
sRGB fields. Text, EXIF, timestamps, application metadata and embedded ICC/HDR
metadata are removed. Compressed pixel data and transparency remain unchanged.
Removing color profiles can change managed color appearance: that condition is
explicitly reported in the MCP image caption. Pixel-sample parity does not prove
color-managed appearance parity.

The bridge keeps at most one sanitized image in memory, keyed by the independently
computed SHA-256 of the original frame and its byte length. Every call still asks
PBRemote for a fresh frame. Identical content reuses only the successful validation
result. A changed frame is validated again; callers cannot mutate the cache through
the returned map. Sharing changes, terminal failures and Stop clear the cache.
The same capture-consent revision must remain active from acquisition through
publication, including when a revoke is immediately followed by a new grant.

PBRemote now reads native capture and converted-preview files with
`secure_file.read_bytes` before they enter the VM. The Linux backend copies at
most the configured limit plus one byte through held descriptors into an anonymous
kernel file, rejects oversize input, and then loads the bounded snapshot. It rejects
symbolic links and verifies the private parent directory. There is no fallback to
an unbounded path read. Native provider callbacks remain trusted local bindings;
they are responsible for their own pre-return allocations.

## Verification

```sh
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --x11
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --only png
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --only capture-file
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --png-benchmark-only
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_bridge.py" --png-benchmark-only --png-benchmark-case palette1
```

The test supervisor requires Pillow for independent pixel comparison, plus the
existing optional X11 tools for `--x11`. It generates synthetic fixtures locally.
155 successful comparisons cover all 15 color/depth combinations, five filters,
both interlace modes, small Adam7 passes, transparency and metadata removal.
32 negative cases cover corruption, compressed expansion, size/work ceilings,
palette indices, invalid options, chunk ordering and unsupported animation.
The PBLang test also rejects non-image input types. Output IDAT bytes are compared
exactly, and Pillow independently decodes original/sanitized images to equal RGBA
samples. No external scanned project code is executed.

The native file test accepts a small valid image but rejects a sparse 1 GiB file
and a symlink under a 512 MiB process address-space ceiling. A 256 MiB ceiling
could not start the retained compiler because its worker alone reserves a 256 MiB
virtual stack; that failed setup is not counted as a successful read test. All
capture staging directories must be gone after every suite and the X11 run.

On Linux, an additional syscall trace uses a positive control to confirm that
direct source-file reads would be visible. The oversized-file case performed no
direct userspace read of the source image: the kernel snapshot copied exactly
65,537 bytes (the 65,536-byte quota plus the overflow-detection byte), then rejected
the file. This trace is explicitly skipped if `strace` is unavailable.

The broader run includes 11 suites, plus the independent X11 image/input observer.
Bridge regressions cover revocation, revoke/regrant during capture, cached-result
mutation, corrupt changed images and no successful image after Stop.

## Measurements and limitations

Two warmups and five alternating samples per mode use identical in-memory
1280×720 fixtures and three captures per measured loop. Both modes first validate
one frame. Cold mode renews consent before each capture; warm mode reuses an
identical, freshly supplied frame. Thus process CPU/RSS includes startup and the
first validation in both modes. These are retained Linux runtime measurements,
not real-screen capture latency or cross-platform guarantees.

Initial validated implementation, before the full-palette fast path:

| Fixture | Three cold validations, median / p95 (ms) | Three cache hits, median / p95 (ms) | Cold / warm process CPU median (s) | Peak RSS cold / warm median (KiB) |
| --- | --- | --- | --- | --- |
| RGBA8 | 6042.78 / 6083.99 | 0.377 / 0.512 | 9.32 / 3.47 | 179608 / 180252 |
| RGBA16 | 13181.16 / 13460.44 | 0.514 / 0.732 | 18.65 / 5.48 | 323304 / 323204 |
| Indexed8, partial palette | 9576.14 / 9764.71 | 0.280 / 0.335 | 14.07 / 4.54 | 72160 / 71376 |
| Indexed1, complete palette | 2984.29 / 3119.97 | 0.267 / 0.291 | 5.44 / 2.44 | 41100 / 41016 |

The full-palette fast path subsequently reduced the identical Indexed1 cold loop
to median **219.88 ms**, p95 **251.87 ms**, and process CPU to median **1.76 s**,
p95 **1.82 s**. This is about 93% less validation-loop time and 68% less process
CPU than the initial validator for that fixture. Peak RSS was 40,844 KiB median /
41,136 KiB p95; no general RAM saving is established. Cache-hit loop median/p95
was 0.276/0.302 ms after that change. Full palettes need no per-pixel index check
because every representable index is valid; partial palettes still undergo
scanline reconstruction and index validation.

First-time/changed large RGBA frames still cost roughly 2–4.4 seconds per frame in
the measured validation loop, with up to about 316 MiB process peak RSS. The PNG
benchmark used a 768 MiB address-space ceiling. Reuse does not eliminate the initial
validation cost or prove low memory use on small devices. Streaming validation,
lower-memory decoding and additional device measurements remain useful work.

Native capture/converter execution still needs the dedicated supervising process
to enforce time, output, temporary-disk and cancellation bounds. The file reader
limits reading, not how much a producer can write before it exits. The visible
operator UI and independent Stop/transport are still installation gates. No desktop
permissions were added to the existing Codex offline deployment by this change.
