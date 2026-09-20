# Document chunk planning without document transfer

`ai_document_chunks` and `src/context_budget.sapp::chunks` produce paginated,
overlapping offsets from a caller-supplied document length. The new implementation
is PBLang only. It receives no text, identifiers, file paths or model parameters,
and does not copy text, read documents, persist state or contact a provider.

The exact request has five required integer fields:

| Field | Meaning and admitted range |
| --- | --- |
| `length` | Unicode scalar count, 0 through 1,000,000,000,000 |
| `chunk_size` | Maximum scalars per chunk, 1 through 65,536 |
| `overlap` | Shared scalars between adjacent chunks, 0 through `chunk_size - 1` |
| `start_chunk` | Zero-based chunk index; 0 through the calculated total |
| `limit` | Maximum returned spans in this page, 1 through 4,096 |

Booleans, fractions, nonfinite numbers, extra fields (including `text`), invalid
overlap and cursors beyond the result fail. Limits apply to this MCP operation,
not the PBLang compiler, language or ordinary applications. The length ceiling
keeps all index arithmetic exact and the count division well away from f64
rounding ambiguity; it does not allocate that many characters or records.

For length 10, size 4, overlap 1, cursor 0 and limit 2, spans are `[0,4)` and
`[3,7)`, with `total_chunks:3` and `next_chunk:2`. The next request returns
`[6,10)` and `next_chunk:null`. A final chunk ends at the document length;
redundant chunks entirely inside the previous final chunk are not generated.
Empty input has zero chunks. A cursor equal to the total returns an empty,
finished page. No page is silently truncated without a continuation value.

Offsets count Unicode scalar values, as PBLang `len` and `str_slice` do. They
are not UTF-8 byte offsets, JavaScript UTF-16 code units, tokenizer counts, words
or grapheme boundaries. A combining sequence or joined emoji can cross chunks;
no normalization or trimming occurs. See `examples/document_chunks.sapp` for
local slicing. Other languages must convert their index units explicitly.

## Caller responsibilities and composition

Bind every page to the same document version, length, chunk size and overlap.
The cursor is an index, not an authenticated snapshot token. This stateless
planner cannot detect a replaced or edited document, prove the supplied length,
or authorize access to text. Results explicitly report `content_received:false`,
`source_verified:false`, `tokenizer_used:false` and untrusted input provenance.
Length itself is caller-supplied metadata and is returned in the result.

An application can slice one returned range locally, generate an embedding using
its separately authorized model, and associate its own stable document/version/
chunk ID with the vector. Existing vector ranking, rank fusion and context
budgeting can then consume those IDs. This capability completes scalar-offset
planning; document format extraction, semantic segmentation, embedding generation,
persistent indexing and end-to-end RAG remain separate work.

## Validation and resource observations

Native tests compare all 1,188 small length/size/overlap shapes against an
independent iterative reference, including page concatenation. Additional cases
cover Unicode reconstruction, empty/exact boundaries, maximum page size, invalid
types, fixed errors and a last-page lookup at length 10^12. This is a numeric
planning test, not processing a real trillion-character document.

Six synthetic cases plus rejection match through the actual self-hosted
frontend. 64 seeded integer-arithmetic references run through the real guarded
MCP transport, with invalid-request privacy and subsequent-success checks.
The new function does not require another release dependency or OS permission.
The offline catalog now exposes 13 tools. The existing transport/process boundary
still uses its retained Python polyglot source; the host runtime is unchanged.

Ten focused suites pass, including normal catalog/schema/router integration and
the existing neural, vector, fusion and AST tools. The registry fixture now
includes all registered tools rather than ending at the earlier nine. All 245
transport/package checks and 25 generated AST references pass. Filesystem-write
denial is checked with a real positive-control attempt in an isolated directory.

The existing local Codex offline profile points to verified manifest
`b2652e89025d27c2aa4ba3ed3de9ef3568e5875da6ed23fa3f68205a06f6db5d`.
Its 15-file snapshot passed actual stdio discovery, valid/invalid chunk calls,
recovery and rank-fusion regression. It reuses the verified 33,448,472-byte host
executable by hard link; other profiles and desktop approvals are unchanged.
An already-running Codex conversation may require reconnect/reload for discovery;
stdio acceptance does not prove its current tool list refreshed automatically.

`bench/document_chunks.sapp` makes 100 calls per fresh process, with the same
numeric document length and either one or 4,096 returned spans per call. Linux
x86_64 measurements use two warmups and seven samples per case, alternating
order, including startup, fixture construction and result checking.

| Page size | Median CPU ms | p95 CPU ms | Median wall ms | p95 wall ms | Median peak RSS KiB | p95 peak RSS KiB |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 3.816 | 4.450 | 3.956 | 4.630 | 18,324 | 18,324 |
| 4,096 | 586.122 | 589.171 | 587.024 | 589.956 | 56,132 | 56,392 |

These measure the 100-call process, not one request. There is no previous
equivalent baseline or speedup claim. Raw samples and source/runtime hashes are
in `bench/results/2026-09-20-document-chunks/measurements.json`. Result creation
is proportional to the requested page, independent of total document length.
Retained-runtime allocation/collection and repeated-result lifetime still affect
process RAM; this does not establish universal memory reclamation. MCP encoding,
document/model loading, GPU/NPU and other operating systems were not benchmarked.
