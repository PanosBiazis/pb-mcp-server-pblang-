# Explicit dense-layer training

`src/neural_training.sapp` implements `dense_train_step(args)` in PBLang.
The normal router and guarded offline MCP profile expose it as
`neural_dense_train_step`. One call computes one mini-batch SGD update for a
dense layer, returning new parameters and the loss before/after the update.
It changes no caller-owned array, stored model, file or background learner.
The module loads only when the training tool is called.

```json
{
  "samples": [[1], [2]],
  "targets": [[2], [4]],
  "weights": [[0]],
  "bias": [0],
  "learning_rate": 0.1,
  "activation": "linear"
}
```

The returned weights are `[[0.5]]`, bias is `[0.3]`, `loss_before` is 5 and
`loss_after` is approximately 2.1825. Weights are indexed by output neuron,
then input feature, matching `neural_dense_forward`. Each target row has one
value per output neuron. `linear` is the default activation; `relu` and stable
`sigmoid` are also supported. There is no file/model loader, arbitrary callback,
GPU/NPU selection, automatic data collection or implicit training loop.
The MCP read-only annotation refers to absence of external mutation: the result
does contain newly computed model parameters.

## Arithmetic contract

For N samples and O output neurons, the objective is:

```text
prediction[n,o] = activation(bias[o] + sum_j weights[o,j] * samples[n,j])
loss = sum_(n,o) 0.5 * (prediction[n,o] - targets[n,o])^2 / (N * O)
delta[n,o] = (prediction[n,o] - targets[n,o]) * activation_derivative / (N * O)
new_weight[o,j] = weight[o,j] - learning_rate * sum_n delta[n,o] * samples[n,j]
new_bias[o] = bias[o] - learning_rate * sum_n delta[n,o]
```

Every derivative uses the original parameters. Update occurs once after the
whole batch, followed by a fresh loss evaluation using the returned parameters.
Linear derivative is 1; ReLU derivative is 1 above zero and **0 at/below zero**;
sigmoid derivative is `prediction * (1 - prediction)`. Stable sigmoid avoids
overflowing exponentials; saturation/underflow can still produce zero gradient.
Floating-point summation can vary slightly when sample order changes.

The learning rate is mandatory, finite and between 1e-12 and 1e6. A large rate
can increase the loss; the function reports this and does not silently lower
the rate, retry, regularize or clip. Returned weights must remain within +/-1e6
and biases within +/-1e12 so they can be passed to existing inference or another
step. An out-of-range update rejects the whole result without mutating inputs.
Loss reduction, convergence, calibration and generalization are not guaranteed.

`examples/neural_training.sapp` explicitly performs 60 steps on the synthetic
relation `y=2*x+1` and runs inference using the returned parameters. A caller
can instead inspect each result, retain the old parameters, select a different
rate or stop. No training data is collected from conversations or files.

## Admission, privacy and cost

Each request permits 1..4096 samples, 1..1024 features and 1..1024 output neurons,
with `samples * features * outputs <= 65536`. There are three corresponding
passes for initial predictions, weight gradients and final predictions, plus
linear validation/activation/loss work. Matrix shapes are checked before
arithmetic; ragged, empty, boolean, nonnumeric, nonfinite and unknown fields are
refused. Sample/weight magnitudes are at most 1e6; targets/biases at most 1e12.
These bounds keep intermediates finite and bound one MCP request; they are not
compiler, project-size or general PBLang language limits. Transport byte/time
budgets still apply. Training uses deterministic CPU arithmetic.

Results include new weights/biases, loss values, counts and provenance flags,
but omit raw samples and targets. **Parameters and loss can reveal information
about training data**; omission of raw rows is not differential privacy. Supply
only data and results intended for the receiving client/model. Invalid input
gets the fixed existing MCP error without reflecting private keys/values.
No parameter persistence, secret zeroization or protection against a compromised
owning account is claimed. Runtime effects remain denied in the installed worker.

## Verification

The 2026-09-18 fresh polyglot run passed 222 transport/packaging tests. Three new
tests exercise the actual guarded MCP worker, including 48 seeded cases across
the three activations. An independent central finite-difference calculation
checks every returned weight and bias update, with separate before/after loss
comparisons. ReLU numerical-gradient cases avoid its nondifferentiable point;
the PBLang suite separately checks zero slope at zero. The exact aggregate-work
boundary is accepted, one oversized batch is rejected, and subsequent requests
remain usable after invalid input or refused parameter updates.

Four PBLang suites pass in the frozen offline dependency snapshot: source graph,
knowledge/protocol, preprocessing and training. The normal catalog/schema/router
and MCP registry suite passes in a separate 252-source dependency snapshot with
runtime effects denied. Graph acceptance includes 25 generated source cases,
fixed errors, non-execution and real Graphify query interoperability. This is
local retained-runtime evidence, not all-platform or complete PB-MCP acceptance.

The tested twelve-file release was installed with manifest SHA-256
`e4ff045e54f02a44f95a5edc01ed10e21f0a3561a9536a498ce552504a51af9f`.
Its code payload is 33,595,626 bytes, 6,512 bytes above the preceding offline
payload; that preceding package is retained for rollback, so installation adds
a complete package on disk. Other profiles and their permissions were preserved.
The exact configured launcher passed nine-tool discovery, the numerical example,
fixed private errors, subsequent inference/ping and clean EOF. Fresh actual
Codex client discovery found all nine tools in 0.201 seconds without a model
call or new thread. The current conversation still has not exposed PB-MCP in
its model tool inventory; configured-launcher acceptance does not prove a
model-issued invocation from this conversation.

### Reproduce measurements

Export `tests/integration/benchmark_neural_training.sapp` with `pblang build-polyglot`
and invoke its generated entry with the verified maintenance-helper directory,
previous offline release and current offline release. Both releases must use
the same runtime hash. The source fixes all synthetic workloads, uses two
warmups/seven samples and alternates paired execution order. It verifies equal
result hashes for unchanged inference. Raw samples are in
[training resources](../bench/results/2026-09-18-neural-training/resources.json).

| Fresh-process workload | Previous median elapsed | Current median elapsed | Current median guard + worker CPU |
| --- | ---: | ---: | ---: |
| Two 16-input/8-output sigmoid inferences | 62.88 ms | 63.38 ms | 50 ms |
| Two 256-input/256-output sigmoid inferences | 170.69 ms | 168.96 ms | 140 ms |
| One 16-sample/8-input/4-output training step | No prior implementation | 64.18 ms | 50 ms |
| One 64-sample/32-input/32-output training step | No prior implementation | 110.96 ms | 90 ms |

Existing inference elapsed medians changed by approximately +0.8% and -1.0%,
with unchanged CPU medians and nearly unchanged RSS snapshots. These differences
do not establish an acceleration or zero overhead. Training median combined
current RSS was 29,452 KiB and 30,048 KiB. RSS is a guard-plus-worker snapshot,
not a simultaneous peak; individual high-water marks are recorded separately.
Elapsed includes startup and JSON. CPU resolution follows OS ticks. With seven
samples, nearest-rank p95 is simply the maximum observation. No GPU/NPU use,
reduced executable size, complete neural framework or autonomous learning is
claimed.
