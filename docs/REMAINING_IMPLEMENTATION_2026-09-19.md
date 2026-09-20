# Remaining implementation status

This is an explicit partial-delivery record. Vector ranking, rank fusion, context composition
and the wider-server small-vector cosine correction are implemented and tested; the broader request for full foreign-code
replacement, all Rust/AI functionality and general memory improvement remains
unfinished. No project-wide completion is inferred from individual tool status.

| Area | Current evidence and outstanding work |
| --- | --- |
| AI retrieval | Native vector ranking, reciprocal rank fusion, context-budget composition and paginated scalar-offset chunk planning now work. The chunk planner receives numeric length only; it does not read or segment document content. Embedding generation, model-file loading, persistent indexing, full document ingestion and end-to-end RAG are not supplied by these tools. |
| Implementation selection | Both local and standard-library selectors require actual runtime callable types. The self-hosted frontend exposes its callable records as maps; accepting arbitrary map markers would not prove callability. The existing refusal contract remains. A safe callable representation and associated compiler tests are still needed. |
| General memory | The retained runtime has thread-local weak registries and incomplete root knowledge across suspended nested VMs. Specialized desktop outer-loop maintenance is not a universal collector. PNG validation now has bounded-history and two-row partial-palette paths. Self-hosted PNG retains full-array reconstruction. Error-preserving cleanup of all direct VM failures, owner-scoped reclamation and broad lifetime/FFI evidence are still needed. |
| Foreign transport | Stdio readiness, contained process supervision, certificate/hostname verification and system file/descriptor primitives remain foreign boundaries. They cannot be removed merely by renaming a wrapper as PBLang. |
| Service normalization | Native decoded-data projection now covers four operations, with 96 retained and 96 self-hosted comparisons. The existing core avoids duplicate byte arrays and rejects oversized fields before allocation. The wire path remains retained: integer-token spelling, raw byte/depth/duplicate-key checks, credential exclusion and failure/performance parity are not supplied by the new API. See SERVICE_PROJECTION.md. |
| Desktop and Rust parity | The prior dashboard/control tests establish selected Linux/X11 behavior, not complete Rust feature parity, a persistent multi-client UI broker or universal OS/device support. Remaining GTK, X11, accessibility and platform replacements are still open. |
| Source/compiler compatibility | The flate cache declaration permits self-hosted module loading; 193 small PNG cases match the retained runtime. PBLang now dispatches str_to_bytes with exact pre-allocation admission in explicitly bounded runs; 96 service-core responses also match through the self-hosted frontend. Typed visitor support, missing JSON builtins, large-image resource behavior and clearer failed-import diagnostics remain open. Negative-exponent literals still differ in the retained lexer; the host JSON numeric path used by MCP is separately tested. |

No remaining protection or platform binding was disabled without an equivalent
tested replacement. This delivery changes no desktop authorization, enrollment
secret or provider credentials. The protected reference source tree was not
modified, and no EnterpriseOrg server was used. Existing unrelated edits are kept
outside the commit. See [AI_RESCAN_2026-09-19.md](AI_RESCAN_2026-09-19.md) for fresh bounded intake and the existing cosine correction, [RANK_FUSION.md](RANK_FUSION.md) for fusion, and [VECTOR_SEARCH.md](VECTOR_SEARCH.md) for implemented
behavior and current measurements, and [IMPLEMENTATION_MIGRATION.md](IMPLEMENTATION_MIGRATION.md)
for the retained-source migration contract.

See [PNG_WINDOW_MEMORY.md](PNG_WINDOW_MEMORY.md) for the bounded-history
decoder, explicit retained selection, measurements and current platform limits.
See [PNG_PALETTE_MEMORY.md](PNG_PALETTE_MEMORY.md) for the indexed-image extension
and the direct-error cleanup limitation.

See [DOCUMENT_CHUNKS.md](DOCUMENT_CHUNKS.md) for document-offset planning, its MCP contract and current measurements.
