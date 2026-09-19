# Context budget selection

`ai_context_budget` is an independently implemented PBLang tool. It selects
identifiers using caller-supplied costs; it does not read documents, estimate
tokens, summarize content, load a model, train, persist data or contact a service.

Required items reserve their cost first. Optional items are considered in input
order and included when their cost fits. Returned identifiers preserve input
order. An optional item that does not fit does not prevent a later smaller one
from fitting. This greedy policy does not claim an optimal knapsack solution.
Insufficient room for required items produces an error, never silent omission.

The request has exactly `items`, `budget` and `reserve`. Each item has exactly
`id`, `cost` and `required`. Costs, budget and reserve are whole numbers from
zero to 1,000,000; reserve cannot exceed budget. IDs are unique nonempty strings
of at most 128 characters. The MCP request admits at most 4,096 items. These
are service admission bounds, not PBLang program or project limits. The transport
frame limit also applies. Avoid putting private content into identifiers.

For budget 10, reserve 2, and items `(optional,5,false)`, `(required,4,true)`,
`(small,2,false)`, the result selects `required` and `small`, uses cost 6 and
leaves cost 2. Reserve is accounted separately from used and remaining cost.
The algorithm performs two linear passes and stores IDs, not prompt bodies.
No comparative performance improvement is claimed.

See `examples/context_budget.sapp` and `tests/integration/context_budget_test.sapp`.
The installed offline profile exposes the tool with the same input validation
and fixed error behavior as the other numeric/document/graph tools.
