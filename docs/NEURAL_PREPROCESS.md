# Native neural preprocessing

`src/neural_preprocess.sapp` provides three independent PBLang functions for
direct application calls. These functions are **not registered MCP tools** and
are not included in the installed four-tool offline deployment. No extra
filesystem, network, process, model-loading or desktop access is enabled.

| Function | Input | Output |
| --- | --- | --- |
| `minmax_fit` | `{samples: [[feature, ...], ...]}` | Per-column `calibration` with `format`, `minima`, `maxima`; sample/feature counts |
| `minmax_transform` | `{samples, calibration, clip?: false}` | Transformed `samples`, counts, clipping choice |
| `softmax` | `{logits: [number, ...], temperature?: 1}` | `probabilities`, temperature |

Fit calibration on training data, then reuse that same calibration on later
data. Transform never silently refits. For feature j the result is
`(value - minima[j]) / (maxima[j] - minima[j])`. A constant training feature
uses denominator 1, preserving the difference of an unseen value from the
training value. By default values outside the training range extrapolate;
`clip:true` explicitly restricts results to [0,1]. Clipping happens before
division so an extremely narrow calibration range can still be clipped without
overflow. Unrepresentable unclipped results raise a fixed arithmetic error.
Results and calibration are detached from caller inputs.

Softmax subtracts the greatest logit before dividing by temperature and taking
exponentials. At least one exponential is 1; none exceeds 1. Very small weights
can underflow to zero. Outputs sum to approximately 1, subject to ordinary
floating-point rounding. They are normalized weights, not a claim of calibrated
confidence or of model quality. A single logit yields [1].

The helper batch contract admits 1..4,096 rows, 1..1,024 features and at most
65,536 cells, or 1..65,536 logits. Numeric samples, calibration and logits must
be finite and within +/-1,000,000,000,000. Temperature is 0.000001..1,000,000.
Sample rows must have equal widths, calibration widths must match, and maxima
must not be below minima. Empty arrays, booleans in numeric fields, unknown
properties and unsupported calibration formats are rejected. These constraints
belong to these helpers; they impose no compiler or language-wide limits.

The implementation is pure CPU arithmetic on in-memory arrays. It does not
train a model or automatically use GPU/NPU devices. `examples/neural_pipeline.sapp`
combines fit, transform, the existing dense layer and softmax. Its output
probabilities are [0.5,0.5]. No external source code was copied.

## Validation on 2026-09-17

The new preprocessing suite and existing offline knowledge/protocol suite
passed in an isolated local dependency snapshot. Both examples passed. The
snapshot package build passed and its lock was made repository-relative with
the native `pblock` tool. This is a build of the relevant modules, not a full
server or cross-platform certification. Lint exited 0, with four analyzer
warnings about loop-variable use/shadowing.
Graphify update completed with no code-graph topology changes; its current
extractor does not provide semantic coverage of these `.sapp` modules.

An independent Python arithmetic reference (seed 17092026) matched 40 softmax,
40 fit and 40 transform results, at relative/absolute tolerance 1e-12. The
regression suite also covers single samples/classes, constant columns,
extrapolation, clipping, translation invariance, extreme logits, tiny ranges,
malformed input, and both accepted maxima and rejected batch sizes.

`tools/benchmark_neural_preprocess.sapp` performs 100 fit+transform iterations
on 64x64 samples and checks its output checksum. Run from the repository root
with the retained PBLang runtime and the same denied-effect flags as the offline
example. Measure elapsed time, user CPU and peak RSS externally; include
process startup. After two warmups, five samples were:

| Sample | Elapsed seconds | User CPU seconds | Peak RSS KiB |
| --- | ---: | ---: | ---: |
| 1 | 1.54 | 1.53 | 10996 |
| 2 | 1.51 | 1.50 | 10776 |
| 3 | 1.51 | 1.50 | 10740 |
| 4 | 1.67 | 1.66 | 10908 |
| 5 | 1.53 | 1.52 | 10752 |
| Median | 1.53 | 1.52 | 10776 |
| Nearest-rank p95 | 1.67 | 1.66 | 10996 |

System CPU rounded to 0.00 seconds in each sample. Five samples are a small
local measurement, not a reliable tail-latency characterization. There is no
before/after comparison and no claim of speedup or zero overhead.

## Remaining integration work

The mandatory specialist review could not run in this session: the security
model returned an access-entitlement error. No replacement review is claimed.
New MCP registration/deployment, transport framing changes, real desktop/master
control and remote ChatGPT exposure were not activated. Existing local tools
continue under their existing deployment. ChatGPT sign-in was observed, but
PB-MCP was not connected there. Service adapters and further neural operations
remain unfinished.

The existing transport still uses an allocating line reader before its frame
check. Its prior Linux process containment does not establish bounded portable
input or approval for remote exposure. Desktop control still requires the
separate PBRemote session/foreground-consent bridge described in the existing
project contracts. Restore the required security reviewer before changing those
boundaries. No EnterpriseOrg server was used; unrelated source and configuration
changes were preserved.
