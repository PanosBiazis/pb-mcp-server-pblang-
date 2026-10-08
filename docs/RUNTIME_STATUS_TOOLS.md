# Runtime metadata, health evaluation and plans

Four existing names now have exact public contracts in the full MCP server:
`pblang_runtime_status`, `pblang_machine_code_plan`, `pblang_product_health`, and
`pblang_execution_plan`. Previously MCP refused their calls as missing functional
records. This closes dispatch gaps without increasing the 715 catalog identities.
The fixed offline package remains 62 tools and is not changed by this delivery.

## Meaning of the results

- **Runtime status** accepts only `{}`. It returns stdlib runtime/JIT metadata
  and the library availability flag. The flag is not an active VM capability
  probe: `jit_activation_verified` and `benchmark_executed` are false. No broad
  `--allow-all` server launch is recommended by this result.
- **Machine-code plan** accepts only `{}` and returns a fixed investigation
  roadmap. Its registry status is **plan-only**, with `plan_only: true`,
  `executed: false`, and no benchmark or measured bottleneck/speedup claim.
- **Product health** evaluates local contracts and optional supplied performance
  comparisons. `performance_source` is `contract-self-check` when omitted or
  `caller-supplied-unverified` when supplied. `measurements_collected`,
  `deployment_verified` and `jit_activation_verified` are false. The inherited
  health `ready` field counts ready checks; it is not deployment attestation.
- **Execution plan** calculates a platform/backend and interpreter limits, with
  registry status **plan-only**. Linux/amd64 selects the x86-64 model; macOS/arm64
  falls back to C99. A model's `direct_native`/`executable` fields describe target
  metadata, not execution by this call. Top-level `executed` and
  `platform_execution_verified` are false; `native_execution` is disabled.

All four use stateless `tools.read` classification. Two verified metadata/health
contracts and two plan-only contracts must not be counted as four implemented
execution capabilities or proof of general Rust parity.

## Closed health input

The only optional top-level field is `performance`. If present it must contain
`baseline`, `candidate`, and `budgets`; optional `source` is at most 128 characters.
Null is refused; omit the field for a self-check.

Each sample map contains at most 16 metrics, with ASCII identifier names of 1..64
characters (letter first, then letters/digits/underscore). Values are finite
numbers in 0..1e12. `budgets` contains 1..16 unique records with required `metric`
and `max_regression_percent` (finite 0..1000), and optional boolean
`lower_is_better` (default true). Unknown fields are refused. An empty budget
array cannot turn a supplied sample into a vacuous passing health check.

Missing named sample metrics or an excessive regression are well-formed
computations producing blocked health. For latency 10→10.5, a 5% budget passes;
10→12 fails. A zero baseline changing to a nonzero value fails. Values are supplied
claims, not authenticated measurements. Source text is not echoed in the health
report, but metric names may appear in computed failure evidence and may be private.

## Closed execution-plan input

Optional `os` and `arch` are 1..32 lowercase ASCII letters/digits/underscore/hyphen.
Defaults are `linux` and `x86_64`; supported aliases such as `amd64` retain the
existing model's normalization. `version` defaults to `2.6`, with 1..4 numeric
components of 1..6 digits each. No suffixes or source code are accepted. Unknown
families or incompatible combinations return a successful tool result with
`ok: false`; malformed schema input is a protocol error.

Optional `options` accepts positive integer limits with the following maxima:

| Fields | Maximum |
|---|---:|
| `max_source_bytes`, `max_module_source_bytes`, `max_value_items` | 16,777,216 |
| `max_ir_instructions` | 1,000,000 |
| `max_artifact_bytes`, `max_total_source_bytes` | 67,108,864 |
| `max_eval_steps` | 100,000,000 |
| `max_frames`, `max_modules`, `max_path_bytes` | 4,096 |
| `max_stack`, `max_locals`, `max_output` | 1,048,576 |
| `max_module_depth` | 256 |
| `max_linked_source_bytes` | 134,217,728 |

`allow_syscalls` may be omitted or false, never true on public MCP. `libc` accepts
the fixed names in the published schema. These options describe a plan; they do
not reserve resources or turn on execution. Linux rejects libc names other than
glibc/musl/none as a modeled compatibility failure. Other families retain their
existing caller-selected libc metadata behavior; it is not host detection.

## Refusals, examples and limits

Invalid public arguments return `-32602` and the fixed message
`tools/call refused: Invalid runtime status arguments`; private input keys/values
are not copied into schema-error messages. Valid planning results include supplied
platform labels, and valid health failure evidence includes metric identifiers.

Schemas and functional records share `src/runtime_status_contract.sapp`.
`examples/runtime_contracts_review.sapp` demonstrates all four through full MCP.
Native regressions and `tests/transport/test_runtime_contracts.sapp` exercise
actual positive/negative calls, numeric bounds, provenance flags and recovery.
The transport test is exported with `pblang build-polyglot`, then its generated
Python entry receives the checkout root and PBLang binary paths. Its fixture
starts the real full MCP stream with host-effect runtime permissions denied.

All six previously missing runtime names now have public contracts. The resource
and resilience computations retain their [existing contracts](RUNTIME_POLICY_TOOLS.md).
The broader full parity/1,000+ requirement, actual JIT measurements, supported
platform execution, deployment and client reload remain separate unfinished work.
