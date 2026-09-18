# Local input preferences and visible activity

The verified implementation is for Linux/X11. It adds a steady four-pixel
perimeter on each monitor reported by the selected X screen and a top-centred
badge. Blue means screen sharing is enabled; amber means input is authorized.
The badge shows the client/model declarations, explicitly unverified. Missing
model metadata is displayed as `Not supplied`. This is permission/session state,
not proof that a person or model is currently executing an action.

The badge opacity gently cycles between 68% and 88% over 2.4 seconds, updated
at most about 14 times per second. Text and borders are repainted only when
needed. Actual translucency requires an X11 compositor; without one the badge
is opaque. Empty X Shape input regions and non-focusable override-redirect
windows leave clicks and keyboard focus with the application underneath.
Monitor layout is refreshed once per second (up to 16 monitors); unsupported
geometry or renderer failure closes the local session. Other X screens,
Wayland, Windows and macOS are not verified by this implementation.

## Remember an AI connection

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
Forget to remove future approval. Ordinary, non-remembered requests retain
their requested time/event limits.
