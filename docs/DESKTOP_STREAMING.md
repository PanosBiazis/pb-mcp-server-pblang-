# Consent-gated desktop frame stream

The desktop MCP profile exposes eleven tools. Four additional PBLang tools
compose PBRemote's existing stream scheduler, frame reuse/delta codec and
adaptive profiles. All run inside the existing contained desktop session.

| Tool | Arguments | Behavior |
| --- | --- | --- |
| `pbremote_stream_open` | optional integer `fps` 1–10, `max_frames` 1–3600 | Open one connection-owned stream; defaults 2 fps and 120 frames. No capture yet. |
| `pbremote_stream_next` | `{}` | Wait, publish one validated PNG, or report unchanged pixels. |
| `pbremote_stream_feedback` | optional `decode_ms`, `network_ms`, `dropped_frames`, `queue_depth`, `power_save` | Apply PBRemote's bounded adaptive profile. This is client-reported pressure, not measured hardware telemetry. |
| `pbremote_stream_close` | `{}` | Idempotently close the stream and discard its caches; input approval is independent. |

Open/next/feedback require active foreground-local screen-sharing consent. The
operator window identifies an open screen stream. The MCP caller cannot supply
a stream owner or identifier, approve itself, change focus, or gain input authority
through these tools. An open stream is not an active keyboard/mouse lease.

## Client flow

After local sharing is enabled, call `pbremote_stream_open` with
`{"fps":2,"max_frames":120}`. Wait the returned `next_frame_in_ms`, then call
`pbremote_stream_next` with `{}`. Respect `retry_after_ms` for `state:"wait"` and
`next_frame_in_ms` after a frame. Full frames are standard MCP image blocks;
`structuredContent` carries frame index, timing, remaining count and profile,
without another copy of the image. `state:"unchanged"` carries no image: retain
the previous stream image. A client that lost that image must close and reopen.

Optionally report playback pressure with, for example,
`pbremote_stream_feedback({"queue_depth":3,"power_save":true})`. Feedback is
admitted at most once per 250 ms; three healthy reports are required to recover
one quality level. Profiles never exceed the originally requested rate/size.
Close when finished. Reopening is explicit; Stop requires a new local session.

This is continuous **client-pulled frames**, not unsolicited video, a background
recorder, or automatic live playback in the Codex conversation. The client must
keep polling/rendering. The [local continuous viewer](DESKTOP_VIEWER.md) now
implements that loop in a separate contained session. Automatic Codex playback
and actual model-issued acceptance on the personal desktop remain unfinished.

## Publication and revocation

PBRemote can return a full PNG, a hash-bound base64 delta, or unchanged status.
The adapter reconstructs deltas privately using PBRemote's existing codec. Every
changed image goes through the same PNG structural/CRC/decompression checks and
metadata removal as the single-capture tool before it becomes an MCP image.
A matching unchanged status requires a previously validated stream frame.
The client never receives raw delta instructions or application authority.

Consent revision is checked around the entire operation, including a revoke
followed by regrant while capture runs. Sharing changes close the stream; regrant
does not resume it. Stop, disconnect and cancellation use the existing independent
guard; a blocked native capture cannot prevent the local Stop channel from
terminating the worker. An already delivered frame cannot be retracted.

One stream, bounded PBRemote/adapter delta bases and one sanitized image cache
are retained; there is no frame queue. Maximum PNG preview is 1280×720 and 98,304 encoded
file bytes, with adaptive reductions. Early polls do not capture. Exhaustion,
close, sharing changes and Stop discard stream state; status refresh also drops
expired stream state. The inherited idle stream TTL is 120 seconds, refreshed
by successful frame/feedback activity; this is not a fixed total session lifetime.
The overall MCP request-history limit still applies. These are capability
budgets, not PBLang source/project limits.

Identical images still require capture to detect equality; this saves repeated
image publication, not necessarily capture CPU or temporary disk writes.
Native capture retains the existing private temporary filesystem/cleanup rules.
The runtime, local X11 server and owning account remain trusted. Screen content
and application labels remain untrusted data; tool output does not authenticate
instructions visible on screen. No additional listener or service account exists.

## Validation

The PBLang suite covers default denial, no capture during open/early poll,
one-stream quota, PNG delivery, identical-frame reuse, frame exhaustion, adaptive
pressure, visible activity, repeated close, disconnect, malformed options,
private owner/ID rejection, delta reconstruction and corruption, plus revocation
and Stop during capture. The actual worker/pipe tests block a stream provider and
verify independent Stop and sharing withdrawal with no late result or input.
Authenticated Xvfb checks publish actual MCP images, change the adaptive profile,
exhaust the frame budget and close the stream. These are synthetic local desktops,
not proof of personal-desktop or Windows/macOS/Android acceptance.

Reproduce with the [maintenance helpers](POLYGLOT_MAINTENANCE.md):

```sh
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_transport.py"
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_transport.py" --stream-measurements
python3 "$PB_MCP_MAINTENANCE_DIR/verify_desktop_launch.py"
```

The measurements compare six independent captures with six stream observations
of the same synthetic 1×1 PNG at the same cadence: two warmups per mode, then five
alternating samples. Worker CPU/RSS exclude GTK, native capture, transport and
host services. Small-image metadata can cost more than the omitted image bytes;
these measurements must not be generalized into a speedup or zero-cost claim.

Observed on 2026-09-18 ([raw samples](../bench/results/2026-09-18-desktop-stream/synthetic.json)):

| Measure per six observations | Single captures median / p95 | Stream median / p95 |
| --- | --- | --- |
| Worker CPU | 20 / 20 ms | 20 / 20 ms |
| Worker RSS | 36020 / 36700 KiB | 35948 / 38436 KiB |
| Response bytes | 1794 / 1794 | 3037 / 3043 |
| Image blocks | 6 / 6 | 1 / 1 |

CPU accounting resolution is 10 ms. RSS varies and its small median difference
does not establish a memory improvement. At this tiny image size, stream metadata
increases response size about 69%; no general bandwidth reduction is claimed.

The final native package contains 79 files totaling 34,636,586 bytes, pinned to
`c52c253f5ab011246e3708f3fee4918d600462055a4b3e66380f21205665c559`.
Validation passed 226 transport/release tests, five native PBLang suites,
independent blocked-stream termination, real GTK controls and authenticated
Xvfb capture/stream/input/containment/disconnection checks. Security review covered
the public argument surface, private ownership, revocation during capture, delta
reconstruction before PNG validation, cache teardown, deadlines and duplicate
request suppression. This is a reviewed feature increment, not completion of the
whole PB-MCP security audit or universal platform support.

The verified package was installed locally with a private configuration backup,
preserving other profiles and enrollment. Fresh real Codex clients discovered
all eleven tools in both candidate and installed packages. Discovery did not
call a model, capture the personal desktop or grant input authority. Existing
running Codex sessions may need a reload to obtain the new tool catalog.
