# Project-scoped Vercel deployment reads

`vercel_deployments` reads one page of deployment metadata for an explicit
project using the locally selected Vercel account and optional operator team.
PBLang validates the MCP request, binds results to the requested project and
projects selected fields. The existing temporary HTTPS/process boundary remains
inside PBLang polyglot sources. No provider source was copied.

```json
{"project_id":"prj_example","cursor":"1540095775951"}
```

Omit `cursor` or use an empty string for the first page. Project IDs accept
1–128 ASCII letters, digits, underscores and hyphens, including older identifiers
without the `prj_` prefix. The tool deliberately accepts IDs rather than relying
on ambiguous project-name matching: every returned `projectId` must exactly
equal the supplied ID. A name alias that resolves to a different ID is refused.

The fixed request is `GET https://api.vercel.com/v7/deployments?limit=100`, with
the validated `projectId`, optional numeric `until`, and optional operator-owned
`teamId`. Neither the caller nor provider data can supply another origin,
account path, credential, HTTP method or team. The guard compares the internal
worker request against the original MCP operation, project and cursor before
starting the helper. The helper validates them independently before reading an
account or accessing DNS.

## Separate grant and local setup

The local account must explicitly grant `vercel_deployments`. Existing
`vercel_projects` grants do not acquire this permission on upgrade. The
operator-only setup command now asks for Vercel projects, deployments or both.
Existing team preservation, hidden token input, private-file checks and explicit
Save/cancel behavior remain. Supabase grants and account formats are unchanged.

The services profile remains disabled until an operator configures an account
and enables it locally. No real provider account is claimed verified by fixture
tests. This profile needs the provider credential, not an OpenAI API key. Never
put a token in a tool argument, source, report or chat. See
[account setup](SERVICE_ACCOUNT_SETUP.md) for the private local command.

## Projection and continuation

The result contains `id`, `name`, `project_id`, `state` and `created_ms` per row.
The adapter maps Vercel `uid`, `projectId`, `readyState` and `created` into these
fields. Creation milliseconds and next-page timestamps are decimal strings
representing nonnegative safe integers through 9,007,199,254,740,991. This avoids
converting timestamps to dates or losing integer precision in client JSON.
The required `readyState` is used; the optional legacy `state` is not a fallback.
Unknown states are refused until their contract is supported.

Provider pagination must include a matching count and an explicit nullable next
timestamp. Unlike the legacy project-list compatibility path, a bare array is
not accepted as a deployment page. Pass returned `next_cursor` unchanged for
another call on the same project. A supplied timestamp is canonical decimal:
no sign, leading zeros except `0`, exponent, fraction or base32. A continuation
must move backwards from a supplied cursor; repeats and newer values fail.
There is no automatic pagination, replay or retry. A terminal page says nothing
about pages the client has not retrieved, and concurrent provider changes mean
this is not a snapshot or complete-history guarantee.

At most 100 rows are returned per call, within the existing 2 MiB wire body,
32-level JSON nesting, field/text, process and deadline budgets. Duplicate IDs,
wrong projects, malformed timestamps and unknown states fail. Logs, environment
variables, creator details, source metadata, URLs, deployment files and error
messages are excluded. Selected names remain untrusted provider data and can
contain private content; filtering is not a universal secret detector.

## Scope and reference

This is read-only deployment metadata. It does not create, cancel, delete,
promote, roll back or execute a deployment. The retained credential boundary
still pins public DNS answers, checks TLS certificates/hostnames and refuses
redirects, proxies and automatic retries. Cancellation/EOF/parent loss/timeout
terminate the owned worker/helper. Credentials are not added to process arguments
or PBLang MCP-worker input. Project IDs and cursors are non-secret request
metadata in owned helper arguments, not hidden from processes of the same user.

