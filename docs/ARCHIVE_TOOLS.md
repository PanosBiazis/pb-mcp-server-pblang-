# Native bounded archive tools

`archive_pack`, `archive_inspect`, `archive_unpack` and `archive_view` are exposed
in both the main catalog/router and the fixed offline MCP profile. Their codec,
validation and dispatch logic is PBLang. The guarded stdio launcher still has a
reviewed Python boundary and uses the retained PBLang host. This change does not
replace all foreign runtime components.

Pack accepts `files:[{name,data_base64}]` and optional `mode:"fast"|"auto"|"store"`.
Inspect/unpack accept `data_base64`. View additionally requires `name` and accepts
`max_bytes` (default4096, maximum65536). Base64 must be canonical. Binary files
are opaque; empty directories have a trailing slash and empty data. A supplied
folder tree is represented by these explicit entries, not an implicit disk scan.

Each request admits at most128 entries, 256KiB expanded bytes in total and1MiB
archive bytes. The stdio frame/time/address-space budgets also apply. Processing
is CPU-only; no GPU/NPU or universal speed advantage is claimed. `fast` skips
building a dynamic Huffman tree; `auto` considers more compression choices and
can produce smaller output. `store` performs no compression.

Inspect/view verify every entry, including CRC and expanded size, before returning
success. Unsupported/encrypted/ZIP64/multi-disk entries, links, traversal and
ambiguous/colliding portable paths fail closed. Returned names/content remain
untrusted and carry provenance flags. A view returns a Base64 prefix and explicit
`truncated`, never active HTML or an executable preview. CRC is not authenticity.

These tools do not write/extract files, read directories, execute data, access
networks, use credentials or automatically unpack nested archives. Hostile files
can still exist inside a valid archive. Filesystem publication requires its own
explicit destination and secure-file policy; it is outside this effect-free
profile. No password encryption or general archive-format conversion is offered.
