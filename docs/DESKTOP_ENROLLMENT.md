# Local desktop enrollment

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

The PBLang enrollment window creates a new code for local PB-MCP desktop
approval. It never starts a desktop worker, captures the screen, injects input,
grants a lease or accepts MCP requests. Creating a code and approving an actual
desktop request are separate operations. Use a new PB-MCP code, never an account
password, and enter it only in the local window, not in chat or client settings.

`src/desktop_enrollment.sapp` owns confirmation, validation, foreground admission
and the secret-free presentation state. `src/desktop_enrollment_gtk.sapp` builds
two masked fields, Save and Cancel using the shared PBLang GTK facade. Both
fields are cleared after every Save attempt. A successful submission cannot be
sent twice while waiting for the local host's acknowledgement. Window close,
hide/minimize and unexpected messages terminate setup. Lost foreground disables
Save. These are local window observations, not proof of human presence against
other software controlling the same account.

`transport/desktop_enroll.sapp` is the temporary file/process boundary. It verifies
the frozen release against the external local pin and launches only the fixed
PBLang enrollment entry on a private inherited Unix socket. The code is never
an argv/environment value, MCP message or printed diagnostic. The host validates
the private message again: exact properties, real boolean foreground flag,
matching text constraints and a 4 KiB pre-decoding frame limit. While waiting for UI messages, missing heartbeat
after five seconds, incomplete framing after five seconds or ten minutes of
setup closes the window without automatic retries. These are setup-session
limits, not general PBLang program limits. Publication uses synchronous OS
writes/fsync and does not impose a hard deadline on a stalled filesystem.

Codes must contain at least eight characters and at most 256 UTF-8 bytes, with
no leading/trailing whitespace or ASCII controls/DEL. Both fields must match
exactly; Unicode normalization is not applied. The local control directory must
already exist as an owner-only directory (0700), without symlink indirection.
Existing enrollment is refused before opening the window and again atomically
when publishing the result; existing files, directories and symlinks are never
overwritten. Two competing attempts can publish only one code.

The host writes a random, exclusive temporary file through a directory
descriptor, sets mode 0600, writes and syncs it, then publishes by a non-replacing
hard link and removes the temporary name. The final file is complete and has
one link. Unpublished files are removed on handled failures. A directory-sync
failure or lost acknowledgement after publication can leave a complete code:
Save may have succeeded even if the window closes unexpectedly. A new attempt
will preserve that enrollment. Cancellation before Save creates no credential;
cancellation cannot undo a save already committed.

The current master-control runtime compares a plaintext nonce, so the code is
stored unencrypted in the owner-only `.pb_master_control_unlock` file. This does
not protect it from the owning user, administrator or a compromised account.
No secure-erasure, encrypted-keystore, publisher-signature or absolute-safety
claim is made. Stronger credential storage and OS isolation remain open work.

## Local entry and validation

After assembling a frozen release, the local setup entry is:

```text
/usr/bin/python3 -I -B <release>/transport/desktop_enroll.py <external-pin> <control-directory>
```

Only the pin and directory appear in the command; the code is entered in GTK.
The bootstrap trusts Python and the installed launcher/enrollment scripts, then
validates the complete runtime/guard/UI/native inventory. This has the same
owning-account and system-library trust limits as the desktop launcher.

`python3 -I -B "$PB_BOOTSTRAP_DIR/bootstrap_unnamed.py" "$PB_MCP_MAINTENANCE_DIR" --run-tests` covers private
file permissions, UTF-8/size/control bounds, no replacement, concurrent saves,
failed writes/syncs, expiry/cancellation and malformed/oversized private frames.
`python3 -B "$PB_MCP_MAINTENANCE_DIR/verify_desktop_launch.py"` additionally exercises the actual
PBLang window on a private authenticated Xvfb display: Cancel, mismatch, cleared
fields, successful retry, existing-code preservation, then use of the newly
created code for real X11 input/capture through the normal desktop launcher.
It verifies no desktop worker exists during setup and that temporary processes
and files are cleaned. Synthetic codes and displays are used throughout.

The local package is installed with a separately stored inventory pin and a
`pb-mcp-desktop` Codex registration. Its current operator-selected enabled state
is preserved; enabling it does not create a code or approve desktop control. Existing Codex settings were
preserved with a private backup. User enrollment happens only in the local
window; neither installation nor a successful save enables that registration.
Actual Codex-client desktop acceptance still requires its separate check.
The contained service has passed isolated native tests; see the current
[installed-package acceptance](DESKTOP_INSTALLED_ACCEPTANCE.md). The existing seven offline Codex tools require no OpenAI API key and
remain unchanged. No tunnel or EnterpriseOrg deployment is involved.
