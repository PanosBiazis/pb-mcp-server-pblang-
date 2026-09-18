# Verified local desktop launcher

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

Status: release assembly, external inventory pinning and a fixed Linux x86_64
launcher are implemented. Whole-process tests use real PBLang/GTK/PBRemote on a
private authenticated Xvfb display. [Local enrollment](DESKTOP_ENROLLMENT.md) now
passes integrated tests. Actual Codex-client desktop acceptance remains pending. Existing offline tools are unchanged; no API key, listener,
tunnel, EnterpriseOrg server or external deployment is involved.

## Release and process boundary

`tools/build_desktop_release.sapp` is temporary OS release tooling. It copies the
literal import closure of the PBLang desktop worker/operator, builds the fixed
GTK C ABI adapter and invokes PBLang's `tools/pblock.sapp` after each bootstrap
build. Computed imports require explicit support and are rejected. Sources are
read only; locks and build outputs are created in a temporary workspace. The
result is a new owner-only release with repository-relative dependency paths,
an exact SHA-256/size inventory and read-only files/directories. Existing
destination directories are never replaced. No source tree is bulk copied.

`transport/desktop_launch.sapp` handles fixed Linux files, environment, pipes,
sockets and process lifetime. All tool, UI and approval policy remains PBLang.
Before loading the guard, runtime or native adapter it verifies the inventory
against an SHA-256 pin supplied by the local client configuration, outside the
release directory. Missing/extra members, writable/shared files, symlinks,
hardlinks, invalid sizes/digests and unsupported platforms fail closed. The
manifest is limited to 1 MiB, inventory to 4096 files, each member to 128 MiB
and total declared bytes to 256 MiB. File metadata bounds precede content reads;
member hashes are computed in 64 KiB chunks without retaining complete files.

This detects changes relative to the external local pin. It is not a publisher
signature, rollback policy, protection from a compromised owner/kernel or
descriptor-bound execution against an adversarial same-user file replacer.
The launcher itself, Python, prlimit, compiler and system GTK/X11 libraries are
trusted bootstrap/system boundaries. Install ownership and the external pin
must be protected. The assembled runtime is still the retained native runtime.

The launcher accepts only the inventory pin and a local enrollment directory.
It selects fixed worker/UI entries; MCP cannot select a command, working
directory, transport, environment or private socket. It admits local X11
displays and owner-private authority files only. Arbitrary environment variables,
GTK modules, remote D-Bus addresses and shell commands are not inherited.
An optional owner-private runtime directory supplies a local D-Bus path for GTK;
otherwise autolaunch is prevented. Accessibility with a real session bus is
not covered by the private-display tests.

The local enrollment directory must be mode 0700 and contain a regular,
single-link `.pb_master_control_unlock` file, mode 0600. The current profile
accepts 8–256 non-control Unicode characters within 257 UTF-8 bytes, including
an optional trailing newline. The secret is never a CLI argument, environment
value, MCP property or printed diagnostic. A bounded copy exists in an owner-only
temporary session directory and is removed after worker/UI termination. This
is not secure deletion or protection from other processes of the owning user.

The worker is forced into `PB_MASTER_CONTROL_AUDIT=events`, omitting private
action details from memory/disk audit records. Event-only audit files are also
session-temporary. The original enrollment is preserved. No credentials are
created or approvals granted automatically by the launcher.

The UI receives one end of a private Unix socket as stdin; the parent immediately
closes its duplicate. UI death therefore closes the guard's operator channel.
MCP uses separate input/output pipes. Normal Stop, UI loss, client EOF and
handled SIGTERM/SIGINT/SIGHUP unwind worker/UI cleanup; the leader is not reaped before
its process group is killed. No worker restart or effect replay occurs.

The supervisor uses a 512 MiB soft address-space limit, with a 1.5 GiB hard
ceiling so the fixed GTK child can select its profile. The worker keeps its
768 MiB profile. Core dumps are disabled. These are session admission settings,
not PBLang compiler or general program limits. SIGKILL of the supervisor,
deliberately escaping descendants, aggregate disk quotas and stronger OS
containment are not provided by this direct entry. The new
[contained service entry](DESKTOP_SERVICE.md) adds cgroup lifetime, private
namespaces and bounded temporary mounts; consult its tested scope and limits.

