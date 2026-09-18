# Desktop acceptance against an installed package

The desktop verifier can now test the exact bytes of an already installed,
externally pinned desktop release. This closes the gap between testing a newly
built package and testing the package selected by a local client configuration.
It does not by itself prove that Codex discovered the tools or that the operator
approved control on the personal desktop.

First prepare the [PBLang polyglot maintenance helpers](POLYGLOT_MAINTENANCE.md).
Run from the PB-MCP checkout:

```sh
python3 -B "$PB_MCP_MAINTENANCE_DIR/verify_desktop_launch.py" \
  --installed-release /absolute/installed/release \
  --manifest-pin EXTERNAL_SHA256_PIN
```

Both arguments are required together. Take the pin from the existing trusted
local client configuration, not from an untrusted package's own claims. Without
these options the previous behavior, building and checking a fresh package,
remains available. No OpenAI API key is involved.

## Verification and isolation

The validator is extracted from the reviewed PBLang polyglot source checkout.
It checks the installed package's external manifest pin, closed inventory,
permissions, ownership, member sizes and hashes before any installed Python
module is imported. It then makes an independent temporary copy and verifies
both the copy and the original again. Existing output directories, symlinks and
destinations inside the original package are refused. Copied files have separate
inodes; cleanup thaws only the owned copy, never the installed source.

The copied release runs on a fresh authenticated Xvfb display with TCP disabled.
The verifier creates only synthetic enrollment and target windows. The personal
screen, local enrollment code and live UI are not used. This also prevents
process enumeration for the copied release from confusing the operator's own
existing enrollment process with a test child.

Checks exercise actual PBLang/GTK/PBRemote code: enrollment Cancel, mismatch and
Save, MCP initialization and six-tool discovery, denied capture before sharing,
local synthetic approval, keyboard press/release delivery, event quota, PNG
capture, event-only audit privacy, Stop and signal cleanup. The contained
service checks cgroup membership, denied IP sockets and control writes, hidden
user bus, read-only root/cgroups, bounded temporary mounts and cleanup on client
or supervisor loss. The original installed inventory is reverified after the
run. Test screenshots and codes exist only in the disposable test workspace.

The fixed service can admit only one session for the owning account. Tests
refuse an existing session; they never replace or stop an unrelated session to
make room. The test manager environment explicitly addresses only the owning
account's local user bus. A failed/incomplete state query is reported as
unavailable, not misclassified as an existing session or as permission to start.

This is controlled installed-byte acceptance on the current host. It is not
personal-desktop acceptance, universal operating-system support, a publisher
signature, or protection against a compromised owning account/kernel/X server.
A malicious owner racing file replacement is outside the existing install trust
boundary. Copying the release adds temporary disk and verification I/O; no
performance improvement or zero-overhead claim is made.

## Setup failure feedback

The contained desktop entry now checks enrollment file metadata before
submitting its transient service. If the file is missing, it explicitly asks
for creation of a local code in the enrollment window, and warns against sending
the code in chat. The diagnostic contains no personal path or credential.
Invalid file type, ownership, mode, hard-link count or size still fails closed.
This preliminary check reads no credential contents and grants no authority.
The contained launcher retains its original full credential read/validation
immediately before starting a session; metadata success is not proof of a valid
code, and concurrent removal/replacement can still make startup fail.

At the start of this verification, the local Codex desktop configuration was
enabled but no local code existed. The enrollment window was opened for the
operator. No code is generated, copied into chat or approved automatically.
The local configuration's enabled state is preserved independently of whether
the operator has completed enrollment.

## Current evidence, 2026-09-18

- All 152 declared transport/packaging tests passed from a fresh polyglot export.
  Ten new checks cover snapshot fidelity/non-execution/source preservation,
  failure cleanup, paired arguments, enrollment metadata and missing-code
  diagnostics, and local manager state/error handling. Five touched PBLang
  source/test wrappers passed lint with existing conservative export warnings.
- The previously installed 75-file package passed full native acceptance in an
  independently verified snapshot. Its original hashes/permissions remained
  valid and its live enrollment window was not touched by those tests.
- The new 75-file candidate then passed the same enrollment, direct-launch,
  contained-service and client-disconnection acceptance. Its exact tested bytes
  were installed with a new external local pin and private rollback backup.
  The operator's desktop enabled state and all other MCP settings were preserved.
- The exact updated configured launcher, with enrollment still absent, exited
  with the specific setup instruction and no MCP output or personal paths.
  The desktop user service remained not found with no main process: missing
  enrollment did not start a service or desktop worker.
- The local enrollment window closed without creating a code. Personal-desktop
  approval and actual tool calls from Codex remain **unverified**. Successful
  synthetic approval is not substituted for the operator's consent.
- New payload size is 34,600,649 bytes, 920 bytes above the preceding installed
  payload. The old release is retained for rollback. Native stop observations
  were 54.2 ms for contained main-process SIGKILL and 72.3–89.2 ms for the four
  client-disconnection cases. These are observations, not deadline guarantees.
- In five warm verification samples after two warmups, median isolated verifier
  time was 43.06 ms and peak RSS median was 18,212 KiB. The relay alone used
  18,952 KiB RSS. These are limited measurements, not a before/after speedup,
  complete-session resource profile or zero-cost claim.

Source/privacy checks and `git diff --check` passed. Test-owned processes and
scratch packages were removed. Graphify refreshed its AST graph; `.sapp`
semantic coverage is still not provided by that analyzer. No EnterpriseOrg server,
real provider account, personal screenshot or personal credential was used in
these acceptance tests. Full desktop/platform and original PB-MCP scope remain
unfinished.

## Subsequent local enrollment and configured-launcher check

On 2026-09-18 the operator completed the reopened local enrollment window.
Completion was checked by exit status and credential-file existence only;
the operator's code was not read into the test transcript or source tree.

The exact currently configured Codex desktop command then completed MCP
initialization, listed six tools and successfully answered
`pbremote_desktop_status`. No capture or input request was sent. Client EOF
produced exit zero with no trailing output or diagnostics. The user service
was subsequently absent with `MainPID=0`.

This removes the missing-enrollment blocker. It is a direct test of the
configured launcher, not a tool invocation by the Codex model. Actual-client
capture/input acceptance and the operator's separate local consent remain
unverified. Creating the local PB-MCP code does not grant root privileges or
approve desktop control.
