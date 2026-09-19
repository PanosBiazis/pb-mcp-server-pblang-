# Local input preferences and visible activity

The [GTK read optimization and measurements](GTK_READ_OPTIMIZATION_2026-09-19.md)
describe reduced temporary work in window polling, its tests and the remaining
live-view resource limitations.

The verified implementation is for Linux/X11. It adds a steady four-pixel
perimeter on each monitor reported by the selected X screen and a top-centred
badge. Blue means screen sharing is enabled; amber means input is authorized.
The badge shows the client/model declarations, explicitly unverified. Missing
model metadata is displayed as `Not supplied`. This is permission/session state,
not proof that a person or model is currently executing an action.

On monitors at least 2560 pixels wide, a larger available X11 font and a
double-height badge/border improve readability; the fixed-font fallback remains.

The badge opacity gently cycles between 68% and 88% over 2.4 seconds, updated
at most about 14 times per second. Text and borders are repainted only when
needed. Actual translucency requires an X11 compositor; without one the badge
is opaque. Empty X Shape input regions and non-focusable override-redirect
windows leave clicks and keyboard focus with the application underneath.
Monitor layout is refreshed once per second (up to 16 monitors); unsupported
geometry or renderer failure closes the local session. Other X screens,
Wayland, Windows and macOS are not verified by this implementation.

## Remember an AI connection

The locally configured `PB_DESKTOP_UI_STARTUP=on_demand` keeps Local Control
hidden during MCP initialization and tool discovery. Its heartbeat continues.
The first actual `pbremote_*` operation presents the window once. The default
`immediate` mode remains appropriate for the standalone viewer. This is window
presentation policy, not capture/input authorization. A first operation may
need to be requested again after local consent; effects are never replayed.
The UI still belongs to its connection: this is not a persistent multi-client
reattachment broker.

To change an existing saved confirmation preference, first **Deny / revoke
input**, change **Confirm each new connection without asking for the code**,
then choose **Apply saved confirmation (revoke input first)…**. A foreground
local dialog confirms the change. Cancel preserves the original record.
Only the confirmation mode changes; saved scopes and limits remain identical,
and no input permission is granted by this action. Finite saved allowances
continue to require confirmation on each connection.

A locally configured MCP launcher may set `PB_DESKTOP_PROFILE` to a distinct
lowercase name such as `codex`, `claude` or `local-assistant` (letters, digits and
hyphens, 1–32 characters, starting with a letter). The contained service creates
an owner-private directory for that profile beneath the enrollment directory.
Use a different profile for each independently approved AI connection. The
profile is chosen in local launch configuration, never by an MCP request.

This is an approval for a local **connection profile**, not authenticated AI
identity. Any program running as the same user that can invoke that configured
profile can use its approval. Do not share profiles between tools unless that
is intended. The application does not claim to isolate a compromised local
account or defeat other clients with access to the same X11 display.

With a pending input request, enter the existing local code and check
**Remember input approval for this AI connection**. Then choose:

- **Confirm each new connection without asking for the code** checked:
  a local confirmation dialog is required on every subsequent connection.
- The same option unchecked: approval lasts until explicitly forgotten;
  subsequent connections do not prompt again.

The initial warning dialog shows the exact approved keyboard/pointer scopes,
whole-desktop scope, the connection-profile limitation and how to revoke.
Cancellation or an expired pending request does not save approval. Preferences
are written only after successful local session authorization. They contain a
versioned scope/mode record with HMAC-SHA256 authentication, not a stored copy of
the entered code. Changing the enrollment code invalidates the record on the
next connection. Invalid, malformed or tampered records do not grant access.

A remembered session renews bounded PBRemote input leases before an action
needs a fresh lease. It retains the rolling typed-text policy across renewals,
never expands scopes and never replays a failed or uncertain input effect.
The public MCP interface cannot save, approve or modify this preference.
Screen sharing still requires its separate local switch; remembering input
never silently enables capture.

**Deny / revoke input** ends input authority for this connection. **STOP** ends
the connection; it does not forget future approval. **Forget saved approval and
STOP** removes the profile record and ends the current session. Removal/change
of the record is also checked about once per second while remembered input is
active. A new profile defaults to ordinary per-request code approval.

Only the profile preference directory is writable through the persistent
service mount; the enrollment directory and frozen release remain read-only.
The UI has a separate local credential boundary. Approval secrets and private
paths are absent from MCP views, the activity badge, and saved preferences.

While remembered authority is active, `pbremote_control_request` checks that
requested scopes are a subset of the locally saved approval and reports the
current internally managed lease. Its `ttl_ms`/`max_events` parameters do not
shorten that remembered session. Use local Deny/Stop to end the session or
Forget to remove future approval. Ordinary API approvals without locally overridden limits retain their request limits.


## Total input limits

The local window has **Duration (seconds)** and **Input events**, each with its
own **No time limit** / **No event limit** checkbox. A new unsaved request fills
the fields from the requested allowance. Enter positive whole numbers; zero,
negative, fractional, exponent and malformed text are rejected. Supported exact
values are 1–9,007,199,254,740 seconds and 1–9,007,199,254,740,991 events. The
checkbox, rather than a magic large number, selects unlimited authorization.

Click Approve and review the confirmation showing scopes and both limits.
This also works without remembering approval. While input is active the fields
are disabled: use Deny, request control again, then approve the new values.
The displayed **Approved / Remaining** values are the total local allowance,
not the internal 120-second / 512-event renewable lease. A text submission or
single pointer operation uses one event; move-and-click uses two and is refused
entirely if the total allowance is insufficient. Events are reserved before an
effect; failures are never replayed. Expiry prevents new input and renewal;
an already-started operation remains subject to the transport operation timeout.
Finite time uses elapsed host wall-clock readings; backward clock movement
revokes authorization instead of extending it. No monotonic-clock guarantee is
claimed. The user interface refreshes its countdown about once per second;
every input checks its budget before execution.

