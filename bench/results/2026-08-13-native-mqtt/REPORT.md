# Native MQTT 3.1.1 slice

Date: 2026-08-13

## Implemented

`stdlib:mqtt311.sapp` is a PBLang-native bounded MQTT 3.1.1 codec and client.
It implements canonical remaining-length encoding, strict UTF-8 topic/filter
validation, CONNECT/CONNACK, QoS 0/1/2 PUBLISH sender acknowledgements,
SUBSCRIBE/SUBACK, inbound QoS 0/1/2 receiver acknowledgements and DISCONNECT.
It uses the native nonblocking TCP backend and enforces packet, payload,
message-count and deadline ceilings.

The MCP publish and subscribe routes add one-time DNS resolution and address
pinning, independent default-deny capabilities, explicit private-target opt-in
and mandatory confirmation for publish. Plaintext MQTT is rejected for public
targets and is documented as requiring an authenticated trusted network or
tunnel. No MQTT-over-TLS or broker-authentication claim is made.

## Verification

- Canonical CONNECT, PUBLISH and SUBSCRIBE wire vectors: passed.
- QoS 0, 1 and 2 publisher broker dialogues on real loopback TCP: passed.
- QoS 2 subscriber receiver dialogue on real loopback TCP: passed.
- MCP QoS 2 publish and bounded QoS 1 subscribe dialogues: passed.
- Topic wildcard grammar, packet lengths, unsupported QoS, duplicate timeout
  aliases, confirmation, capability, private opt-in and public profile negative
  tests: passed.
- Registry, protocol and serial regressions: passed.
- Focused isolated release gate: 1/1 passed in 44,045.263 ms; peak process-group
  RSS 115,300 KiB; every child process group was terminated.
- No public broker or external network was contacted.

## Benchmark

The deterministic benchmark constructs and parses a 1,024-byte QoS 2 PUBLISH
frame without network or subprocess activity.

- Samples: 50 warm samples after 5 warmups.
- Median: 0.982300 ms.
- p95: 1.147839 ms.
- Peak process RSS: 19,076 KiB.
- External process or network in measured operation: no.
