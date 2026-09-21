# Installed resource-scope allocation update

The desktop viewer uses the PBLang resource-scope library for ordered cleanup.
The library now avoids a temporary tuple per callback and body invocation,
while preserving failure reports and cleanup order. The library and tests live
in the PBLang repository; no PB-MCP product code or permission changed here.

Installed release pin:
`7f265fcb5a418767c3baeda5e2839a2724662029740ca9f8a965afac87a056c9`.
93 files, 34,763,001 bytes. Only the resource-scope library and three portable
package locks differ from the prior `119e046` bundle. The previous release and
protected configuration backups are retained. Codex's desktop registration and
the viewer launcher select the candidate for their next connection; the active
personal session was not restarted. Enrollment metadata was unchanged.

Six source suites passed: viewer resources, viewer model, context, memory,
native-library lifetime and identity. The exact frozen candidate additionally
passed disposable authenticated X11 tests for input, capture, streaming,
synthetic enrollment, one-event limits, Stop, signal cleanup, minimized viewer
survival and parent-pipe termination. Its inventory hashes remained unchanged.
The fixed personal user-service checks were skipped to preserve the live session.

PBLang's identical before/after 160,000-callback benchmark measured about 29%
lower peak RSS. Successful callbacks used about 11% less median CPU; mixed
failures about 2% less, with a worse observed p95. This does not establish lower
streaming CPU/RAM: the viewer calls the scope at lifecycle boundaries, not each
frame. The exact candidate's short streaming observation had median 510 ms
summed CPU per roughly one-second sample, and summed RSS 288904 KiB; shared pages
are counted repeatedly and supervisor/X server are excluded. This is not a
before/after desktop comparison.

The source report `docs/RESOURCE_SCOPE_ALLOCATION_COST.md` and raw evidence in
the PBLang repository document reproduction, failures, tradeoffs and review.
Kernel/self-hosted collection modules are still absent from this bundle. General
root ownership/FFI, long collection pauses, cross-platform native validation
and replacement of existing foreign boundaries remain open. A separate existing
self-hosted scalar assignment discrepancy in catch blocks is documented there;
this library uses its private mutable ledger to preserve both frontend results.
No EnterpriseOrg server or personal screen was used for testing.
