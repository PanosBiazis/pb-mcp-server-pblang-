# Contained local desktop service

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

The Linux x86_64 desktop profile has a fixed local user-service entry,
`transport/desktop_service.sapp`. Product tools, approval and UI remain PBLang;
Python/systemd provide the temporary OS boundary. No listener, API key, remote
manager, tunnel or EnterpriseOrg deployment is involved.

The entry verifies the frozen release and local display/control metadata, then
starts one fixed transient `pb-mcp-desktop-session.service` through the owning
account's local manager. A concurrent invocation is rejected instead of
replacing the session. The service is collected after exit and never restarts.
No unit name, command or service property is accepted over MCP.

The operator window includes a [connection indicator](DESKTOP_CONNECTION_INDICATOR.md)
with declared client/model identity, explicit desktop scope and current grant
state. These labels grant no authority and are not verified model identity.
Its [context capability](DESKTOP_CONTEXT.md) adds sampled display/application
information, with local-only display and consent-gated public access.
Its [frame stream](DESKTOP_STREAMING.md) reuses PBRemote scheduling, adaptive
quality and frame reuse, with eleven tools in the current desktop catalog.
The optional [local viewer](DESKTOP_VIEWER.md) runs in the same contained group;
ordinary Codex mode retains its existing external MCP connection.

The desktop guard canonicalizes only MCP envelope IDs/error codes for strict
integer clients. The installed profile passed [Codex client catalog discovery](CODEX_MCP_INTEROPERABILITY.md).
Discovery alone neither enables capture/input nor verifies a model-issued action.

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

`python3 -B "$PB_MCP_MAINTENANCE_DIR/verify_desktop_launch.py"` builds a fresh pinned package and uses
an authenticated disposable Xvfb display. It verifies approved keyboard events,
the one-event quota, PNG capture, duplicate-session rejection, shared cgroup
membership, main-process SIGKILL cleanup and unchanged inventory. A trusted
probe with the identical properties checks denied IP sockets/control writes,
read-only root/cgroups, hidden user bus, denied host process-root access,
effective temporary filesystem sizes and writable runtime cleanup. Tests never
read a real credential or control the personal desktop.

The current clean-checkout run passed 68 Python tests and the native enrollment,
direct-launch, contained-service and client-disconnection scenarios. Main-process
SIGKILL cleanup took 46.4 ms; client SIGKILL/SIGTERM/input EOF/output closure
took 74.0/73.9/74.2/77.7 ms respectively. These are individual observations,
not deadline guarantees. The package has 75 files and 34,599,731 bytes.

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

The original entry replaced itself with `systemd-run`, which passed the client's
pipes directly to the service. A regression test reproduced a live desktop
session after that entry was killed while the outer client kept stdin open.
The current entry instead owns distinct service pipes. The kernel closes the
sole service-input writer when the entry dies, delivering EOF independently of
the outer client. Normal termination, incoming EOF and broken output also close
those pipes before waiting for the systemd client. The relay never stops a unit
by name, so a rejected competing invocation cannot stop the admitted session.

The relay forwards opaque bytes with two queues bounded to 64 KiB each. It does
not decode MCP, log content or replay effects. Client EOF discards queued input;
closing the response channel can lose an acknowledgement for a completed effect.
The caller must not assume that retrying is safe. A queue stalled for five
seconds closes the connection. Seven targeted tests include a 2 MiB all-byte
roundtrip with fragmented writes, final-response draining, failure status,
EOF/output closure, slow-consumer termination and invalid pipe rejection.

Native disconnection tests keep the outer stdin open after killing the entry.
The SIGKILL case begins with an active keyboard lease. UI/worker/runtime cleanup
is verified in all four cases. Actual Codex-client integration remains an
activation check. Kernel-uninterruptible tasks may exceed termination deadlines.

The added relay process used 18,844 KiB RSS/HWM in the clean run, excluding the
systemd client, GTK and worker. Two 200 ms warmups preceded five 200 ms idle CPU
samples, all reported as 0 ms with a 10 ms accounting resolution. This does not
prove zero CPU usage or measure busy forwarding cost. No whole-session speedup
or zero-overhead claim is made.

## Installation

The local client command is `/usr/bin/python3 -I -B` followed by the installed
`transport/desktop_service.py`, external manifest pin and enrollment directory.
The package is verified before service submission and again inside the service.
This adds a verification pass; isolated verifier measurements do not measure
total service-start cost.

New registrations should complete local enrollment and actual-client checks.
The current local registration has been enabled by the operator, but this alone
is not evidence of completed enrollment or successful desktop control. Offline
tools use their independent installation. See the current
[installed-package acceptance and setup feedback](DESKTOP_INSTALLED_ACCEPTANCE.md).