## Reproduce

```sh
python3 -B "$PB_MCP_MAINTENANCE_DIR/build_desktop_release.py" /absolute/new/release-directory
python3 -I -B "$PB_BOOTSTRAP_DIR/bootstrap_unnamed.py" "$PB_MCP_MAINTENANCE_DIR" --run-tests
python3 -B "$PB_MCP_MAINTENANCE_DIR/verify_desktop_launch.py"
```

The build returns inventory hash, file count and total bytes. An embedding
client must persist that hash outside the release, and start the fixed launcher
using `/usr/bin/python3 -I -B` with separate stdin/stdout pipes. Python isolated
mode is required to avoid unrelated import paths. Starting a local plugin does not require an
OpenAI API key. Enrollment must happen locally; do not put an unlock code in
chat, a shell command line, a repository or a client configuration.

The integration test constructs a fresh frozen release and synthetic enrollment,
starts an authenticated Xvfb server with TCP disabled, and controls only its own
target window. It exercises MCP initialization/discovery, denied capture before
consent, local nonce/review approval, exact keyboard press/release delivery,
one-event quota, post-approval screen consent and actual PNG delivery. It checks
event-only audit privacy, Stop, handled launcher SIGTERM/SIGHUP, process/session cleanup
and unchanged release inventory after execution. Release-verification measurements
use two warmups and five fresh verifier processes. They exclude active image
validation and do not establish speedup, whole-session RSS or universal parity.

The stable slice passed 41 Python transport/release tests, 16 real-worker
transport scenarios, the three full launcher sessions (Stop/SIGTERM/SIGHUP),
six master-control/input/audit PBLang suites and 15 emulator suites. In the final
clean launcher run, Stop completed in 121.9 ms; this is an observation, not a
deadline guarantee. PBLang lint completed with pre-existing analyzer/style
warnings. The temporary release contains 69 files, about 33 MiB, and its inventory
remained unchanged after execution. The original working-tree locks and unrelated
changes are preserved; the PBLang commit uses the lock generated in the clean
verification checkout.

## Buffered versus streaming verification

`"$PB_MCP_MAINTENANCE_DIR/benchmark_desktop_verify.py" <release> <external-pin>` restores the previous
buffered-read algorithm only inside fresh benchmark processes. Both profiles
verify exactly the same frozen inventory, sizes and digests. Two warmups per
profile precede five alternating measured samples. The measured input comprised
69 files and 34,574,554 bytes. Results for this local warm-cache workload:

| Verifier metric | Buffered median / p95 | Streaming median / p95 |
| --- | --- | --- |
| Elapsed ms | 59.37 / 60.06 | 26.70 / 27.75 |
| CPU ms | 59.32 / 59.92 | 26.57 / 27.67 |
| Isolated verifier peak RSS KiB | 84,956 / 85,112 | 19,868 / 19,908 |

Memory is measured with Linux VmHWM for the post-exec verifier address space;
ru_maxrss can include a high-water floor inherited at fork from a larger parent.
Median elapsed time fell about 55% and verifier peak RSS about 77%. This is a
startup integrity-check improvement, not a GUI/runtime/whole-session saving.
Buffered elapsed samples were 59.86, 59.37, 56.50, 58.68, 60.06 ms; streaming
samples were 26.70, 27.05, 26.46, 26.63, 27.75 ms. Five samples do not establish
reliable tail latency, cold-disk performance or behavior on other hardware.

A local Codex registration is installed. Its current enabled setting is preserved;
activation alone does not establish completed user enrollment or actual-client
acceptance. The [installed-byte acceptance mode](DESKTOP_INSTALLED_ACCEPTANCE.md)
checks the selected package on a disposable display. End-to-end discovery and
operator-approved use from Codex still require actual-client evidence. Other operating systems,
browser/docs/service integrations, further AI and Graphify features remain part
of the original unfinished scope. No complete-implementation claim is made.
