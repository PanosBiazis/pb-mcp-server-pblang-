# Bounded caller-data comparisons

Offline 0.19.0 and the full MCP expose `data_compare_json` and
`data_compare_numeric`. These are two new implementations, not aliases for the
existing keyed-record `data_diff_jsonl` operation. Both are read-only PBLang
functions over explicit caller data; neither reads files, runs models, collects
context, stores results nor applies changes.

Both require baseline and current and accept integer max_changes 1..128 (default
32). Schemas are closed. Arguments are limited to 16384 serialized UTF-8 bytes;
results to 65536 bytes. Invalid inputs receive fixed errors. Every value is
validated before comparison, even beyond a detail cap. Complete difference counts
and equality/tolerance decisions remain available when details_truncated is true.

## JSON values

Pass decoded JSON values, not JSON text strings to be parsed. A string containing
JSON is compared as a string. Admission limits per value: root depth 0 through 8,
512 nodes including containers and scalar values, 128 keys per object, 256 items
per array, 2048 UTF-8 bytes per string or key. Numeric magnitude is at most 1e100.
Object keys do not count as nodes but have their own byte/width bounds.

Objects are traversed by sorted key; arrays by position. Type changes are distinct
from value changes: false differs from 0, and an absent field differs from null.
Added, removed or type-changed subtrees produce one change at their root; other
changes are counted at leaves. An array insertion can therefore produce multiple
positional changes. No identity-based alignment, edit script or JSON Patch is
produced. Strings/keys are case-sensitive, without Unicode normalization.

Rows contain path, kind, before_type and after_type, without scalar values. Paths
use JSON Pointer escaping (`~` -> `~0`, `/` -> `~1`); the root path is the empty
string. Missing values use the type label `missing`. Path keys can be sensitive.
Input duplicate keys have already been handled by the transport parser; this
operation cannot recover duplicate occurrences or original numeric spellings.
Numbers use binary64 equality, not exact decimal or bigint equality.

## Numeric series

Each array contains up to 256 finite numbers with magnitude <=1e100. Absolute
and relative tolerances default to zero and must respectively be in 0..1e100 and
0..1. Booleans, nulls, numeric strings and non-finite values are rejected.
Two common-position values pass exactly when:

`abs(a-b) <= max(absolute_tolerance, relative_tolerance * max(abs(a),abs(b)))`

The comparison is symmetric and inclusive at the threshold, using binary64
arithmetic. It is not a statistical test or an exact decimal comparison. Rows
identify added/removed indices and outside-tolerance indices with derived absolute
and relative errors. Unequal lengths always prevent within_tolerance:true.
Maxima cover every common position, including those within tolerance; no common
positions means null maxima. Relative error is zero for a zero/zero pair.

## Privacy and acceptance

Both results declare input_values_included:false, safe_to_log:false,
automatic_deletion:false and semantic_equivalence_verified:false. Paths and
numeric errors can disclose caller information despite excluding original values.
Do not automatically log or share results. External clients control their own
retention; these flags do not enforce a client policy.

See examples/data_comparison.sapp and pb_mcp_data_comparison_test.sapp for full /
offline / direct parity, input immutability and routing. DataComparisonTests in the
transport suite uses independent Python oracles, seeded synthetic cases, strict
bounds, private-error tests, recovery and source-hidden package execution.
Candidate qualification does not activate clients, refresh an open GUI or prove
all-platform safety, full catalogue functionality or lower resource usage.
