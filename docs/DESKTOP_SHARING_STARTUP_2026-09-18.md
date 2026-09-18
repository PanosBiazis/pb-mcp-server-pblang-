# Local screen-sharing startup preference

The PBLang operator now accepts an explicit local launcher preference,
`PB_DESKTOP_SHARING_STARTUP=1`. Other connections default to OFF. The new
preference is independent of remembered input approval and is not exposed as
an MCP tool argument. The Codex desktop connection was configured ON at the
user request; its existing input approval and local code are unchanged.

The operator waits for a connected, ready private channel and the actual
foreground local window. Sharing is attempted once before remembered input
admission. Manual OFF and a failed attempt cannot trigger an automatic retry.
Canceling input consent leaves the separately configured sharing state intact.
The original sharing consent, frame bounds, overlay, Stop and revocation paths
are reused. No false foreground context or direct capture-state mutation was
introduced. The new launcher environment value is restricted to literal 0/1;
all other inherited environment filtering and service isolation are unchanged.

Validation includes model tests for foreground gating, one attempt, OFF
persistence, default OFF and Stop; actual GTK/X11 tests of startup ON in both
remembered modes, manual OFF and input Cancel; service/launcher forwarding and
malformed-configuration rejection; 240 transport/maintenance checks and lint
on seven touched PBLang files. The first test run identified an incorrect
exception class in the new negative test; the corrected final run passed.
Graphify AST refresh completed; it does not establish semantic PBLang coverage.

The exact built artifact contains 88 files, 34,731,364 bytes, pinned by
`b0e2f7a5e7c38d92b773502f157e055f7c627891017f88a34c79e70056c31480`.
It adds 1,810 bytes over the preceding release. The active personal session
was not terminated or used for automated input. Native tests used owned
synthetic X11 sessions; an actual Codex tool call with the new artifact remains
unverified because PB-MCP tools were unavailable in this conversation.

The sampled operator idle CPU median was 30 ms per one-second sample (p95
50 ms, five samples after two warmups), RSS 112,788 KiB. These are not paired
performance comparisons and exclude the X server/compositor. No speedup or
zero-overhead claim is made. The prior transport request-count limit remains.
All 230 unrelated file hashes were preserved. No EnterpriseOrg server was used.
