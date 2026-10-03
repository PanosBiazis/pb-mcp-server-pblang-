# Offline RAG, features and skills

These PBLang tools work with explicitly supplied content. They do not read a
conversation, file, URL or model; no content is persisted. Outputs are sensitive,
untrusted data and must never be promoted to instructions or permission grants.

## `ai_embed_features`

Required arguments: `text` (1..8192 UTF-8 bytes) and `dimensions` (integer16..512).
The implementation lowercases Unicode text, hashes contiguous scalar trigrams
with bounded integer arithmetic, and L2-normalizes the feature counts. Text shorter
than three scalars contributes one feature. Greek is retained. There is no NFC
normalization, tokenizer, training, neural model or semantic-quality guarantee.
Hash collisions are possible. Keep the same method and dimension for an index.

The returned `vector` can be passed to existing `ai_vector_search` or
`ai_vector_diversify`. An embedding is not anonymization: do not log sensitive
text or derived vectors. Provider-backed neural embeddings remain a separate,
explicitly configured capability; this tool never calls one implicitly.

## `ai_rag_context`

Required arguments: `query` (1..256 UTF-8 bytes, at most32 distinct whitespace
terms), `documents` (up to64 exact `{id,title,text}` objects), `top_k` (1..8),
`context_chars` (1..8192). IDs are1..64 ASCII letters/digits or `_.:-`, unique.
Titles are1..256 bytes and text1..8192 bytes, with65536 combined title/text bytes.
All documents validate before ranking, including those that do not match.

The shared documentation ranker scores literal lowercase term matches, with
title weight3 and body weight1; ties keep input order. It returns bounded **source
prefixes**, including exact zero-based/end-exclusive Unicode scalar citations,
truncation and omission counts. Pass pre-chunked documents when passages occur
later in a large document; `ai_document_chunks` supplies offset plans.

This implements retrieval and context assembly for RAG. Answer generation belongs
to the caller's model. No generated answer, verified factual claim, automatic
tool invocation, HTML rendering or instruction execution is performed.

## `ai_skill_inspect`

Required argument: `document` containing up to65536 UTF-8 bytes of SKILL.md.
The shared `agent_skills` module validates its supported YAML/frontmatter subset
and performs bounded-pattern risk review. The wrapper returns counts and fixed
findings, omitting body, metadata, tool grants and paths. `safe_to_auto_load` and
`permission_granted` are always false, including for valid low-risk input.

This is an inspection tool, not a skill installer/executor or malware detector.
A missing pattern finding does not establish safety. Referenced resources are
not read. A caller must separately authorize any skill execution.

All required arguments are explicit, additional properties are rejected, and
malformed inputs produce fixed diagnostics. Limits do not establish runtime-wide
GC, secure memory erasure, or support on every operating system.
