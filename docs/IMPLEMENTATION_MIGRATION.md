# Retain, disable and replace implementations

The requested end state is optimized PBLang implementations of the useful
functionality behind the current foreign blocks, with retained legacy source
that can be explicitly disabled instead of deleted. A replacement must pass
compatibility, security, portability and resource measurements before activation.
No performance advantage is presumed from its implementation language.

Decoded Supabase/Vercel metadata now has an independent PBLang projection and
lazy implementation selector. The retained wire decoder stays active until its
additional guarantees have equivalent coverage; see [SERVICE_PROJECTION.md](SERVICE_PROJECTION.md).

## Implemented switching seam

`src/implementation_switch.sapp` is a pure PBLang library for selecting a lazy
constructor. The caller supplies an exact boolean and a named implementation.
It executes exactly one selected factory, or throws without executing either
factory when disabled or unavailable. A failed constructor is not retried and
does not activate another implementation. This matters for desktop, browser,
network and file operations that could have partially performed an effect.

```pblang
let Implementations = import("src/implementation_switch.sapp");
let service = Implementations.open(true, "pblang", map{
    pblang: fn() { return new_pblang_service(); },
    polyglot: fn() { return retained_foreign_service(); }
});
```

The constructor functions in this schematic example belong to the embedding
application. Changing the first argument to `false` disables construction;
selecting `polyglot` explicitly restores an available retained implementation.
This requires no source deletion or manual rewriting of the other implementation.
Names are local code/configuration choices and are not exposed as MCP arguments.

The [backend cleanup contract](DESKTOP_BACKEND_CLEANUP.md) supports explicit
closure after selecting an implementation; it does not automatically close
arbitrary libraries. Native AT-SPI loading is limited to one attempt per worker
and its code mapping remains resident until worker exit.

Factories must be lazy: do imports, native loading and startup inside the chosen
function, not while constructing the map or importing its owning module. This
library does not suppress arbitrary side effects performed before it is called.
It is not a sandbox, a compiler conditional-compilation directive, or a global
switch for every raw FFI/polyglot entrypoint. Existing runtime capabilities and
verified release admission remain necessary. It selects new instances; disabling
an already active session still requires that session's explicit Stop/cleanup.

The experimental window and [selected-text target](DESKTOP_TEXT_TARGET.md) use
this seam and default to disabled. Their C
source remains intact and the installed release excludes the experimental ABI.
The pure PBLang target policy already lives outside the temporary OS boundary.
The response-metadata candidate now has its own [explicit selector](BROWSER_RESPONSE_POLICY.md).
Its retained HTTPS path stays active because the pure PBLang sustained-load
performance gate has not passed. Other existing foreign blocks have **not**
yet been connected to this switch.

The selected-text backend also uses a [pure PBLang lifetime-event policy](DESKTOP_TARGET_LIFETIME.md).
The temporary native boundary supplies bounded event tuples; revocation decisions
and permanent closure stay in PBLang. This replaces no complete external library
and retains the disabled predecessor source and explicit activation gate.

The [response policy migration](BROWSER_RESPONSE_POLICY.md) adds a pure PBLang
metadata validator with matching retained-function tests. It keeps TLS, wire
parsing, decompression and credentials at their reviewed boundaries. Native
source is retained as a candidate; no performance-based activation is implied.

## Bounded dependency inventory

[Machine-readable inventory](POLYGLOT_DEPENDENCY_INVENTORY.json) records 66
explicit Python/C blocks under this repository's `transport`, `tools`,
`maintenance` and `tests`, with source SHA-256, Python AST imports, parsable
embedded-source imports and C include names. Extraction used the retained
PBLang polyglot builder; the extracted foreign code was not executed by the
inventory step. The separate verification tools do execute reviewed fixture code.

This inventory does not enumerate every transitive dependency, dynamic import,
loaded shared library, OS service, retained-runtime implementation or other
project. For example, generated/interpolated source needs a separate review.
Tests are labeled separately from runtime boundaries. No external disk, account
or protected reference tree was scanned for this particular inventory.

