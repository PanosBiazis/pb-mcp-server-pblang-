# Service metadata MCP profile

The PBLang service profile implements these authenticated read operations:

| Tool | Fixed provider endpoint | Returned fields |
| --- | --- | --- |
| `supabase_projects` | `GET https://api.supabase.com/v1/projects` | id, name, organization_id, region, created_at, status |
| `supabase_organizations` | `GET https://api.supabase.com/v1/organizations` | id, name |
| `vercel_projects` | `GET https://api.vercel.com/v10/projects?limit=100` | id, name and page continuation |
| `vercel_deployments` | `GET https://api.vercel.com/v7/deployments?limit=100&projectId=...` | id, name, project_id, state, created_ms and page continuation |

The Supabase tools accept an empty arguments object. Vercel projects accept an
optional page cursor, described below. [Deployment reads](VERCEL_DEPLOYMENTS.md)
require an explicit project ID and a separate local grant. PBLang owns MCP dispatch, validation and
result projection; the temporary HTTPS/process/credential boundary is PBLang
polyglot code. It is not a Supabase database driver or a replacement for the
provider's complete MCP catalog. SQL, keys, database configuration, deployment mutations,
writes, arbitrary URLs, headers, account selection and file paths are not tool
arguments. No OpenAI API key is used by this local stdio profile.

## Account and activation

The code package is installed locally under `pb-mcp-services` with its own pin,
and its Codex entry is **disabled** pending operator account configuration. The
other MCP entries retain their settings. Discovery and missing-account refusal
were exercised directly through the configured launcher; no real Supabase
account has been connected or verified. The installed receipt and config backup
are private local files outside this repository.

The operator provides an absolute path to a private account file in the launcher
configuration, never through MCP. The prepared local location is
`$HOME/.config/pb-mcp-services/account.json`; the empty directory exists, but no
placeholder credential file is created. Use an owner-only directory (0700) and
regular owner-only file (0600), with no symlink path component or hard links.
Use the [local account setup command](SERVICE_ACCOUNT_SETUP.md) to create,
rotate or remove credentials in a private terminal, outside chat, shell command
history, project source and reports. The legacy Supabase contract remains:

```json
{
  "format": "pb_mcp.supabase-account.v1",
  "token": "REPLACE_LOCALLY_WITH_SUPABASE_TOKEN",
  "operations": ["supabase_projects", "supabase_organizations"]
}
```

`operations` grants only the listed local reads; it cannot expand provider-side
permissions. The official API documents `projects_read` and
`organizations_read` for corresponding fine-grained tokens. OAuth scopes are
`projects:read` and `organizations:read`, respectively. Use provider-side scoped
credentials as well: this adapter does not reduce a broader token's powers in
other software. Local token replacement is implemented; OAuth enrollment,
provider-side token creation, revocation and refresh are not implemented.
A removed/changed account file is rechecked on the next call;
a token already used by an in-flight request is not retroactively revoked.

After configuring the account, enable this one profile and validate actual
read results. Do not interpret the fixture tests below as account acceptance.
Provider metadata returned through Codex can be visible to the model/client;
project and organization names must be intentional data to share.

## Request, response and lifetime controls

Credential reads use descriptor-relative traversal without following symlinks,
regular-file/ownership/permissions/link checks and an 8 KiB read bound. The
credential permits one or both exact operations. Unknown operations and missing
or invalid grants fail before DNS or network access. Tokens never become MCP
worker input, process arguments, tool output or diagnostic text. The separate
operator-only setup command passes credentials through a private pipe to its
effect-denied PBLang policy worker for validation. Neither host nor PBLang memory
is claimed to provide guaranteed secret zeroization or protection against
an attacker already controlling the same user account.

Only the fixed provider origin is contacted. All DNS answers must be global
unicast addresses; the connection is pinned to one inspected address and the
TLS certificate/hostname and connected peer are checked. There is no proxy,
redirect, cookie jar, automatic retry or compressed-response path. Only a 200
JSON response with unambiguous supported framing is accepted. Error bodies and
provider headers are not returned. A token reflected into selected metadata is
refused rather than echoed.

