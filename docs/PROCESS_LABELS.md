# Desktop process labels

The operator and worker entrypoints apply `pb-mcp-operator` and `pb-mcp-worker`
through the PBLang `process_identity` library once at startup. On supported Linux
hosts these are visible in the kernel process-name field. This is presentation,
not authenticated client/model identity and not a process-selection authority.

Unavailable/denied naming does not block startup. No input, filesystem or desktop
approval is granted by a label. No UI, broker or live session was restarted for
this change. The installed package must include the new dependency when rebuilt;
its existing source collector follows the literal stdlib import.

Entry tests substitute synthetic UI/worker services and verify the real label
without capturing screens or sending input. Windows and macOS naming remain
platform packaging work. `assets/brand/icon.svg` supplies the static project
mark; native icon installation and runtime UI integration remain separate.
