# Local document/AI intake and remaining work

A read-only depth-three traversal of the authorized `sw` tree visited 50,007
metadata entries before its stopping condition, excluding known build/cache
folders. This is partial coverage, not a complete disk scan. No scanned project
was executed, installed, modified or copied into this repository.

Five selected files were inspected for routine names and concept markers:
`FinancialRAG.pas`, `ChatHistoryManager.pas`, `UniversalFileParserUnit.pas`,
`AIChatService.cs`, `DocxTextExtractor.cs`. Their concepts include section extraction,
document parsing, history serialization and questions over provided text. Local
before/after SHA-256 checks confirmed these five files were unchanged. Configuration,
credential files and real conversations/documents were not opened. Private paths,
source bodies and credentials are not published here.

The MMR selector is our extension of those use cases, not a claim that those files
implement MMR. The new product logic is independently written in PBLang.

| Idea | Result |
| --- | --- |
| Reduce repetitive retrieved context | Implemented `ai_vector_diversify`, direct API, MCP schema/dispatch, tests and Codex installation |
| Combine distinct sections with explicit costs | Working synthetic `examples/diverse_context.sapp` using the existing context planner |
| Version-bound document references | Pending: bind offsets and IDs to an immutable document revision; length alone is insufficient |
| Portable conversation interchange | Proposed lossless data-only roles/timestamps/attachments, without HTML execution; no chat import implemented here |
| Streaming document extraction | Pending reviewed DOCX/XML/RTF readers, bounded archive expansion and source-offset provenance |
| End-to-end local retrieval | Pending authorized extraction, embedding generation, persistent indexing and citation checks |

## Existing backlog

- Polyglot/HTTPS: authenticated TLS, process isolation and platform APIs retain
  their existing boundaries; none was disabled without an equivalent replacement.
- Rust/AI: one additional offline retrieval component is delivered; full parity
  with Rust tools or the scanned applications is not established.
- Common desktop broker: shared lifecycle and remaining desktop/platform behavior
  are unchanged by this offline-tool update.
- Memory: general cleanup preserving original errors, composite/shared ownership
  and aggregate accounting remain open; the previous bounded mutation fix is separate.
- Compatibility: local Linux, self-hosted and transport checks do not complete
  Windows/macOS/Android/iOS guest or hardware verification.

Neither PBLang 1.0.0 nor the complete PB-MCP backlog is declared finished.
