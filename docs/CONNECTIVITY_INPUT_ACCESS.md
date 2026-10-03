# Connectivity, input surfaces and per-client access

Seven new effect-free tools are in the fixed offline deployment (27 tools total, including the subsequent `module_contract_plan`):
`gps_nmea_summary`, `microcontroller_catalog`, `microcontroller_inspect`,
`input_surface_transform`, `input_trace_analyze`, `nfc_text_encode`, `nfc_text_inspect`. They use shared PBLang libraries
nmea, embedded_targets, input_surface and nfc_text. They do not discover a physical board,
open serial ports, read a GPS receiver, capture a screen or inject input.

GPS accepts up to 32 caller-supplied GGA/RMC sentences. Coordinates are omitted by
 default; include_location:true returns rounded coordinates only for a valid fix.
A valid NMEA checksum does not authenticate a receiver or establish freshness.
No raw sentence, timestamp or device identity is returned. Board descriptors
separate physical capabilities from compiler support: the UNO R4 descriptor is
not proof of a working RA4M1 firmware toolchain.

Input tools accept up to 256 points/events and 32 contact slots. They validate
contact transitions and optional measured pen pressure/tilt, rotate/reflect
coordinates and return aggregate trace statistics. See PBLang INPUT_SURFACES.md.
A Baseus BS-PS011 Active/Passive must be tested in each physical screen/mode.
Passive input can be represented as touch; active capabilities depend on the
screen/driver. No pressure, tilt, battery/LED, palm rejection or universal
compatibility is fabricated when the adapter does not supply it.

## Optional process-bound policy

`src/app_access_config.sapp` is operator-owned startup configuration. Default
`enabled:false` preserves the existing authorization/capability gates. An enabled
example is:

```text
map{enabled:true,app_id:"review-client",
    allow_tools:["microcontroller_inspect","input_trace_analyze"],
    target_rules:[map{tool:"microcontroller_inspect",argument:"board",values:["esp32"]}]}
```

Use a separately built immutable process/release per client policy. In the
installed fixed-closure package this source is integrity checked; editing it
requires rebuilding/resealing the release, not a caller argument or environment
variable. Client-declared names/model labels cannot grant authority. Invalid
enabled configuration denies all tools. Discovery and dispatch both filter;
full-router preflight also checks the policy before isolated execution.

Rules only subtract authority. The process label is **not authentication**, and
another application that can launch the same process under the same OS account
has the same policy. Exact argument matching is not OS sandboxing, target process
identity validation or TOCTOU protection. Underlying tools still need their own
held-object checks and consent. Restrict every target-bearing argument; alternate
operations are denied unless separately allowed. No wildcard matching is supplied.
Live revocation requires stopping the process; configuration is read at startup.

## Live snapshots and explicit backend limit

`device_usb_inventory`, `net_radio_status`, `net_hotspot_capabilities` contain
bounded fixed-command adapters and tested privacy-preserving parsers. They are
marked **blocked**, not publicly complete, because linux_process.status() still
reports ffi_symbol_contract_verified:false. Do not bypass this check. Even with
PB_NETWORK_PROFILE=local and PB_CONNECTIVITY_INVENTORY_ENABLE=1 the current
backend returns unavailable. No active scan, pairing, hotspot creation, firmware
reset or network change is implemented by these tools.

`examples/connectivity/monitor.sapp` is a bounded synchronous snapshot consumer:
1..30 samples,1..10s intervals, no storage/background task. It stops on unavailable
backend and therefore is not evidence of working live radio monitoring.
PBLang's `examples/input_surface_stream.sapp` independently demonstrates actual
incremental JSONL processing of supplied input events, replying before EOF.
Neither route provides hard real-time guarantees or verified device acquisition.

The existing desktop capture/input and serial tools retain their existing gates.
This release does not enable them in the offline package. The installed transport
and packaging still use the existing Python polyglot OS boundary; newly added
functional tool/library code is PBLang. Rust bootstrap remains unchanged.

## Tenant administration and SSO boundary

Full-server `organization_metrics` requires an authenticated active principal,
matching credential organization scope and the existing members.read permission.
It returns role-count table, active/disabled counts for that tenant, without member
names, credential material or cross-tenant/global totals. This is current
membership statistics, not historical usage metering. The caller's own identity
remains in the normal authenticated response envelope. It is not in the offline
package, which has no identity database access.

Requested SSO providers: Google, Microsoft Entra ID, Keycloak and configurable
OIDC providers. **SSO login is not implemented by this change.** The available JWT
library supports HS256, not a qualified RS256/JWKS verifier for those providers.
Do not accept decoded ID tokens, reuse HS256 with a public RSA key, trust email
as a tenant key, or accept a caller-supplied tenant. A completed implementation
needs registered client IDs/callbacks, exact trusted issuer and audience checks,
verified signature/algorithm/key rotation, PKCE/state/nonce/replay/expiry handling,
server-owned (issuer, subject) membership mapping, revocation and provider-specific
integration tests. Configuration planning is not an authenticated SSO session.

## NFC subset and Xiaomi Tag

NFC tools encode/inspect only one UTF-8 NDEF Text record, with a 4096-byte message
bound and text hidden by default. Unknown, chunked, URI, ID-bearing or multiple
records are refused. No physical NFC read/write, URL activation, tag reset,
credential emulation or ownership bypass is performed. See PBLang NFC_TEXT.md.

The reference Xiaomi Tag model is M2543T1 with CR2032. This is inventory
information, not device discovery. Xiaomi's published Tag specifications list
BLE 5.4, NFC for Apple Find My Lost mode, Android 9+ Find Hub and iOS/iPadOS 14.5+
Find My. The FAQ says the tag has no GPS of its own. No public read-location API
was established in this review, and no account/tag binding was changed.
Sources: https://www.mi.com/global/product/xiaomi-tag/specs/ and
https://www.mi.com/global/support/faq/details/KA-666717/ .
