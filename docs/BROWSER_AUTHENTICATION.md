# Optional origin-bound browser bearer account

The isolated browser profile can use one operator-configured bearer account.
This adds no public tool argument or tool: the six locally granted browser
tools keep their existing schemas. Anonymous operation remains the default.
Cookies, login forms, OAuth, POST, uploads and personal browser profiles are
not implemented by this feature.

The local launcher accepts one `--account=/absolute/private/account.json` flag,
in addition to explicit `--origin=https://example.org` grants. The private JSON
has exactly `format`, `origin`, `token`; `format` is
`pb_mcp.browser-bearer.v1`, and `origin` is an exact canonical approved HTTPS
origin without a path, query, fragment or trailing slash. Token input is 16–4096
ASCII characters drawn from letters, digits, dot, underscore, tilde, hyphen and
equals. The account file is at most 8192 bytes. Do not put a real token in chat,
tool arguments, source, command-line arguments or client configuration.

The file must be a regular, single-link file owned by the current user, mode
0600, inside a current-user-owned 0700 directory. Descriptor-relative traversal
rejects symlinks, including parent aliases, and `..`. Duplicate JSON properties,
extra fields, FIFOs, hardlinks, permissive modes and unapproved origins fail
closed. The browser package pin is checked before reading the account.

The account's origin is bound for the lifetime of the connection. Before each
resource fetch the private child reopens and validates the account, so deleting
it, changing permissions, or changing its origin refuses subsequent fetches.
Replacing the token for the same origin supports rotation. An already admitted
request can still have sent the old token; deletion is not retroactive revocation
at the provider. Revoke the credential there when necessary.

Only requests to that exact HTTPS origin receive `Authorization: Bearer …`.
Another approved origin receives no Authorization header. Redirects are admitted
individually; an authorization header is never copied to the redirect target.
The token is not passed to the browser/page, inherited environment or child
command line. Page-supplied headers and cookies remain ignored. DNS/public-IP
validation, TLS verification, cancellation, resource limits and decompression
checks continue to apply. The token is read in the temporary PBLang polyglot OS
boundary; public orchestration and result policy remain PBLang.

Exact literal token reflections in response-header values or decoded response
bodies are refused before browser delivery. This is **not** a general secret
exfiltration defense: a malicious token recipient can encode a token or send it
elsewhere. Trust the configured service, use appropriately limited credentials,
and approve only required origins. Approved pages/scripts can interact with
other approved origins; origin grants are not separate security compartments.
Authenticated page content can be returned to the AI client/provider. A GET-only
client cannot guarantee that an arbitrary remote server performs no mutation.

Configured sessions add `credentialed_attempts` and `credentialed_successes` to
network summaries. `credentials_forwarded` is true after a successfully verified
credentialed response, false with no credentialed attempt, and null when an
attempt failed before the transport could establish the outcome. These counters
do not contain credentials or account paths and do not authorize automatic retry.

## Validation and scope

The focused tests cover real test-owned TLS, exact-origin Authorization,
cross-origin omission, token rotation, invalid TLS, deletion, malformed/private
file rules, pre-network refusals and literal reflections including gzip bodies.
A real isolated Chromium/MCP scenario opens a protected fixture, checks returned
content/counters, closes the page, removes the account, verifies failure and then
checks that ping still works. Only synthetic credentials are used.

The stable run passed 226 transport/release tests, 32 real Chromium scenarios
and five native browser suites in a clean portable package. A direct run of
the existing protocol-image test in the unrelated dirty source workspace
failed; the identical test passed in the built package with its portable
dependency lock. The dirty lock was preserved. The real local Codex client
discovered all six browser tools from the installed package; discovery does
not establish a model-issued tool call or a real provider login.

Installation does not create an account or enable authentication automatically.
No real provider-account acceptance or throughput/RAM improvement is claimed.
Same-user/root compromise, publisher authentication, credential encryption at
rest and account-management UI remain outside this feature's verified scope.
