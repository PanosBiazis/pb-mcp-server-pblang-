# Desktop and device tool benchmark

Date: 2026-08-13

## Scope

This slice adds 30 PBLang-native tools for responsive display geometry,
pointer/keyboard/Unicode validation, accessibility, thermal/power/resource
decisions, and remote transport/session/file/audio/video policies. These are
real deterministic computations, not Windows/macOS input or capture backends.

## Correctness and security

- Every tool has an exact schema and three evidence identifiers.
- All 30 execute through the public router and appear as complete in discovery.
- Unknown arguments, invalid enum/range values, Unicode surrogates, out-of-range
  pointer coordinates, and unverified transport identities fail closed.
- Transport approval requires encryption, authentication, verified peer
  identity, and replay protection.
- No tool launches a process, captures content, actuates input, or reads user
  identity/data.

Focused release gate:

- 1/1 passed
- duration: 26,225.819 ms
- peak process-group RSS: 90,128 KiB
- discoverable native catalog: 603 tools
- routed handlers: 612

## Performance

Command:

```sh
../pblang/target/release/pblang run bench/desktop_device_tools_bench.sapp --allow-all
```

The benchmark uses 100 warm samples, 100 iterations per sample, and three calls
per iteration. It performs no process, filesystem, network, display, or input
effect.

- median: 0.0142852465 ms/call
- p95: 0.0182255109 ms/call

## Remaining platform work

The catalog now exceeds 600 without aliases or fake success responses. Native
Windows UI Automation, macOS Accessibility/CoreGraphics, Wayland portals, and
mobile accessibility/capture effects still require separate backends and live
tests on those platforms. Policy readiness must not be treated as actuation
readiness.