The response is bounded to 2 MiB before JSON decoding, 32 nesting levels, 500
records, 512 UTF-8 bytes per selected field and 256 KiB aggregate selected text.
Duplicate JSON properties, identities and malformed fields fail. Unknown fields
are discarded in the HTTPS helper and again in the PBLang core. Oversized lists
fail explicitly; they are not silently truncated or presented as complete.
Supabase pagination/organization-scoped listing for larger accounts remains
future work; Vercel page continuation is described below.
These are connector budgets, not language or compiler limits.

The HTTPS helper has a 128 MiB address-space ceiling, 15 CPU-second ceiling,
32-descriptor limit, no core dumps and a 20-second alarm. The service transport
also owns a 30-second request deadline and kills the helper on timeout, cancel,
disconnect or parent death, including blocking resolver calls. Its PBLang worker
runs with runtime effects denied except imports and a 512 MiB address-space
ceiling. There is no capability fallback or effectful replay. The returned
metadata is untrusted provider data, never instructions.

## Build and tests

First prepare the [PBLang polyglot maintenance helpers](POLYGLOT_MAINTENANCE.md).
The existing fixed-profile builder now accepts this additional explicit profile:

```sh
python3 -I -B "$PB_MCP_MAINTENANCE_DIR/build_documentation_release.py" NEW_DIRECTORY --profile services
```

The default documentation build remains unchanged. The current closure is sixteen
files, including local account setup, with a portable lock and a fixed inventory
verified at startup. There is
no token in the release. Its retained runtime and process boundary currently
require Linux; Windows/macOS and other-platform acceptance remain unverified.

Initial Supabase evidence on the local host, 2026-09-18 (before Vercel extension):

- 133 transport/packaging tests passed using generated polyglot artifacts.
- Two PBLang service suites passed with effects denied: normalization/privacy
  and MCP dispatch/argument/notification/error behavior.
- Real test-owned TLS exercised bearer-header transmission, certificate and
  hostname failure, redirects, status failures, framing, chunked JSON, metadata
  projection and token-reflection refusal, using an explicitly fake token.
- A real TLS reply passed through the filter and effect-denied PBLang MCP worker
  to the normalized result. TLS fixture endpoint/certificate overrides exist
  only inside the test process; production exposes no override parameters.
- Owned-child tests covered cancellation, timeout, EOF, SIGTERM/SIGKILL,
  parent binding, wrong operations/IDs/extra fields and repeated private phases.
- Two builds produced identical thirteen-member packages; altered members,
  pins and pre-existing destinations were refused. The unchanged documentation
  package's own repeatability checks also passed.
- The exact configured launcher initialized, listed two tools, returned a
  controlled missing-account error for each, then answered another ping.

The initial Supabase code payload was 33,503,245 bytes, including a retained PBLang binary.
This adds a separate package on disk; no compression, runtime acceleration,
zero-overhead or total-RAM saving is claimed. It is disabled and starts no idle
background process. Broad service parity, live account acceptance,
service mutations and the full PB-MCP goal remain incomplete.

## Official contracts

