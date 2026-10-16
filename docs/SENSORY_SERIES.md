# Offline sensory series review

`sensory_series_review` validates a supplied single-channel series and computes a
prefix summary. It fills the cadence-validation gap left deliberately open by
`research_windows_review`. All tool logic is PBLang. It reuses
`units.convert_checked`, `sample_series.moving_mean`, and the strict bounded
`serialization.parse_safe` parser. It does not import live embedded telemetry,
serial, MQTT, acquisition or actuator modules.

## Exact input contract

The sole argument is `series_json`, a strict JSON string of at most 65,536 UTF-8
bytes. Unknown/missing keys at every level, duplicate keys, nonfinite numbers,
oversized data, excessive nesting (6 levels) and invalid tail samples fail the
entire request with fixed errors. At most 4,096 parser items/lines are admitted.

| Field | Required meaning |
| --- | --- |
| `modality` | One of the rows below |
| `unit`, `summary_unit` | Both explicitly supported for the selected modality |
| `provenance` | `synthetic`, `imported`, or `measured`; caller assertion only |
| `sample_rate_hz` | Integer 1..10,000 that divides 1,000,000 exactly |
| `calibration` | Exact `{scale,offset}`, each finite within +/-1,000,000; scale nonzero |
| `range` | Exact `{minimum,maximum}` in **summary units**, finite +/-1,000,000; minimum <= maximum |
| `samples` | 2..256 exact `{sequence,time_us,value}` records |
| `replay_count` | Integer 1..N: summarize this many initial samples |

| Modality | Accepted units |
| --- | --- |
| `temperature` | `degC`, `degF`, `K` (absolute temperature) |
| `pressure` | `Pa`, `kPa`, `bar` (caller-defined pressure reference) |
| `gas_resistance` | `ohm`, `kohm`, `Mohm` |
| `taste_voltage`, `eeg_voltage`, `emg_voltage` | `V`, `mV` |

Sequence must equal the zero-based array index (0..255), and `time_us` must be
exactly `sequence * (1,000,000 / sample_rate_hz)`, a nonnegative integer <=255,000,000.
This verifies consistency of the supplied grid, not a physical clock. There is no
jitter tolerance, implicit resampling, unit guessing, missing-value filling or
epoch/subject/device identity field. Rates such as 3 Hz are explicitly unsupported.
Strain, touch-force, concentration, arbitrary olfactory vectors and `uV` are not
supported by this slice. Do not relabel an unsupported quantity as another modality.

For each input value: `calibrated = value * scale + offset` in `unit`, then convert
to `summary_unit`. Raw, calibrated and converted values must each be finite within
+/-1,000,000. Absolute temperatures below zero kelvin and negative converted
resistance are rejected. The range receives the same absolute-temperature check.
Negative scale is supported; it never reverses range endpoints. A zero-width range
is valid and counts values unequal to that point. No values are clipped.

The supplied linear transformation is **not certified instrument calibration**.
For example, synthetic values 0,9,18 with scale2/offset32 in degF yield 0,10,20 degC.
This order matters for affine temperature conversion.

## Output and replay

All N rows validate before prefix selection. The result contains mean/minimum/
maximum, prefix/sample counts, derived span, declared modality/unit/provenance,
and counts of values strictly outside the supplied range and equal adjacent
converted pairs. Equality is exact floating equality; these descriptors do not
establish clipping, sensor fault, physiological state or usable signal quality.
The mean is the existing full-window moving mean. A one-sample prefix has zero
span and is constant by definition; it is not evidence of a flatlined device.

Replay is stateless recomputation of supplied prefixes, without sleeps or saved
sessions. Calling with replay_count1,2,3 produces three summaries. Invalid later
rows cannot be hidden by selecting an earlier prefix. It does not replay an
acquisition or feed a model/actuator.

