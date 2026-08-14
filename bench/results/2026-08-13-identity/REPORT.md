# PBLang Users and Organizations Benchmark

Date: 2026-08-13

## Scope

The benchmark uses `stdlib:iam.sapp` with 513 users, one organization, and 513
memberships. It measures 512 authorization decisions, one deterministic full
member listing, and constant-time authentication of one organization-scoped
credential. The retained implementation also supports authenticated profile
updates, organization updates, scoped user listing, soft-disable lifecycle,
system-administrator assignment, immediate credential revocation, and strict
persisted-state validation. It performs no HTTP, filesystem, or subprocess work.

## Command

```sh
../pblang/target/release/pblang run bench/identity_contract_bench.sapp --allow-all
```

## Results

| Lane | Iterations | Median | p95 | CV | Stability |
|---|---:|---:|---:|---:|---|
| 512 authorization decisions | 11 | 38.8230 ms | 39.1478 ms | 0.60% | excellent |
| List 513 members | 11 | 0.7988 ms | 0.8363 ms | 4.41% | excellent |
| Authenticate one scoped credential | 500 | 0.1736 ms | 0.1873 ms | 6.00% | stable |

The latest authorization median is `38.8230 ms` and the latest member-list
median is `0.7988 ms`. Both distributions are `excellent`. The authorization
hot path enforces active-user and active-organization state without a second
full state-validation traversal. The
initial authorization implementation measured `221.3335 ms` median because
every decision counted the complete user and organization maps. The retained
implementation performs O(1) role/permission lookup after one envelope check,
while full capacity and
structural validation remains mandatory at persistence load/publication
boundaries. The latest retained run is `5.70x` faster than the initial version,
an `82.46%` median-latency reduction.

## Limits

These are local warm interpreter measurements. Credential digest verification
is included, but HTTP transport, concurrent persistence, and remote databases
are not. Those behaviors are covered by semantic contracts rather than this
microbenchmark. Identity, membership, role, and credential access are
organization-scoped; generic project files and other tool-owned resources are
not yet stored in per-organization namespaces and are not claimed as isolated.
