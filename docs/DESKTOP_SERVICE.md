# Contained local desktop service

The Linux x86_64 desktop profile has a fixed local user-service entry,
`transport/desktop_service.py`. Product tools, approval and UI remain PBLang;
Python/systemd provide the temporary OS boundary. No listener, API key, remote
manager, tunnel or EnterpriseOrg deployment is involved.

The entry verifies the frozen release and local display/control metadata, then
starts one fixed transient `pb-mcp-desktop-session.service` through the owning
account's local manager. A concurrent invocation is rejected instead of
replacing the session. The service is collected after exit and never restarts.
No unit name, command or service property is accepted over MCP.

## Applied profile

- The launcher is the main process. All UI/worker descendants remain in its
  control group even when they create separate process groups. Main-process
  exit triggers group termination with SIGKILL escalation after two seconds.
- A private 0700 runtime directory holds session files and is removed by the
  service manager after termination, including the tested main-process SIGKILL.
- Home directories and the user runtime tree are hidden. Only the verified
  release, enrollment directory, X11 authority file and selected filesystem X11
  socket are explicitly exposed through read-only mounts. The session bus is
  hidden; GTK bus autolaunch remains disabled.
- Private user/network namespaces, read-only root/control-group mounts,
  no-new-privileges and namespace restrictions reduce escape paths. Socket
  creation is restricted to AF_UNIX. Host process-root access through `/proc`
  is also checked by a synthetic probe, not assumed from configuration.
- `/tmp` and `/var/tmp` use separate 64 MiB temporary filesystems. The group
  memory limit is 2 GiB, swap is disabled, and OOM terminates the group. There
  are at most 64 tasks, an 8 MiB individual file limit and no core dumps.
  Runtime-directory data is not a separate disk quota; it resides in the local
  runtime filesystem. These limits apply only to this desktop session, not
  PBLang compilation or general-purpose programs.

The environment is rebuilt from fixed values and validated local display paths.
Credentials are entered only in the local operator UI, never passed as a
service argument or manager environment variable. Systemd/Python/system
libraries and the installed account remain trusted boundaries. The manager may
retain ordinary lifecycle metadata; MCP content and unlock codes are not sent
to its journal by this entry.

## Evidence and limits

`python3 -B tools/verify_desktop_launch.py` builds a fresh pinned package and uses
an authenticated disposable Xvfb display. It verifies approved keyboard events,
the one-event quota, PNG capture, duplicate-session rejection, shared cgroup
membership, main-process SIGKILL cleanup and unchanged inventory. A trusted
probe with the identical properties checks denied IP sockets/control writes,
read-only root/cgroups, hidden user bus, denied host process-root access,
effective temporary filesystem sizes and writable runtime cleanup. Tests never
read a real credential or control the personal desktop.

The final clean-checkout run passed 61 Python tests and the native enrollment,
direct-launch and contained-service scenarios. Main-process SIGKILL cleanup
took 31.1 ms in that run; this is one observation, not a deadline guarantee.
The installed frozen package has 75 files and 34,595,511 bytes. Its external
pin was verified after installation. The desktop registration was updated to
this entry while remaining disabled; unrelated client settings were preserved.

The first space-limit test caught conflicting `PrivateTmp` and explicit tmpfs
settings. The final profile uses explicit tmpfs mounts without that conflict;
configuration strings alone are not evidence of enforcement.

The tested host uses systemd 255 and a Linux kernel supporting unprivileged user
namespaces. Other kernels/distributions may reject the profile or ignore a
setting; another host requires effective-profile tests. There is no weaker
fallback when service startup fails.

This is not isolation from a compromised owning account, administrator, kernel
or X server. X11 intentionally permits the desktop features and remains a
broad native authority. This is not a sandbox for arbitrary hostile plugins.
Screen-reader/session-bus compatibility, other operating systems, publisher
authentication and encrypted credential storage remain unverified or unfinished.

The `systemd-run` client and service launcher are different processes. Killing
the client alone while another process keeps its MCP input pipe open does not
constitute a tested stop guarantee. Local Stop, pipe EOF and service-main exit
are the relevant boundaries; actual Codex cancellation remains an activation
check. Kernel-uninterruptible tasks may exceed termination deadlines. No
universal latency or zero-overhead claim is made.

## Installation

The local client command is `/usr/bin/python3 -I -B` followed by the installed
`transport/desktop_service.py`, external manifest pin and enrollment directory.
The package is verified before service submission and again inside the service.
This adds a verification pass; isolated verifier measurements do not measure
total service-start cost.

The Codex desktop registration stays disabled until local enrollment and the
remaining actual-client checks complete. The seven offline tools continue to
use their independent installation.
