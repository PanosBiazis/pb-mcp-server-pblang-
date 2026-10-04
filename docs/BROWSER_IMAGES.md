# Browser screenshots and PBLang polyglot boundaries

`browser_inspect_html` accepts optional `screenshot: true`. It captures the
requested viewport in the isolated browser, validates the PNG in PBLang, closes
the target and browser scope, and returns an MCP image block alongside the
existing accessibility/metrics result. Without the option, the old text result
shape and eleven-command sequence remain unchanged. Screenshot capture adds
one exact, session-bound `Page.captureScreenshot` command.

```json
{"html":"<h1>Preview</h1><button>Continue</button>","width":640,"height":360,"screenshot":true}
```

The image appears once in `content` with `type: image` and `mimeType: image/png`.
`structuredContent.screenshot` contains dimensions, byte count and sanitization
metadata, without duplicating base64 data into JSON/text. Images include visible
page content, including any visible input values. The text normalizer's omission
of form-value fields is not a promise to redact pixels. The tool never captures
the personal desktop or an existing browser profile and never saves the image
to a host file. The client receiving the image controls its own retention.

## Scrolled viewport and observation timing

Capture now omits the explicit document-origin `clip` and retains exactly
`format:png`, `fromSurface:true`, `captureBeyondViewport:false`. The former
`clip:{x:0,y:0,width,height,scale:1}` could lie outside the visible region after
scrolling, yielding a valid but background-only PNG while AX still described the
whole document. Exact requested dimensions and all PNG validation remain mandatory.
The independent transport admits only the three fixed parameters; caller clips,
scale, alternate formats, full-page capture and extra options remain refused.
No new CDP method, origin, profile, page script, sleep, retry or readiness loop
was added. Screenshot capture still adds exactly one command.

The synthetic `tests/fixtures/browser_scrolled_netvis.html` is the exact NetVis
0.5.8 boundary report (SHA256
`14d4524d74b7f175b12d963ee576e3b4d02fea5370d43235d53bb3331de310fc`).
At 320×568, scripts disabled, Tab/Tab/Enter/Tab/End reproduced the blank capture
on pinned Chromium 153.0.8010.52. Removing the clip restored visible table content
on the same engine. Separate vertical/horizontal anchor fixtures assert known
pixel colors in the scrolled viewport, without timing sleeps.

A populated AX tree is not a screenshot-readiness signal. Native smooth scrolling,
page animations and asynchronous activity may continue after input acknowledgement;
the first corrected NetVis capture can show intermediate rows. Subsequent retained
views can observe progress without replaying the action. No generic settled-page
or atomic AX/PNG snapshot promise is made, and `action_outcome_verified:false`,
`application_settled:false`, `atomic_snapshot:false` keep their existing meanings.
The fix corrects viewport selection; it does not declare animations completed.

## Validation, memory and cancellation

`src/browser_image.sapp` reuses `src/desktop_png.sapp` and PBLang's DEFLATE library.
It checks canonical base64, encoded/decoded input sizes, CRCs, PNG structure,
exact requested dimensions, bounded decompression, checksums and scanline
validity. Optional metadata is stripped while compressed pixel data is retained.
Invalid screenshots cannot become successful MCP results; target cleanup still
runs after image validation fails.

The image budget is 1 MiB compressed PNG, with the existing maximum viewport of
1920×1080. Decoded scanlines are limited to `(width * 4 + 1) * height` bytes, and
at most 1,024 PNG chunks are accepted. Full-page scrolling/capture, arbitrary
formats, scale factors and alternate clips are not exposed. A valid page whose
image exceeds the budget is refused; these are inspection limits, not language
or application-size limits.

Full-HD PNG validation exceeded the previous 512 MiB worker virtual-address
ceiling. This profile now allows 768 MiB virtual address space for that worker;
it does not reserve that much physical RAM. All prior effect denials remain.
The guard stays at its prior soft limit and browser cgroup limits are unchanged.
After an image request, the stateless PBLang worker is terminated before returning
success so its enlarged allocator cannot retain memory during idle time. The
next request starts a fresh worker without replaying the previous operation.
Non-image calls continue to reuse their worker. A real cancellation test observes
the worker's PNG allocation before cancelling and verifies subsequent requests.

The separate [retained-session tools](BROWSER_SESSIONS.md) keep their worker
across images to preserve page state. Its allocator can retain RAM until idle
expiry, disconnect or cancellation; the virtual-address ceiling is unchanged.

## Polyglot source ownership

