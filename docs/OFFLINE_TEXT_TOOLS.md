# Offline text tools: one qualified parity group

The offline profile exposes these 17 existing tool identities in addition to the
previous 46 tools. Each dispatches a real PBLang computation with independently
specified result fixtures. This is one bounded group, not complete Rust/PBLang
parity or fulfilment of a 1,000+ tool target. The legacy parity/readiness JSON is
an identity reference, not proof of current runtime functionality.

| Tool | Actual operation |
| --- | --- |
| `compress_ws_collapse` | Trim/collapse horizontal whitespace separately per line |
| `compress_simplify_whitespace` | Flatten ASCII whitespace into single spaces |
| `compress_markdown_links` | Keep simple Markdown link/image labels |
| `compress_unified_diff_stats` | Count diff additions/removals/hunks and header paths |
| `compress_truncate_lines` | Clip long lines before the total output budget |
| `summarize_diff_file_list` | Return sorted unique normalized diff header paths |
| `compress_fenced_code_blocks` | Replace triple-backtick fenced regions with a marker |
| `compress_markdown_frontmatter` | Remove closed leading frontmatter |
| `compress_unique_lines` | Keep first exact nonblank line occurrences |
| `compress_lines_head` | Select first logical lines |
| `compress_lines_tail` | Select last logical lines |
| `compress_collapse_blank_lines` | Collapse blank-line runs |
| `compress_dedent` | Remove common space/tab indentation |
| `summarize_headings` | Extract simple ATX heading rows |
| `summarize_markdown_toc` | Render an indented heading list |
| `summarize_token_estimate` | Compute counts and a deterministic token heuristic |

All names already exist in the legacy identity map and the full PBLang text API.
There are no extra alias tool names, placeholders or metadata-only implementations.
`src/text_compute.sapp` owns the unchanged 39 pure text function bodies extracted
from `src/text_tools.sapp`. The latter retains its previous named API and full
router dispatch through forwarding functions; its two file-reading operations
remain there. The offline package contains the pure module and bounded adapter,
not `text_tools.sapp` or `security.sapp`. It never routes `summarize_file` or
`summarize_multi_file`.

## Offline contract and differences from the full profile

For the original sixteen operations, only inline `text` is required; empty text is valid. Inputs are limited to
**16,384 UTF-8 bytes and 2,048 LF-separated logical lines**. JSON Schema's
`maxLength` is a scalar bound; the stricter UTF-8/line limits are documented in the
schema and enforced at runtime. Optional `max_chars` is an integer in 1..8,192,
default 4,000. Unicode scalar budgets do not promise grapheme alignment.

The canonical optional operation fields retain their existing defaults and bounds:
`max_line_chars` 16..512 (120), `max_paths` 4..500 (200), `max_lines` 1..10,000
(200), `head_lines` and `tail_lines` 1..10,000 (80), `max_headings` and `max_entries`
1..200 (40). Each field is accepted only by its named operation. Unknown keys,
legacy aliases, non-string text, null/bool/fractional bounds and oversized inputs
are refused. Missing operation options use defaults; explicit null does not.

The offline profile intentionally has tighter input/output admission than the full
profile. It uses the same computations for admitted input. Full-profile schemas,
file access policy and existing names remain unchanged. String/array results appear
under `structuredContent.value`; map results keep their original fields, matching
the generic protocol's structured-content projection. The text content block is
JSON of that structured projection in the offline protocol.

`max_chars` is the original operation-specific budget: generally a string clip,
or the total payload characters of returned paths/headings. For token estimation
it is a reported output preference, not truncation of input or an exact tokenizer.
The whole structured result is capped at **65,536 serialized UTF-8 bytes**, and the
existing final transport response cap also remains in force. Oversized results are
refused with a fixed tool error, without dumping input or partial output.

## Interpretation and privacy

Transformations are intentionally lossy when their named operation removes or
clips text. The Markdown routines use simple fixed patterns/line scans, not a full
Markdown parser. Headings inside fenced code can be included. An unclosed fence
omits the rest; unclosed leading frontmatter is preserved. Tail selection counts a
trailing LF as an empty logical line. Dedent counts each tab as one scalar, not a
display-column expansion. Diff paths are strings only and are never opened.

Returned text/path/title data may be sensitive: `safe_to_log:false` is part of the
descriptor explanation. These are read-only computations over untrusted caller
content, with no filesystem/network/model/execution, permission grants or automatic
instruction loading. They are not sanitizers or evidence of factual correctness.
Malformed requests return a fixed bounded error and the connection remains usable.

## Evidence and use

`tests/fixtures/offline_text_cases.json` retains one distinct positive oracle per
original tool. The keyword tool has separate native and independent-oracle transport tests. `tests/semantics/pb_mcp_offline_text_test.sapp` verifies the offline surface,
existing facade and full MCP projection against those results, plus private errors,
empty inputs, exact UTF-8/scalar/line bounds and absence of file tools. The existing
`pb_mcp_deterministic_text_contract_test.sapp` guards the extracted pure API.
`OfflineTextTransportTests` builds a sealed release, hides the checkout's source
folder, exercises every tool with malformed requests and recovery, verifies
read-only descriptors and confirms the host security module is absent.

Example request:

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"compress_dedent","arguments":{"text":"  α\n    β","max_chars":100}}}
```

Its `structuredContent` is `{"value":"α\n  β"}`. This source change prepares a
candidate; publication to main alone does not activate a client installation.
Descriptor-byte growth is reported separately. No initial-context token savings,
model recall or universal client integration is claimed.

## Keyword-ranked context (offline 0.13.0)

`summarize_rank_lines_by_keywords` adds one existing full-server computation to the
offline profile (62→63 total tools; no new global catalog identity). It returns
`value: [{line, score, text}]`, selecting useful lines for an assistant from supplied
text. Required `keywords` contains 1..100 ASCII tokens of 1..128 characters using
letters, digits or underscore. Optional `top_lines` is 1..200 (default40).

Scores count case-insensitive whole ASCII token occurrences. Repeated keywords,
even with different case, do not multiply scores. Ties preserve source line order;
zero-score lines are omitted. Greek and other Unicode source text is preserved,
but keywords are ASCII-only. This is lexical selection, not semantic inference.
`max_chars` clips the input prefix **before** ranking, so later lines are unscanned
and a final token or line can be partial. Line numbers are one-based in that prefix.
The usual UTF-8/line/result bounds apply. No files are read or models loaded.

Example: text `noise\nparser failed\nparser cache parser`, keywords `["parser"]`
returns line3/score2 followed by line2/score1. This is a context-selection helper;
returned text remains private untrusted data. The shared computation and full-server
schema remain unchanged. A prepared package is not an activated client release.
