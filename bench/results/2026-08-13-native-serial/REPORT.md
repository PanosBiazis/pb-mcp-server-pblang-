# Native serial slice

Date: 2026-08-13

## Scope

The PBLang `linux_serial.sapp` backend and the four private MCP aliases
`net_serial_read`, `net_serial_send`, `iot_serial_read`, and
`iot_serial_write` are complete for Linux. No Rust source, shell command or
serial utility is used.

The backend opens an allowlisted serial-device family relative to a held
`/dev` descriptor with `O_NOFOLLOW`, verifies the TTY, applies one exact
supported baud rate in raw nonblocking mode, enforces poll deadlines and a
65,536-byte ceiling, and restores the original termios state on close. Read and
write permissions are independent for both namespaces, and writes require
`confirm=true`.

## Verification

- Native stdlib binary PTY contract: passed.
- Four MCP aliases with exact binary payloads in both directions: passed.
- Unsupported baud, invalid path, missing confirmation and disabled capability
  tests: passed.
- Functional-registry and protocol regressions: passed.
- Isolated focused release gate: 1/1 passed in 18,317.059 ms, peak process-group
  RSS 77,112 KiB, with process-group cleanup confirmed.
- No physical serial device was opened or modified.

## Benchmark

Command:

```sh
PB_PROJECT_TEST_ENABLE=1 /usr/bin/time -v \
  ../pblang/target/release/pblang run \
  bench/serial_roundtrip_bench.sapp --allow-all
```

The benchmark performs one exact 64-byte master-to-slave read and one exact
64-byte slave-to-master write per sample on a test-only PTY.

- Samples: 20 warm samples after 3 warmups.
- Median: 0.442993 ms.
- p95: 0.503210 ms.
- Peak process RSS: 18,656 KiB.
- External process in measured operation: no.

This measures local PTY and VM overhead, not UART wire speed or physical-driver
latency. Windows SetupAPI/handle and macOS IOKit/termios backends remain
fail-closed rather than silently using weaker pathname handling.
