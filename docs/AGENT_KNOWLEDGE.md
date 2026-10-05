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
title weight3 and body weight1; ties keep input order. Ranking is unchanged by
excerpt selection. Optional `excerpt_mode` accepts exactly:

- `source_prefix` (default): the existing bounded source prefix, with the same
  result fields and behavior as calls that omit the option.
- `query_window`: a bounded source window containing the earliest body occurrence
  of a whole query term that fits the remaining context budget. Distinct terms
  use the ranker's lowercase/whitespace rules. Original source position determines
  the first match; query term order breaks equal-position ties. An oversized
  occurrence is skipped when a later occurrence or another term fits. The window
  centers spare space around the selected match, then clamps to source boundaries.

Each citation is an exact zero-based/end-exclusive **original Unicode scalar**
range. The text is always the unchanged source slice at that range; no case-folded
text is substituted. Lowercase expansions such as `İ` becoming `i` plus combining
dot are explicitly mapped back to the original scalar. Mapping is verified
against whole-text lowercase, including contextual Greek final sigma; unsupported
contextual changes fall back rather than guessing offsets. Matching uses the
whole document's lowercase context; there is no Unicode normalization, grapheme
segmentation, word/sentence boundary guarantee or semantic passage extraction.

ASCII query windows use a verified identity-offset path: equality of UTF-8 byte
count and Unicode scalar count establishes that every source scalar is ASCII.
The byte count is reused from document admission rather than allocating another
byte array during excerpt selection.
ASCII lowercase preserves scalar positions, so this path omits the per-scalar
casing/origin table. Non-ASCII text keeps the verified expansion/context mapping
above. Search ordering, the shared 1,024-attempt budget, fallback reasons and
original-source citations are unchanged. This optimization does not change
ranking, embeddings or compensated vector arithmetic.

Query-window rows additionally return `body_match_included` and `excerpt_reason`:
`body_match` identifies a selected complete source match; `title_only` means that
ranking found no body occurrence; `body_match_exceeds_budget` means that no whole
body term fits; `case_mapping_unavailable` means that exact casing offsets could
not be established; `search_budget_exhausted` means that selection reached the
shared limit of **1,024 literal-search attempts per request**. The latter four
return the ordinary prefix and set
`body_match_included:false`. A title-only result is never presented as a body hit.
No ranked documents means an empty result; exhausted budgets omit further ranked
matches. These fields are absent in the default prefix mode for compatibility.

`context_chars` remains a single shared budget in original scalars, spent in
ranking order; the first long document can consume it. `used_chars`, per-row
`truncated` (any source text omitted) and `omitted_matches` retain their meanings.
The search-attempt limit bounds repetitive searches independently of input/output
lengths; an exhausted search does not claim that no fitting match exists. A known
partial candidate is not reported as the earliest match. This is not a runtime-wide
CPU, allocation or GC guarantee. There is no one-window-per-term guarantee. Use pre-chunked documents or
`ai_document_chunks` offset plans when several passages are needed.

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

All required arguments are explicit (`excerpt_mode` is optional), additional properties are rejected, and
malformed inputs produce fixed diagnostics. Limits do not establish runtime-wide
GC, secure memory erasure, or support on every operating system.

## Optional installed instruction catalog

The same `ai_rag_context` tool also accepts disjoint `catalog:"skills"` search/read
requests against an operator-owned immutable catalog. The default package leaves
it disabled. Caller-document inputs/results above are unchanged; catalog requests
cannot contain `documents`. See [SKILL_CATALOG.md](SKILL_CATALOG.md) for category
restrictions, revision-bound Unicode chunks, exact schemas and non-execution limits.


## Bounded ASCII excerpt cost check (2026-10-05)

The ASCII identity-offset path reuses the byte count from admission. Native
`pb_mcp_rag_ascii_test.sapp` covers all 128 ASCII scalars, edge clamping, maximum
source size and mixed Unicode boundaries. The existing knowledge regression
retains lowercase expansion, Greek final sigma, exact citations, default prefix
behavior, input immutability, quota and refusal checks.

A Linux guarded-stdio comparison used five alternating request pairs per fixed
synthetic workload, excluding pacing sleep. All full results and all 45 tool
descriptors matched the installed baseline. Times are elapsed request medians,
not CPU-only measurements or universal runtime guarantees.

| Workload | Installed ms | Candidate ms | Candidate faster |
| --- | ---: | ---: | ---: |
| ascii_256 | 1.770 | 1.164 | 4/5 |
| ascii_8192 | 117.681 | 1.351 | 5/5 |
| unicode_7007_bytes | 45.015 | 56.936 | 3/5 |
| prefix_8192_control | 1.165 | 1.236 | 2/5 |
| repetitive_1536 | 8.890 | 4.550 | 5/5 |
| mmr_256_control | 39.214 | 38.397 | 4/5 |

ASCII wins are scoped to these cases. Unicode had a higher median despite 3/5
pairs being faster and broad per-request variation; no Unicode cost-neutrality
or general speedup is established. Prefix and MMR are controls, not new speedup
claims. An initial implementation allocated an extra byte array and also showed
a higher Unicode median (31.496 -> 37.199 ms); reusing admission metadata removed
that allocation but did not establish a timing fix for Unicode. Both batches
are retained in local receipts. The compensated vector kernel is unchanged.

For that Unicode workload, candidate/installed ratios in request-pair order were
0.991, 0.877, 0.664, 1.426 and 1.129. Median paired change was -0.92%, whereas
the ratio of separately computed medians was +26.48%. Installed requests ranged
37.892–86.225 ms and candidate requests 37.542–75.618 ms. These are different
summaries of five variable pairs, not proof of a 26% branch-induced regression
or proof of no regression. Per-stage/CPU timing was not collected. The original
non-ASCII expansion/context verification loop remains byte-identical; the new
private metadata and identity-offset conditional still add surrounding work.
