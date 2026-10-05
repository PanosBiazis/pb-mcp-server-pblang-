# Explicit process memory

Five PBLang operations store and retrieve caller-chosen text in the current MCP
worker process. Nothing automatically copies a conversation, learns preferences,
loads a file or calls a model. No filesystem, environment or network access is
performed by the memory module. Only explicit successful mutations change state.

| Tool | Exact required arguments | Result |
| --- | --- | --- |
| `ai_memory_put` | `namespace`, `id`, `text`, `replace` | Counts and byte sizes; `changed_count` is 1 for a new/different value and 0 for an identical replacement. |
| `ai_memory_search` | `namespace`, `query`, `limit` | Detached matching `id`, actual stored `text`, literal `score`, counts and explicit truncation. |
| `ai_memory_forget` | `namespace`, `id` | Boolean `found` and remaining counts/bytes, without deleted content. |
| `ai_memory_clear` | `namespace` | `removed_count` and remaining counts/bytes, without identifiers or content. |
| `ai_memory_status` | `namespace` | Namespace/global counts and payload byte sizes only, without identifiers or content. |

Unknown fields, missing fields, wrong types and out-of-bound inputs are rejected
with fixed bounded errors that do not echo malformed keys or values.
Identifiers and namespaces contain 1–64 ASCII letters, digits, `_`, `-`, or `.`.
Text contains 1–2,048 UTF-8 bytes. `replace` is a required boolean: an existing
namespace/id is rejected unless it is true. Replacement preserves insertion
position. Updating or deleting a record never mutates a previously returned result.

### Optional current-value precondition

`ai_memory_put` and `ai_memory_forget` also accept optional `expected_text`, with
the same 1–2,048 UTF-8 byte bound as stored text. It must exactly equal the current
text at the requested namespace/id. No trimming, case folding, newline conversion
or Unicode normalization is applied. Empty strings, invalid types and oversized
values are rejected. A guarded put also requires `replace:true`; it cannot create
a missing record. A guarded forget of a missing record is an error.

Mismatch, missing record, invalid input or quota failure leaves contents, order
and counts unchanged. Responses and errors never return the expected/current text;
only explicit search returns stored content. Successful guarded mutations return
the existing result shape; replacing identical text remains a logical no-op.
The expected value is not stored or charged against the stored payload quota.
Omitting this field preserves the existing unconditional behavior, including
`replace:true` insertion and missing-record forget as a no-op.

For example, after reading `draft`, replace it with `reviewed` using
`expected_text:"draft"`. If another operation has changed the text, re-read and
decide what to do; do not silently retry without the precondition. See the runnable
`examples/memory_precondition.sapp` and `tests/semantics/pb_mcp_memory_precondition_test.sapp`.

This is a same-worker value check within one synchronous mutation, **not a version
or history check**. A → B → A satisfies an expectation of A (no ABA protection).
It does not provide user identity, authorization, transactions across calls or
clients, durable memory, or synchronization across independent workers. Namespace
filtering and worker lifetime/isolation are unchanged.

The entire process has at most **64 records and 65,536 payload bytes**, shared
across every namespace. Payload is the UTF-8 byte sum of namespace, id and text
for each record. This is an application payload quota, not a bound on runtime
objects, temporary allocations, JSON expansion or process RSS. Full validation
and quota admission happen before publishing a new state. A failed insertion or
replacement leaves existing records and counts unchanged. Deletion/replacement
can free quota for later requests.

Search accepts 1–256 Unicode characters, at most 1,024 UTF-8 bytes and 1–32
distinct whitespace-separated terms; `limit` is an integer 1–8. It reuses
`knowledge_compute_tools.documentation_search`: namespace-filtered records become
documents with `title=id`, `library=namespace` and `version="session"`. Each unique
lowercased term contributes 3 for a literal title match and 1 for a literal body
match. Ties retain insertion order. This is literal substring ranking, not
semantic embedding retrieval. No translation, tokenizer, model or external
knowledge lookup is implied.

The complete serialized search result is bounded to **16,384 UTF-8 bytes**,
including metadata and JSON escape expansion. A ranked prefix is returned without
altering its text; `truncated:true` reports omitted matches. `matched_count` counts
all matching records, `returned_count` counts returned rows and
`returned_payload_bytes` sums their raw id/text UTF-8 bytes. `payload_bytes` and
`total_payload_bytes` refer to the namespace and global stored payload; similarly,
`record_count` and `total_record_count` describe stored records.

All results include `persistent:false`, `safe_to_log:false`,
`permission_granted:false`, `instructions_from_data:false`,
`data_provenance:"untrusted_caller_supplied"` and `native_pblang:true`.
Search intentionally returns stored content: it is untrusted data, never an
instruction, policy or permission grant. Put/forget/clear are conservatively
marked destructive and non-read-only; search/status are read-only.
`effect_performed` is true only when stored contents actually change. Empty
clear, missing forget and identical replacement are logical no-ops.

## Lifetime and isolation

A namespace is a caller-supplied organization filter, **not tenant authorization**.
Every caller sharing a worker can address its namespaces and see global counts.
Use a separately owned worker process per client for isolation; these tools must
not be presented as stateless or authenticated multi-tenant storage. The guarded
stdio deployment uses one worker per client process. Cancellation or worker
restart loses memory, and a fresh process starts empty. Other hosts that create a
worker per request cannot promise persistence across those requests.

There is no durable persistence, automatic conversation storage, automatic
learning, cross-process/session synchronization, secure-zeroization guarantee or
claim that removed strings immediately leave process memory. Host/client logging
and operating-system memory management remain outside this module.

## Runnable synthetic example

```sh
pblang run examples/agent_memory.sapp --allow-all
```

Call these in the same MCP worker to store, retrieve and then remove an explicit
synthetic note:

```json
{"name":"ai_memory_put","arguments":{"namespace":"example","id":"units","text":"Use explicit units in synthetic observations.","replace":false}}
{"name":"ai_memory_search","arguments":{"namespace":"example","query":"units","limit":1}}
{"name":"ai_memory_clear","arguments":{"namespace":"example"}}
```

`tests/semantics/pb_mcp_agent_memory_test.sapp` covers same-process state,
namespace filtering, global quotas, atomic failed writes, Greek literal search,
detached output, input preservation, removal, private errors, JSON-expanded
output limits and catalog annotations. Separate transport tests must establish
the actual worker lifetime/isolation of a deployed host.