The original implementation follows the current
[Vercel deployment-list contract](https://vercel.com/docs/rest-api/deployments/list-deployments)
and [published OpenAPI schema](https://openapi.vercel.sh/), inspected as contract
data. Production exposes no fixture origin, DNS or TLS overrides. Linux fixture
success does not establish live-account access or support for other operating
systems. Full service-catalog parity, OAuth, provider mutations, desktop gates,
remaining library migration and actual model-issued PB-MCP calls remain open.

## Delivery and self-review, 2026-09-18

- A fresh declared transport/packaging run passed all 238 tests. Three native
  service suites run with filesystem, network, FFI, execution and other effects
  denied; imports remain allowed. Existing Supabase and Vercel-project results
  retain their contracts.
- Real test-owned TLS verified the exact deployment query and provider bearer,
  selected metadata, two pages through the actual effect-denied PBLang MCP
  worker, wrong-project refusal, nonadvancing cursors, certificate failure and
  reflected-credential refusal. Fixtures use fake tokens and local certificates;
  they do not prove access to a real account.
- Real owned-process tests verified original-request project/cursor binding,
  refusal before helper startup, cancellation, deadlines, disconnect and parent
  death. Terminal tests used private fixture terminals to save project-only,
  combined and deployment-only grants without echoing fixture credentials.
- Self-review covered fixed endpoint/query construction, provider separation,
  local grant checks, result minimization, integer precision, independent guard
  validation and absence of automatic pagination/retries. The new operation adds
  no mutation authority and does not activate itself in existing accounts.
- Fourteen touched source/test wrappers passed PBLang lint with existing
  conservative analyzer/style warnings. Scoped privacy checks and `git diff
  --check` passed. Graphify refreshed its AST graph; this is not semantic
  PBLang coverage. All 230 unrelated PB-MCP/PBLang files remained unchanged by
  content hash, and no task-owned test process remained running.

The sixteen-file package was built with a portable lock and installed locally
with manifest pin
`89d0a6bb275ce38e8cc91e036bfd20fcef73154ce33bdd07e86fa481f498054d`.
Its payload is 33,537,686 bytes, 6,690 above the preceding services package.
The prior release and a private config backup remain available. The services
profile stays disabled; other MCP configuration and unrelated worktree files
are preserved. No real credential or provider account was read for installation.

The exact configured launcher initialized and discovered all four tools, then
answered ping and exited cleanly. A separate invocation changed only the account
path to a test-owned missing file and confirmed controlled refusal of all four
operations, followed by another successful ping and clean exit. This is actual
launcher/protocol evidence, not a model-issued call or an activated account.

### Existing-operation resource check

Extract `tests/integration/benchmark_services_core.sapp` with the PBLang polyglot
builder, then run the generated helper from the checkout with the exact reviewed
baseline commit `485d12c2f9534ce84d5932b760fa9e7bacd32d8a` as its argument.
The fixed workload performs 1,000 Supabase-organization projections, sixteen
rows each, with identical output. Each version has two warmups and seven fresh
process samples, alternating execution order. Both use the same retained PBLang
runtime with OS effects denied. [Raw samples and hashes](VERCEL_DEPLOYMENTS_MEASUREMENTS.json)
identify the sources and workload.

| Existing operation | CPU median / p95, ms | Wall median / p95, ms | Peak RSS median / p95, KiB |
| --- | ---: | ---: | ---: |
| Baseline | 83.651 / 87.400 | 83.993 / 87.846 | 17640 / 17820 |
| Candidate | 84.452 / 85.648 | 84.874 / 85.897 | 17660 / 17940 |

These observations are about 1% more median time and 0.1% more median peak RSS
for this workload. They include startup/imports and exclude network/provider
latency, other processes, GPU/NPU and the complete MCP connection. Seven samples
make nearest-rank p95 the maximum observed sample, not a reliable population
tail estimate. No speedup, zero overhead or universal resource guarantee is
claimed. New deployment reads perform additional validation and an explicit
provider request; their latency depends on the account/provider and remains
unmeasured against a real account.