Saved version-2 preferences authenticate the limits too. Existing version-1
approvals retain their prior unlimited semantics, now shown explicitly.
Finite saved allowances require local confirmation on every connection, even
if the repeat-confirmation checkbox was unchecked: reconnecting must not
silently reset a spent allowance. Each confirmed connection gets a fresh total.
Unlimited, remembered `until_revoked` profiles may reconnect without a prompt.
Screen capture has its own consent switch and is not included in input budgets.

**Unlimited means no total input-authorization time/event cap.** It does not
remove transport safety bounds: this version still has a 4,096-request replay
ledger per MCP connection, finite frame/queue sizes and per-operation timeouts.
A fresh connection is needed when that ledger fills. It does not yet support
an infinite uninterrupted MCP connection. Stream frame budgets are separate.

## Background operation and termination

Minimizing/unmapping Local Control or Live View keeps the process connected.
The activity indicator remains visible while sharing/input is authorized.
New local grants still require a foreground confirmation window. Closing the
window or pressing STOP disconnects. The operator heartbeat continues while
minimized; loss of the operator process still terminates the session.

The installed application menu includes **Stop PB-MCP Desktop** (Greek:
**Τερματισμός PB-MCP**). The Live View launcher also has a **Stop** desktop
action where supported by the desktop menu. Both stop only the current-user
`pb-mcp-desktop-session.service`, including its worker, operator, viewer and
indicators, without root or deleting remembered preferences. Closing Codex is
not required. **Forget saved approval and STOP** additionally revokes future
approval. A stopped connection must be restarted explicitly.


## Screen-sharing startup preference

The local launcher may set `PB_DESKTOP_SHARING_STARTUP=1` to request sharing ON
once per new connection. Missing or `0` keeps the existing OFF default; all
other values are rejected. This is a trusted local configuration preference,
not an MCP argument, and is independent of saved input permissions. The
operator displays a notice when enabled. The startup action waits for MCP
initialization, a responsive private channel, the actual local window to be
foreground and absence of active input authority. It uses the ordinary local
sharing-consent path and never fabricates a foreground observation.

The sharing attempt precedes remembered input admission, so automatic input
cannot prevent the initial sharing switch. If the operating system does not
focus the local window, the startup action waits until the user brings it
forward. Canceling the separate input confirmation does not turn off sharing.
Turning sharing OFF remains effective for that connection; a failed startup
attempt is not retried. STOP closes both channels. To return future connections
to OFF, remove the launcher variable or set it to `0` and reconnect.

This preference was enabled for the requested Codex desktop connection. Other
AI connection configurations and the standalone viewer retain their defaults.
The installation does not read or modify local codes or saved input approvals.

## Live connection dashboard and low-power indicator

Open **Dashboard — live AI connection activity** from Local Control. The
Overview, Agents, Bus, Tools, Security and Metrics tabs reuse the current local
connection. Closing this secondary window leaves the session running; its
**STOP** button terminates the session using the existing Stop path. Tabs do
not grant permissions, enable tools or connect to a gateway. The Rust reference
dashboard supplied this navigation idea; its demo data is not used here.

The private transport reports the latest recognized MCP operation, running or
completed/failed state, elapsed time, completed request count and failed count.
Counts include initialize and tool-list requests; rejected busy requests,
notifications and local approval/review messages are excluded. Durations use
the transport monotonic clock and include local worker work and response
delivery to the transport, not AI generation. Running state arrives through
the existing review loop (normally once per second); completion arrives with
the existing worker response. These are observations, not new authorization.

Model/client names remain unverified declarations. A client that does not
provide model metadata displays **Not supplied**. The dashboard cannot inspect
model thinking, provider-side CPU/GPU/RAM, token use or billing. A multi-agent
bus is not connected. Unknown tool names are shown only as `tools/call`;
arguments, results, typed text, images and credentials are not stored in these
metrics. Only the latest observation and constant-size counters are kept in
memory; no dashboard history is written to disk.

**Low power: steady sharing indicator (no animation)** keeps the badge and
border visible with fixed opacity. The setting lasts for this connection and
does not change approval, sharing, heartbeat or Stop behavior. Animation stays
enabled by default. The compositor and other applications may still use GPU
resources. The dashboard redraws text only when changed and does no additional
network or capture polling.

GTK/X11 and process/pipe boundaries still use C/Python polyglot blocks; the
installed interpreter is still the retained native bootstrap. The dashboard,
presentation, controls and permission policy are PBLang, not a full self-hosted
replacement of those native dependencies.
# Long-running desktop sessions

The operator, Live View and desktop worker perform PBLang memory maintenance
every 256 completed loop turns or worker replies. The retained VM releases
unreferenced values but retains weak container-registry entries until
`gc_collect()`; without upkeep, even an idle window can grow until its process
memory ceiling is reached. Collection traces live state and does not close
native handles, grant permissions, replay input, or restart the connection.

After installing an updated desktop release, reconnect the MCP client (restart
Codex if necessary) to load it. An already running connection keeps its original
verified release. Any required local confirmation still applies. Stop and
connection failure remain terminal for that connection; uncertain input is
never automatically replayed.

See [memory regression validation](DESKTOP_MEMORY_VALIDATION_2026-09-19.md) for
reproduction, measurements and limits.
