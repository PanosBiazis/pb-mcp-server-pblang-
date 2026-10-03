# Controlled modularity planning

`module_contract_plan` performs bounded static compatibility planning using
PBLang's `stdlib:controlled_modularity.sapp`. It accepts an already acquired JSON
contract and resolves one root's dependency closure. It does not read a file,
discover or import providers, install packages, execute modules, or grant runtime
permissions. The descriptor catalog and capability availability are caller claims.

Arguments have a closed schema:

| Argument | Contract |
| --- | --- |
| `contract_json` | Required string, at most 262,144 UTF-8 bytes. |
| `root` | Required identifier, 1–64 ASCII letters, digits, `_`, `-`, or `.`. |
| `available` | Optional array of at most 64 unique identifiers with the same bounds; omission means no available capabilities. Explicit null is rejected. |

The string schema uses `maxLength:262144`; shared JSON admission additionally
enforces the UTF-8 byte bound. Contracts use
`format:"pblang.controlled-modularity.v1"` and exactly one `modules` array.
Every module declares `id`, canonical SemVer `version`, `interfaces`,
`capabilities`, and `dependencies`. The shared validator limits contracts to 64
modules, 16 interfaces/capabilities/dependencies per module, 256 dependency edges,
JSON depth 12, 16,384 JSON items and 8,192 lines. Unknown fields, duplicate JSON
keys and malformed versions are rejected, including in unselected modules.

For example, a standalone module can be planned with this `tools/call` argument:

```json
{
  "name": "module_contract_plan",
  "arguments": {
    "contract_json": "{\"format\":\"pblang.controlled-modularity.v1\",\"modules\":[{\"id\":\"example_provider\",\"version\":\"1.0.0\",\"interfaces\":{\"value\":\"1.0.0\"},\"capabilities\":[],\"dependencies\":[]}]}",
    "root": "example_provider"
  }
}
```

Each dependency requires `slot`, `module`, `version`, `interface`,
`interface_version`, `optional`, and `fallback` (null or a provider identifier).
Package and interface versions are exact pins. An absent optional provider gets
an explicit disabled binding, or the declared fallback satisfying the same pins.
An incompatible present provider is rejected; it does not trigger fallback.
Selected dependency cycles and missing declared capabilities are rejected.

Successful `pblang.module-plan.v1` results have dependencies-first `order` and
bindings sorted by consumer and slot. Failure plans have `ok:false`, a fixed
diagnostic `code`, empty order/bindings, and at most validated module/slot IDs.
Invalid contracts return `invalid_contract` without returning the input. Invalid
identifier/capability claims return `invalid_request`. Invalid outer arguments
raise a fixed bounded error, surfaced by the offline protocol as a generic tool
input error. Valid failure plans remain structured tool results: clients must
check the plan's `ok`, not only MCP `isError`.

Every returned plan explicitly contains `plan_only:true`,
`capability_source:"caller_claims"`, `permission_granted:false`,
`capability_claims_verified:false`, and `execution_performed:false`. A successful
plan establishes consistency of the supplied declaration, not implementation
compatibility, installed availability, actual device support, or authorization.
Valid identifiers and selected binding metadata are returned as untrusted caller
data. Raw malformed contracts and unknown fields are not returned or persisted.

The functional registry marks this tool `complete` because its advertised
operation is the implemented static planner. This does not describe module
execution as complete; `plan_only:true` remains explicit in every result.
`tests/semantics/pb_mcp_modularity_test.sapp` covers standalone/integrated plans,
required absence, exact pin failures, cycles, optional fallback/disablement,
capability claims, request/JSON bounds, privacy, unchanged inputs, and offline
protocol/schema agreement. Test coverage does not qualify every platform or
attest real providers.
