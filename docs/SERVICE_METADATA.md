# Supabase metadata MCP profile

The PBLang service profile implements two authenticated read operations:

| Tool | Fixed provider endpoint | Returned fields |
| --- | --- | --- |
| `supabase_projects` | `GET https://api.supabase.com/v1/projects` | id, name, organization_id, region, created_at, status |
| `supabase_organizations` | `GET https://api.supabase.com/v1/organizations` | id, name |

Both accept an empty arguments object. PBLang owns MCP dispatch, validation and
result projection; the temporary HTTPS/process/credential boundary is PBLang
polyglot code. It is not a Supabase database driver or a replacement for the
provider's complete MCP catalog. SQL, keys, database configuration, deployments,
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
Create the account file locally, outside chat, shell command history, project
source and reports. Its contract is:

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
other software. OAuth enrollment, refresh and rotation automation are not yet
implemented. A removed/changed account file is rechecked on the next call;
a token already used by an in-flight request is not retroactively revoked.

After configuring the account, enable this one profile and validate actual
read results. Do not interpret the fixture tests below as account acceptance.
Provider metadata returned through Codex can be visible to the model/client;
project and organization names must be intentional data to share.

## Request, response and lifetime controls

Credential reads use descriptor-relative traversal without following symlinks,
regular-file/ownership/permissions/link checks and an 8 KiB read bound. The
credential permits one or both exact operations. Unknown operations and missing
or invalid grants fail before DNS or network access. Tokens never become PBLang
worker input, process arguments, tool output or diagnostic text. Python memory
is not claimed to provide guaranteed secret zeroization or protection against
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
Pagination/organization-scoped listing for larger accounts remains future work.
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

The default documentation build remains unchanged. The new closure is thirteen
files with a portable lock and a fixed inventory verified at startup. There is
no token in the release. Its retained runtime and process boundary currently
require Linux; Windows/macOS and other-platform acceptance remain unverified.

Evidence on the local host, 2026-09-18:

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

Installed code payload is 33,503,245 bytes, including a retained PBLang binary.
This adds a separate package on disk; no compression, runtime acceleration,
zero-overhead or total-RAM saving is claimed. It is disabled and starts no idle
background process. Broad service parity, live account acceptance, Vercel,
service mutations and the full PB-MCP goal remain incomplete.

## Official contracts

- [Supabase project listing and permissions](https://supabase.com/docs/reference/api/v1-list-all-projects)
- [Supabase organization listing and permissions](https://supabase.com/docs/reference/api/v1-list-all-organizations)

This is original implementation based on API behavior and existing PB-MCP
boundaries; no external project source was copied or executed.
