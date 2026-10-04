# Optional instruction catalog through existing RAG

`ai_rag_context` retains its caller-supplied-document mode and adds two strictly
disjoint modes. No new tool, execution permission, provider connection or filesystem
lookup is introduced. The normal release ships with an **empty disabled catalog**.

An operator can package reviewed skill documents into a private fixed release using
`src/skill_catalog_config.sapp`. Its data is covered by the existing owner-only
release manifest. The operator verifies original document SHA256 revisions before
packing. Revisions identify an exact snapshot; they are **not authentication or a
trust decision**, and the pure runtime validates their syntax rather than hashing
all documents on every startup. A compromised owner can replace both data and its
manifest. Never publish personal or copied third-party documents in this repository.

## Discovery and exact retrieval

```json
{"catalog":"skills","operation":"search","query":"pdf","top_k":4,"context_chars":1024,"category":"documents"}
```

Search uses the existing `documentation_search` ranker against authorized metadata
only. Lowercase literal overlap, title weight3 and stable input-order ties are
unchanged. Up to32 distinct query terms and256 UTF-8 query bytes are accepted.
An optional category further narrows the operator allowlist; it cannot expand it.
Unmatched queries return an empty list. Multiple matches set `ambiguous:true`;
ranking is not an automatic choice or proof of semantic relevance. Exact names and
stable IDs are useful for resolution. There is no fuzzy/neural search or NFC folding.

Search returns at most8 detached descriptors, no document bodies. `context_chars`
is a shared **JSON-encoded results-array scalar budget**,2..8192: it counts
all descriptor fields, JSON escapes, scores, commas and array brackets. A descriptor
that cannot fit ends selection without partial metadata. `used_chars` equals the
length of that encoded array, including2 for an empty array. The fixed response
envelope and MCP transport wrapping add bounded overhead outside this budget. `matched_count` and `omitted_matches` reveal authorized rows only.

```json
{"catalog":"skills","operation":"read","id":"sample:pdf","revision":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","offset":0,"context_chars":8192}
```

Use the exact ID and revision from discovery. Read returns an unchanged document
slice with zero-based, end-exclusive **Unicode scalar** citation, `next_offset`,
`reached_document_end`, `complete_document`, and detached metadata. Follow offsets until `next_offset:null`;
one response is not necessarily a whole skill. EOF returns an empty end-of-document slice. `complete_document` is true only
when this response contains the whole document from offset0; reaching EOF from a
later offset does not claim earlier chunks were read.
Offsets beyond EOF, stale revisions, unknown IDs, excluded records, mixed catalog/
documents arguments and unknown fields are rejected. Errors never echo inputs.

`kind:instructions` is explicit. `execution` describes prerequisites:
`host_workflow`, `external_provider`, or `pb_tools`. It does not claim that the server
implements those instructions or that the provider is connected. `provider_verified`,
`permission_granted`, `skill_executed`, `resources_opened`, and `network_used` stay
false. `source_ref` is an opaque provenance label, never a path to dereference.
Linked scripts/resources are not bundled or resolved through this API. Use the
original client-authorized skill installation for those dependencies.

## Operator profile and build contract

The configuration has exactly `enabled`, `profile`, `allow_categories`, `records`.
The profile is a public label, **not authenticated client identity**. Each process
gets its own fixed configuration. The existing application access check still gates
`ai_rag_context` before dispatch. Catalog categories only subtract readable records;
there is no request field for identity, path, command, environment or permission.
Default disabled, an invalid configuration, and an empty allowlist never expose data.

Limits:128 records,32 allowed categories,65536 UTF-8 bytes per full document,2MiB
aggregate document bytes,196608 aggregate title/summary/keyword bytes. Metadata
fields have individual limits in `skill_catalog.sapp`. Duplicate IDs are rejected
even in excluded categories. All input records validate before the accessible
subset is detached. Search never scans document bodies; bounded chunks prevent
accidental eager full-catalog output. Instructions remain untrusted even if syntax
inspection finds no warning. `instructions_from_data:false` means that returned
text is never promoted to privileged instructions or executed by the server;
the returned document can of course literally contain instruction text.

`tools/skill_catalog_pack.sapp` accepts an explicit JSON configuration on stdin,
validates it, and emits a PBLang configuration module to stdout. It does not read
source paths, execute the instructions, write/install files, or create a manifest.
The stdin limit is checked after `read_line` allocates its input; this is an
operator build helper, not a hostile-stream preallocation boundary.
Double JSON quoting makes document quotes, backslashes and code fences inert data.
The host must redirect only to a new private candidate, verify original revisions,
retain licenses/provenance, assemble the fixed closure and manifest, and test from
outside the source checkout before activation. No raw private catalog is committed.

Keep mandatory authorization/policy rules eagerly available. Compact client skill
descriptions only after checking that triggers, original full instructions and
resource resolution remain available, with private backups and guarded rollback.
An offline MCP check does not establish that an already-open client reloaded or
that a hosted model successfully discovered/read the skill.

## Compatibility and limits

The general router retains its exact original descriptor and caller-document-only
dispatcher: it cannot read the private catalog, even if the module is populated.
Only the fixed offline protocol passes the trusted internal catalog opt-in.
It advertises the extended descriptor only for a valid enabled catalog with
readable records. Disabled, invalid and empty catalogs retain the exact legacy
description and schema, avoiding a new client schema requirement by default. This
keeps the general router's stateless/multi-user classification honest. The optional
third function argument is not an MCP field and cannot be supplied by a client.

The existing required caller-document fields and results are unchanged in the
first branch of the offline tool's `oneOf` schema. Two closed branches describe catalog
search/read. Clients must support standard JSON Schema `oneOf`; actual client
acceptance is separate from native/transport tests. No tool names were added.

This is local instruction retrieval, not implementation of Adobe/Google/Claude/
OpenAI services, an extension bridge, durable conversation memory or a general
skill installer. Installed defaults and provider availability are independent.