Results omit raw samples, timestamps, identifiers and transform coefficients.
Aggregates still reveal information; `safe_to_log:false` applies to all provenance
labels. `measured` remains `provenance_verified:false`; acquisition is always false.
The module has no persistence, logging, telemetry, network, device or model calls.
This does not control retention by the caller, MCP client or underlying OS, and
does not promise secure erasure of process memory. Use synthetic fixtures here.

## Access and packaging

The fixed offline allowlist explicitly names this tool. Existing operator-owned
`app_access` restrictions apply to discovery and dispatch; arguments cannot grant
authority. Use distinct processes/releases for distinct clients or tenants.
The broad router classifies it as stateless and retains existing server-owned
organization authorization (`tools.read`), schema validation and capability gates.
No caller-supplied app/tenant identifier is accepted. Registration is not a grant
for device access. Global configuration and active releases are not changed by
building or testing a candidate.

Run the synthetic example with `pblang run examples/sensory_replay.sapp` using the
normal package read permissions. `tests/semantics/pb_mcp_sensory_test.sapp` contains
independent numeric oracles and malformed/limits/privacy cases;
`pb_mcp_sensory_registry_test.sapp` checks direct/router/MCP parity and app policy.

## Device-specific work remaining

No named hardware is assumed owned, connected or supported by this tool. Before
any device adapter, identify the exact model/firmware, documented data export,
units/reference, sampling clock, calibration provenance and separately authorized
device boundary. Imported irregular samples must not be made regular by silently
rewriting timestamps.

* **Bosch BME688 (`pb_mcp.bme688-synthetic-export.v1`):** `src/sensory_series.sapp`
  provides `bme688_export_to_envelope(export_doc)` and `review_bme688_export(export_doc)`
  with the synthetic fixture `tests/fixtures/sensory/bme688_synthetic.json`. It requires
  exact `device_model: "BME688"`, `firmware_profile: "bme68x_parallel_forced_v1"`,
  `provenance: "synthetic"` or `"imported"` (rejecting `"measured"`), `heater_step:
  {step_index: 0..9, target_temp_degc: 100..400, hold_duration_ms: 1..4032}`, and
  `rows` (`2..256`) with exact `index == i`, `timestamp_us == i * (1e6 / sample_rate_hz)`,
  matching `heater_step_index`, `heater_stable: true`, `gas_valid: true`, and
  non-negative `gas_resistance`. Irregular timestamps are strictly rejected (`timestamps_rewritten: false`);
  this contract summarizes resistance only and makes no BSEC, odor classification,
  hardware ownership/connection or live import claim. The manufacturer
  describes gas sensing plus environmental sensing and application-specific AI
  development: [BME688](https://www.bosch-sensortec.com/en/products/environmental-sensors/gas-sensors/bme688),
  [AI Studio introduction](https://www.bosch-sensortec.com/software/bme/docs/overview/introduction.html).
* **Aryballe:** first establish the specific documented output channels and units;
  an optical/biochemical fingerprint is not electrical resistance. No adapter or
  olfactory classification is provided. [Manufacturer technology](https://aryballe.com/our-technology/).
* **Insent:** establish the actual model and export contract. The current manufacturer
  page presents TS-6000A and lipid/polymer membrane potential sensing; the historical
  discussion's TS-5000Z is not evidence of ownership or current interface availability.
  `taste_voltage` summarizes voltage only, not taste intensity or food safety.
  [Manufacturer information](https://www.insentjp.com/).
* **EEG/EMG research devices:** obtain synthetic export/packet fixtures and verify
  channel scaling/reference/time semantics before an importer. V/mV are supported;
  microvolt exports need an explicit reviewed conversion, not relabeling. No body
  attachment or stimulation is part of this work. [OpenBCI documentation](https://docs.openbci.com/Cyton/CytonLanding/).
* **Touch/strain:** first define an exact sensor quantity and shared unit contract;
  pressure alone does not establish touch, pain or a reflex. No actuator behavior
  is implemented.

The manufacturer pages were checked on 2026-10-04 to scope future integration,
not to claim hardware acceptance. No perception, thought-reading, diagnosis,
consciousness, physical sensation or universal device support is claimed.