## Migration order and acceptance criteria

| Component | Current boundary | PBLang replacement and required evidence |
| --- | --- | --- |
| Framing, session states and validation | Python JSON, buffers, selectors; PBLang protocol/policy | Move remaining pure framing/state logic to bounded PBLang readers; prove pre-allocation byte limits, cancellation and unchanged transcripts. Keep OS descriptor readiness as an explicit boundary until supported natively. |
| Release manifests, paths and archives | Python hashlib/pathlib/stat/json/zipfile | Reuse PBLang crypto, serialization and safe-file contracts. Match inventories; reject traversal, links, races and unbounded decompression; measure RAM, CPU and temporary disk. |
| Compression and image conversion | zlib/Pillow in selected tools; GTK image loader | Reuse PBLang PNG validation and add independently tested codecs. Check malformed streams, dimensions, checksums and exact pixel output. Preserve bounded decode before using a replacement renderer. |
| UI and rendering | GTK4, GLib, GObject and libc shim | Stable PBLang widget/event interfaces, responsive Stop, accessible labels, bounded queues and explicit texture ownership. A PBLang wrapper alone is not a GTK replacement. |
| Window identity/input | Xlib/Xrandr and the experimental X11 ABI | PBLang lifetime/selection policy plus reviewed platform bindings; reject stale/reused targets and unsupported delivery. GTK4 currently fails core-event text acceptance. Do not silently switch to global input. |
| Selected-field Unicode insertion | libatspi, GObject, GLib and local accessibility IPC | PBLang selection, path revalidation and lifecycle are implemented. Native GTK insertion works, but password-mode detection fails. Keep disabled until a reliable field contract, lifetime tracking, consent UI and containment pass. Retain both experimental implementations. |
| Processes and containment | Python subprocess/resource/signal, Linux service manager | PBLang lifecycle/orchestration with inherited descriptors, owned process groups, disconnect cleanup and the same OS restrictions. Replacing orchestration must not remove containment. |
| HTTPS, authentication and streaming | Python ssl/socket/http/urllib, crypto and OS trust store | Implement PBLang protocol logic with audited TLS/crypto primitives, certificate/hostname validation, destination policy and bounded retries. Do not invent ad-hoc cryptography or label wrappers as a new TLS implementation. |
| Browser integration | Browser engine and process/protocol adapters | PBLang protocol/client state with real browser acceptance and origin/permission checks. Replacing the adapter is distinct from replacing a full browser engine. |
| Maintenance/test supervision | Python AST/unittest/tempfiles/statistics/ctypes | Migrate deterministic checks and measurements first, retaining independent comparison oracles. Replace OS fixture control only after equivalent failure cleanup is demonstrated. |

For each row, retain the old source, define a versioned public contract, add a
PBLang candidate behind the explicit selector, and run old/new parity tests on
identical workloads. Record warmups, repeated samples, medians and percentiles
for CPU, peak memory, output size and temporary storage. Hardware acceleration
requires parity and measured benefit with a deterministic fallback. Activate
only after the relevant security and platform gates pass. Rollback is an
explicit local selection; it must not silently replay an uncertain operation.

The switch itself passed a capability-denied PBLang suite: disabled factories
never run, only the chosen constructor runs, retained source remains usable,
malformed policies are rejected, and failure does not invoke fallback/retry.
This proves the local selection contract, not completion of the migration or a
language-wide compiler feature. PBLang now also provides
`stdlib:implementation_switch.sapp`, with `open` and an additional `bind` API
that captures a selected callable without invoking it. Its standard-library
documentation is `docs/IMPLEMENTATION_SELECTION.md` in the PBLang repository.
The current self-hosted frontend exposes callable values as maps and is rejected
by this typed selector; active self-hosted selection remains unsupported.
The PB-MCP local implementation and installed release manifests remain unchanged
until their own compatibility and package gates are run. Compiler/build exclusion
controls and replacements for the rows above remain open.
