# Local service account setup

The services release includes an operator-only command for creating, replacing
and removing Supabase/Vercel credentials. PBLang owns account validation, read
grants and team-preserving replacement. The terminal, private files and process
boundary are generated from `transport/services_setup.sapp` using PBLang polyglot.
There is no account-management MCP tool, network request, OAuth flow or automatic
change to Codex settings. No OpenAI API key or root password is needed.

## Use

Use the installed services release and manifest pin from the local Codex
`pb-mcp-services` entry. `PB_SERVICES_RELEASE` denotes its release directory;
`PB_SERVICES_PIN` is its SHA-256 pin. These values are not credentials.
The configured account path is normally `$HOME/.config/pb-mcp-services/account.json`.

```sh
python3 -I -B "$PB_SERVICES_RELEASE/transport/services_setup.py" "$PB_SERVICES_PIN" "$HOME/.config/pb-mcp-services/account.json" status
python3 -I -B "$PB_SERVICES_RELEASE/transport/services_setup.py" "$PB_SERVICES_PIN" "$HOME/.config/pb-mcp-services/account.json" set supabase
python3 -I -B "$PB_SERVICES_RELEASE/transport/services_setup.py" "$PB_SERVICES_PIN" "$HOME/.config/pb-mcp-services/account.json" set vercel
python3 -I -B "$PB_SERVICES_RELEASE/transport/services_setup.py" "$PB_SERVICES_PIN" "$HOME/.config/pb-mcp-services/account.json" remove vercel
```

Run as the owning non-root Linux user in a foreground terminal. Its private
account directory must already exist with mode 0700. The command verifies the
installed release before opening the form. Tokens and optional team IDs are
entered without terminal echo; never put them into the command line or chat.
The command displays only provider names, permitted operations and whether a
team restriction exists. Enter `save` to publish, or cancel with another answer
or Ctrl-C. The original terminal settings are restored on ordinary completion,
handled errors and handled termination; uncatchable termination is outside this
guarantee. Each terminal prompt has a ten-minute deadline and bounded input.

For Supabase, choose projects, organizations or both. For Vercel, explicitly
choose projects, deployments or both; existing project-only grants do not widen
automatically. A blank team
answer **preserves the existing team** during token replacement. A new team ID
changes the restriction; `-` explicitly removes it. Local read grants do not
reduce the token's authority in other software. Use appropriately restricted
provider credentials. Removing a local credential does not revoke it at the
provider, cancel an already-started request or erase filesystem history.

`status` requires no terminal, opens no write lock and creates no account.
Removing one provider preserves the other. Removing the last provider unlinks
the account file. Legacy Supabase v1 files are accepted and subsequent writes
use the v2 provider-separated format. The file must fit within 8 KiB, including
both providers; tokens are individually limited to 4096 ASCII bearer characters.
These are credential-envelope budgets, not language/compiler limits.

## Publication and failure behavior

The directory and account are checked through descriptors without following
symlinks. Accounts must be ordinary owner-only 0600 files with one link. A
persistent empty 0600 `.account-management.lock` serializes cooperating setup
commands; another active setup fails immediately. This is not a compare-and-swap
guarantee against malicious or noncooperating processes running as the same user.

Before publication, the bounded candidate is written to a new private temporary
file, synchronized and validated using the actual service credential reader for
every requested grant. The reviewed original is checked again. Detected changes
or validation/write failures leave it untouched, and owned temporary files are
removed. First creation uses a no-overwrite link, followed by removal of the
temporary name; a simultaneous reader can briefly refuse the two-link state.
Replacement uses an atomic rename. Readers never receive a partially written
candidate. Parent-directory synchronization follows publication.

If synchronization fails after publication, the new state may already exist.
The error explicitly asks the operator to inspect status before retrying; there
is no automatic retry or rollback that could overwrite a later operator change.
The empty lock remains after cancellation and removal. No credential backups
are created by the command. Credentials remain plaintext in the private file
and in the operator process/private PBLang policy worker memory; guaranteed
zeroization and protection from a compromised owning account are not claimed.

The private policy worker receives a bounded 16 KiB frame and returns at most
12 KiB. Runtime effects are denied except imports. It has a 512 MiB virtual
address-space ceiling, five CPU seconds, 32 descriptors, disabled core dumps
and an output deadline. Virtual address space is not measured physical RAM.
This separate worker is never the public MCP dispatch worker.

## Activation and evidence

Saving an account does not enable the services profile. Activation is a separate
local client setting; real provider reads must then be verified with deliberately
shareable metadata. OAuth, token refresh, provider-side revocation and full
Supabase/Vercel MCP parity remain outside this implementation. ChatGPT connection
remains deferred. Linux is the currently tested host; other operating systems
have not passed this command's acceptance tests.

The 2026-09-18 fresh polyglot test run passed 219 transport/packaging tests,
including ten account-setup tests. These cover real PBLang policy execution,
legacy migration, preservation of grants/providers/team restrictions, malformed
inputs, private paths and links, concurrent writers, failed publication and
post-publication synchronization failure. Temporary real terminals exercise
hidden input, cancellation, creation, rotation and terminal restoration with
fake credentials. The candidate built with sixteen pinned files and a real
Codex client discovered its three service tools without creating a model thread
or calling a service. These tests do not prove access to a real provider account.

The exact sixteen-file release was installed and reverified with manifest pin
`fbc2ca640ccd323bc9583a02cb4944edb40ab4504b720aeed5defce6aef129a3`.
Its code payload is 33,530,996 bytes, 18,849 bytes above the previously installed
services payload. The preceding release is retained for rollback, so this
installation consumes another full package on disk. All other client settings
were preserved and the services entry remains disabled without an account.
The exact installed launcher initialized, listed three tools, refused all three
missing-account calls and the nonexistent setup tool, then answered ping and
exited cleanly. Fresh real Codex discovery took 0.246 seconds. This did not make
a model call, use a provider account or prove discovery in an already-running
conversation whose tool inventory has not refreshed.

### Resource measurement

[Raw status samples](../bench/results/2026-09-18-service-setup/status.json) record
two warmups followed by seven fresh process executions of the installed command
with the account absent. Use `/usr/bin/time -f '%U %S %e %M'` before the `status`
command above to reproduce user CPU, system CPU, elapsed seconds and maximum
RSS in KiB. Preserve the workload and record all samples; do not create a
credential just for this measurement. Output was checked for the exact empty
status and neither an account nor a lock file was created.

Median elapsed time was 0.09 seconds, CPU time 0.08 seconds and maximum RSS
24,684 KiB. Nearest-rank p95 values were 0.09 seconds, 0.09 seconds and
24,748 KiB respectively; with only seven samples this percentile is simply
the maximum observation. Timer resolution is 0.01 seconds. The RSS statistic
reflects the largest individual process, not aggregate simultaneous memory.
This is an absolute cost measurement of the new operator command, not a
before/after performance improvement or measurement of interactive token entry.
Account setup adds no per-request MCP call; its three package members add
startup inventory-verification I/O. No zero-overhead claim is made.

The [deployment-read extension](VERCEL_DEPLOYMENTS.md) adds a fourth service tool
and separate optional Vercel grant. Its latest evidence supersedes the historical
three-tool inventory above; the services profile remains disabled pending local
account configuration and activation.