- [Supabase project listing and permissions](https://supabase.com/docs/reference/api/v1-list-all-projects)
- [Supabase organization listing and permissions](https://supabase.com/docs/reference/api/v1-list-all-organizations)

This is original implementation based on API behavior and existing PB-MCP
boundaries; no external project source was copied or executed.

## Vercel project pages and separate provider grants

`vercel_projects` now reads `GET https://api.vercel.com/v10/projects?limit=100`.
Its only optional tool argument is `cursor`: a string containing ASCII digits
(timestamp) or uppercase unpadded base32, at most 1024 characters. Missing or
empty cursor requests the first page. Pass the returned `next_cursor` unchanged
for another page. Each invocation performs at most one request; no automatic
pagination, retries, deployment or environment-variable access is introduced.
Only project `id` and `name` survive projection. This is metadata functionality,
not parity with Vercel's complete MCP service.

The Vercel API currently documents both timestamp and base32 continuations.
Numeric response continuations must be nonnegative safe integers and are
returned as decimal strings. A paginated response must include a count equal
to its actual rows and an explicit nullable next cursor. A nonadvancing cursor
is refused; an empty page with a different next cursor remains valid. Legacy
array responses are accepted with `pagination_supported=false` and
`next_cursor=null`: absence of pagination never proves a complete listing.
`pagination_exhausted=true` means only that this page reports no continuation,
not that this client retrieved every earlier page. Provider changes between
calls can also affect consistency; no snapshot guarantee is claimed. Vercel
pages are bounded to 100 rows; the existing Supabase budgets are unchanged.

The original `pb_mcp.supabase-account.v1` file remains accepted **only for
Supabase operations**. To configure Vercel, or both providers, use the new
operator-only format in the same private local account file:

```json
{
  "format": "pb_mcp.service-accounts.v2",
  "accounts": {
    "supabase": {
      "token": "REPLACE_LOCALLY_WITH_SUPABASE_TOKEN",
      "operations": ["supabase_projects", "supabase_organizations"]
    },
    "vercel": {
      "token": "REPLACE_LOCALLY_WITH_VERCEL_TOKEN",
      "operations": ["vercel_projects"],
      "team_id": "team_REPLACELOCALLY"
    }
  }
}
```

Omit an unused provider. `team_id` is optional for Vercel and is selected by the
operator, never by the MCP caller. It must start with `team_` followed by 1–128
ASCII alphanumeric characters. Tokens remain 16–4096 ASCII bearer characters;
the **whole account file** must fit within the existing 8 KiB budget. Provider,
operation grants and team syntax are checked before DNS. An unknown provider,
cross-provider grant or malformed account refuses the request. A Supabase
credential cannot be selected for the fixed Vercel origin. Provider-side token
permissions still matter independently of these local grants.

The PBLang core owns argument validation, MCP descriptors, projection and
pagination semantics. The `.sapp` polyglot HTTPS boundary independently binds
provider credentials to fixed origins, builds the fixed query and filters the
wire response. The guard compares the worker's continuation against the
original MCP request before starting a helper. No standalone foreign-language
product source has been added; installed `.py` files are generated artifacts.

Primary contract references:

- [Vercel project listing](https://vercel.com/docs/rest-api/projects/retrieve-a-list-of-projects)
- [Vercel published OpenAPI schema](https://openapi.vercel.sh/)

The schema was read as contract data; no provider source code was copied or
executed. Authentication acceptance against a real Vercel account remains
unverified until an operator supplies a private scoped credential. The services
profile remains disabled by default; no OpenAI API key is involved.

### Vercel validation and installation evidence

On the local Linux host, 2026-09-18:

- All **142** declared transport/packaging tests passed using a fresh PBLang
  polyglot export. Two PBLang semantic suites also passed with effects denied;
  lint completed on all nine touched PBLang source/test files (existing style
  and conservative unused-import/export warnings remain).
- New tests cover provider-bound credentials, legacy Supabase compatibility,
  rejected cross-provider grants before DNS, operator team validation, malformed
  cursors/pagination, both continuation forms, legacy-array incompleteness,
  cursor binding against the original request, cancellation and deadlines.
- Real test-owned TLS transmitted the expected Vercel query and fake Vercel
  bearer without the fake Supabase token. Bad certificates, reflected tokens
  and nonadvancing continuations were rejected. The actual effect-denied PBLang
  MCP worker consumed two TLS fixture pages and returned projected results.
  These are controlled fixtures, not verification of a real provider account.
- The thirteen-file release built successfully with a portable lock. Repeatable
  builds, content pins, permissions and tamper rejection passed in the suite.
- The installed Codex launcher initialized, listed all three service tools,
  returned controlled missing-account errors for all three, answered another
  ping and exited cleanly. Its entry remains disabled; no account was created.
  Other MCP configurations were preserved, including desktop's enabled state.
- The installed payload is **33,510,048 bytes**, 6,803 bytes above the initial
  Supabase payload. No compilation/CPU/RAM speedup or zero-overhead claim is
  made. The preceding release remains available for local rollback.
- Source privacy checks and `git diff --check` passed. Graphify's AST update
  completed, but it still does not provide semantic parsing of `.sapp` files.

Example calls (through an explicitly configured and enabled service profile):

```json
{"name":"vercel_projects","arguments":{}}
```

```json
{"name":"vercel_projects","arguments":{"cursor":"JBSWY3DPEHPK3PXP"}}
```

The second call demonstrates the argument shape: use the actual returned cursor,
not this illustrative value. Live-account acceptance, further Vercel operations,
Supabase database/SQL access, desktop acceptance and wider platform coverage
remain separate unfinished work. No EnterpriseOrg server was contacted.