Six former Python source modules now live as `@python` blocks in PBLang files:

- `transport/browser_guard.sapp`
- `transport/browser_scope.sapp`
- `transport/browser_frontend.sapp`
- `transport/browser_bootstrap.sapp`
- `transport/browser_worker.sapp`
- `transport/browser_engine.sapp`

`src/transport_polyglot.sapp` invokes the existing PBLang polyglot extractor for
this fixed source set. The builder runs extraction in a separate temporary
PBLang package with runtime effects denied. It checks the expected source set,
block count, language and sizes; extraction does not execute the foreign code.
It emits Python runtime artifacts only into the frozen release. The source-tree
`.py` versions of these six modules have been removed.

This is real build-time polyglot extraction, not a claim that Python code became
pure PBLang or no longer needs a Python runtime. The generated artifacts are
byte-for-byte equal to the already-tested implementation, including the image
changes. Both assembly routes produce the same release manifest pin. The fixed
artifact inventory and engine admission are still verified before activation.
Pure PBLang owns MCP dispatch, browser orchestration, normalization and PNG
validation; Python remains the temporary OS/runtime boundary.

The shared stdio/documentation and desktop boundaries have since moved to
PBLang polyglot blocks as well; see [the complete transport migration](POLYGLOT_TRANSPORT.md).
Provisioning/build scripts and verification tools now also use
[PBLang polyglot preparation](POLYGLOT_MAINTENANCE.md). The fourteen transport test modules also use [PBLang polyglot extraction](POLYGLOT_TESTS.md).
The finite `polyglot.run_block` capture interface is not silently substituted for
the live MCP connection.

## Validation and observed costs, 2026-09-18

- 108 transport/packaging tests passed, including real PBLang extraction of the
  six source blocks, inert foreign-code fixtures, malformed language/count/path
  rejection and reproducible 17-member releases.
- Three browser PBLang suites passed in a clean temporary package with effects
  denied: image integrity/metadata, browser inspection and MCP image output.
  The source checkout's pre-existing dependency-hash mismatch was not hidden or
  repaired by overwriting unrelated lock changes.
- Ten real-browser cases passed through the installed profile: previous lifetime
  and cancellation coverage, 640×360 and 1920×1080 pixel/dimension checks, and
  cancellation during PNG validation. One case uses a test-only shorter deadline;
  the other cases use the exact Codex-configured command. Pillow independently
  decoded the produced PNGs and checked fixture pixel colors.
- The code closure built with a PBLang-published portable lock. Fourteen changed
  PBLang files passed lint with analyzer/style warnings. Polyglot body syntax is
  independently checked as Python; native lint alone is not foreign-code review.
- The resulting code payload is 17 files / 33,550,970 bytes, 45,268 bytes larger
  than the previous profile. The existing pinned engine was reused without a
  new download. No new server or external account was connected.

A fixed Full-HD fixture used the same HTML, two warmups and five measured runs
per mode, each with a fresh connection and warm filesystem caches. The HTML was
`<style>html,body{margin:0;background:#124080;color:white}</style><h1>PB-MCP Preview</h1>`.
The comparison used the previously installed release and the new pinned release:

| Observation | Previous, no image | New, no image | New, image |
| --- | ---: | ---: | ---: |
| Total wall time median / p95, ms | 778 / 852 | 820 / 877 | 4,604 / 5,477 |
| Render/cleanup median / p95, ms | 448 / 514 | 452 / 511 | 4,123 / 4,969 |
| Observed worker high-water RSS median, KiB | 10,844 | 10,936 | 257,536 |

These are local observations, not a speedup claim. Non-image total time was about
5.4% higher in this small run, with similar worker RAM; variation and unmeasured
host effects remain. Image validation has a material time/RAM cost, released by
worker retirement. RSS was sampled every 10 ms from the worker, not summed across
the guard/browser/system services. Five samples cannot establish reliable tail
latency, and GPU/NPU behavior and other operating systems remain unmeasured.

Ordered input now runs before optional capture; see [BROWSER_ACTIONS.md](BROWSER_ACTIONS.md).
Live-page navigation, persistent interaction, desktop enrollment, provider-account
adapters and broader platform validation
remain open. This work does not complete PB-MCP or PBLang 1.0.0.

## Protocol references

- [CDP Page.captureScreenshot](https://chromedevtools.github.io/devtools-protocol/tot/Page/#method-captureScreenshot)
- [MCP image result content](https://modelcontextprotocol.io/specification/2025-06-18/server/tools#image-content)
