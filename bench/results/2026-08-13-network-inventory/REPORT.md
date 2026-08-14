# Network and IoT inventory benchmark

Date: 2026-08-13

## Implemented scope

- `net_arp_scan`: cached Linux neighbor table only; no active ARP probing.
- `net_wifi_scan`: cached NetworkManager inventory using `--rescan no`.
- `net_bluetooth_scan`: known devices only; no discovery or pairing.
- `iot_device_inventory`: descriptor-held serial, I2C, input and USB directory snapshots.

All four operations are private, trusted-profile, default-deny tools with
independent capabilities. They use fixed executables or held directory handles,
bounded output and no shell.

## Verification

- Source, registry, tests, fixture, example and release runner: PBLang check passed.
- Live Linux contract: passed.
- Default-deny network/radio/IoT/public-profile cases: passed.
- Focused isolated release matrix: 1/1 passed in 9,156.155 ms.
- Peak supervised process-group RSS: 109,904 KiB.
- Registry and parity contracts: passed.

## Deterministic parser benchmark

Input per sample: 128 neighbor records, 128 Wi-Fi records and 128 Bluetooth
records. Fifteen measured samples followed two warmups.

- Median: 2.420654 ms for 384 records.
- p95: 2.677148 ms for 384 records.
- External processes during measured section: none.
- Active network or radio scan: none.

## Functional parity

- Complete: 519/556 (93.3453237410%).
- Remaining: 37 plan-only tools (18 network, 7 IoT, 12 speech).
- Blocked: 0.
- Missing: 0.

This benchmark measures deterministic parser cost, not NetworkManager, D-Bus,
kernel, or radio latency. It does not claim cross-platform support: these four
backends currently fail closed outside Linux.
