# Exact text edit preview

`text_edit_preview` provides a portable, bounded editing contract to any MCP
client. It accepts caller-supplied text and returns a candidate. It does not
open files, apply a patch to disk, run commands, or grant permission.

Input: `{text, edits:[{start,end,expected,replacement}]}`. All fields are required;
unknown properties are rejected. Offsets are zero-based Unicode scalar indexes,
not UTF-8 bytes, UTF-16 units or grapheme clusters. Every half-open `[start,end)`
range refers to the **original** text. Edits must have strictly increasing starts
and non-overlapping ranges. Adjacent replacements are allowed. Empty ranges
insert text; two edits with the same start are rejected, including insertions.

`expected` must match the original slice exactly. There is no fuzzy matching,
canonical Unicode normalization, case folding or newline conversion. The whole
batch validates before a candidate is composed. A later mismatch rejects the
whole batch; it does not return a partially modified result. Caller data is not
mutated. Empty batches and empty source text are valid.

Limits: 64 edits; 32,768 UTF-8 bytes each for source, each expected text and each
replacement; 131,072 bytes across source/expected/replacement inputs; 65,536
result bytes. JSON escaping adds transport bytes and is subject to the separate
guard response cap. Fixed error strings do not include source or expected text.

Output includes `text`, `changed`, `edit_count`, byte counts and explicit
`filesystem_checked:false`, `filesystem_written:false`, `effects_performed:false`,
`permission_granted:false`, `persisted:false`, `safe_to_log:false`. An empty or
identity edit can succeed with `changed:false`.

This is not Codex apply_patch syntax or Claude Edit syntax, and is not a claim
that Antigravity lacks editing. It supplies one consistent preview contract.
A later file writer must independently authorize the target, verify the actual
file is still the expected version and publish safely. This helper provides no
filesystem TOCTOU protection. Source and result can be sensitive; do not log
them automatically. See `examples/agent_edit.sapp` for synthetic usage.
