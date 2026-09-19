# Native neural preprocessing

`src/neural_preprocess.sapp` provides three independent PBLang functions for
direct application calls. As of 2026-09-18 they are also registered as
`neural_minmax_fit`, `neural_minmax_transform`, and `neural_softmax` in the
normal MCP catalog and installed eleven-tool offline deployment. No extra tool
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

## Integration status, 2026-09-18

All three functions are now reachable through the normal schema/router/MCP
path and the seven-name offline allowlist. The new guarded stdio launcher adds
bounded byte framing and cancellation on the tested Linux host. See
[GUARDED_STDIO.md](GUARDED_STDIO.md) for its exact guarantees and measured cost.

After the user's instruction to proceed, the primary agent performed the
integration review without calling Daybreak again. This is not an independent
specialist review or a claim of general production readiness. Desktop/master
control, service adapters, broader neural features, other operating systems and
ChatGPT setup remain separate work. The OpenAI Platform setup page currently
requires user sign-in; no tunnel was created.

For one explicit dense-layer parameter update after preprocessing, see
[NEURAL_TRAINING.md](NEURAL_TRAINING.md). Calibration is still never silently
refitted and training does not persist parameters.
