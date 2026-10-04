# PBLang browser inspection core

For generated Python commands below, first [prepare the PBLang maintenance helpers](POLYGLOT_MAINTENANCE.md). Run them from the source checkout.

`src/browser_inspection.sapp` now drives an owned browser through an injected
Chrome DevTools Protocol transport. It opens a blank target, sets a viewport and
script policy, supplies HTML, reads the real accessibility tree and performance
metrics, then closes that target. The browser executes the rendering work;
PBLang owns the request validation, command sequence and result normalization.
The core is now exposed through the separate installed local MCP profile
described in [BROWSER_PROFILE.md](BROWSER_PROFILE.md). The historical acceptance
results below describe the earlier internal-core slice.

The existing `stdlib:browser.sapp` HTML reader remains separate: it parses page
source without a DOM/JavaScript engine. This new module addresses the real-browser
connection requirement without misrepresenting the reader as a full browser.

## Internal contract

`inspect(args, exchange)` accepts `html`, optional `width`/`height` and optional
`javascript`. Defaults are 1024 × 768 and scripts disabled. The input is checked
before any transport call. The callback is an internal adapter, not an MCP
argument or an implicit authority grant. It receives typed CDP command maps and
must return result objects or throw on errors; it must own and terminate the
browser if communication fails. The core closes a known owned target after
inspection errors as well as success and refuses success if cleanup fails.
It never closes unrelated targets or retries an effectful operation.

The result contains normalized nodes with integer indices/parent indices,
ignored flags, roles and accessible names. It excludes raw CDP/backend handles,
relation sources, URLs and raw CDP `node.value` fields. Accessible names remain
untrusted page data. Chromium can expose ordinary input and textarea content as
`StaticText`/`InlineTextBox` descendant names; contenteditable text can also appear
in names. A page can additionally place sensitive text into its own labels or
headings. Useful labels and descendant text are preserved, not secret-redacted.
Clients must treat returned text as data, not instructions.

Response metadata now states `cdp_value_fields_returned:false` and
`accessibility_names_may_contain_form_values:true`. These fields **replace** the
ambiguous `form_values_returned:false`; callers reading that old field must migrate.
This is a response-field correction within `pb_mcp.browser_inspection.v1`, not
byte-identical response compatibility or a new redaction feature. It applies to
stateless inspection/visits and retained open/step/view, which share `_observe`.
Tool descriptors, permissions and projected names are unchanged. Screenshot
pixels can independently include visible field content. A normal password
control's value was absent from the normalized response in the pinned synthetic
test, but page-authored names and screenshots carry no universal password/secret-
removal guarantee.

Selected performance metrics retain CDP names/units: durations are seconds and
JavaScript heap sizes are bytes. Heap sizes are not total browser RAM, and the
snapshot is not a general request/network trace. The core does not claim that
these metrics establish an optimization or resource saving.

Input HTML is limited to 262,144 UTF-8 bytes, viewport dimensions to 32–1920 by
32–1080, and accessibility output to 2,048 nodes, 128 ancestry levels, 4,096
characters per name and 131,072 total name characters. Invalid/cyclic/missing
parents, duplicate IDs, multiple roots and malformed selected metrics fail
closed. These are inspection budgets, not compiler or application-size limits.
Readiness after `Page.setDocumentContent` is not a promise that asynchronous
page activity, timers or external resources have settled.

## Explicit local acceptance harness

Run the test-owned fixture with a locally reviewed Chrome Headless Shell
installation:

```sh
python3 -I -B "$PB_MCP_MAINTENANCE_DIR/verify_browser_inspection.py" CHROME_HEADLESS_SHELL_DIRECTORY
```

The harness accepts an engine directory, not caller HTML, browser URLs, profile
paths or remote endpoints. It runs only the three page fixtures included in the
repository. It does not install a browser, attach to an existing browser or
change Codex settings. Engine selection is a local operator responsibility;
the harness is not a signed-engine installer or update/provenance verifier.

For these Linux tests, the harness uses the available systemd user manager to
create a random, invocation-owned scope. Bubblewrap supplies private user, PID,
network and mount namespaces. Only system runtime/font files and the selected
engine directory are mounted read-only; HOME and the browser profile reside
in a 128 MiB temporary filesystem. No personal home, external disks, desktop
sockets or browser cookies are mounted. Chromium's own sandbox remains enabled.

CDP travels over inherited private pipes, not a listening debugging port. The
browser's entire scope has a 768 MiB cgroup memory limit, swap disabled, one CPU
quota and 256-task limit; core dumps are disabled. These are test containment
budgets, not reserved RAM or a performance recommendation for all applications.
The harness verifies effective cgroup values and checks that live browser
processes have different network/mount namespaces and zero core-dump limits.
All scope processes are stopped on completion or failure. No relaxed fallback
runs if the required containment setup fails.

The PBLang worker is separately limited to 512 MiB address space and runs with
filesystem, network, HTTP, exec, FFI, spawning, environment, SQLite and graphics
effects denied. Its only job is to compute typed commands and normalize replies.
The retained runtime is still used; this does not complete native runtime/FFI
migration or portable process containment.

## Evidence and limitations, 2026-09-18

- The new PBLang contract suite passed with effects denied. It checks command
  ordering, no effects on malformed input, output minimization, tree bounds and
  integrity, metric validation, failure cleanup and failed-close reporting.
- Two real PBLang-to-browser cases returned 13 accessibility nodes and 11 CDP
  commands each. The same button remained `Before script` with default settings
  and became `After script` when JavaScript was explicitly enabled. Password
  value fields did not appear in normalized output.
- A third, test-owned page containing an infinite JavaScript loop reached its
  four-second deadline during document loading. The worker and browser scope
  were terminated; no matching test scope remained active.
- The tested cached engine reported `HeadlessChrome/150.0.7871.24`, protocol 1.3.
  This observation is not a claim that it is the latest/security-supported engine
  or that its upstream binary integrity has been independently established.
  Only test-owned pages ran, with network disconnected. Production activation
  needs an engine provenance/update policy and a pinned distribution.
- Three PBLang files passed lint; existing analyzer warnings remain. The minimal
  fixture package built without dependencies or machine-specific dependency
  paths. Test page/profile data was temporary and no source engine code was
  copied into this repository.

Observed successful case times were 0.386 and 0.447 seconds on the test host;
these are single observations, not a reproducible before/after benchmark. The
infinite-loop case timed out at approximately 4.004 seconds. Reported heap use
is not summed process memory. No speedup, disk saving or universal support is
claimed.

The separate profile now supplies pinned engine admission, bounded IPC, request
cancellation, descendant cleanup and MCP registration. Ordered input actions now run in the owned page; see [BROWSER_ACTIONS.md](BROWSER_ACTIONS.md).
Remaining work includes persistent interaction and live-page navigation with separately verified network/target
authority, then actual Windows/macOS and other platform checks.
This slice does not connect provider accounts or complete PB-MCP/PBLang 1.0.0.

## Reference contracts

The implementation is original PBLang/Python boundary code, using documented
protocol behavior rather than copied external project source:

- [Chrome Headless](https://developer.chrome.com/docs/automation-and-testing/headless)
- [Chrome DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/)
- [Accessibility domain](https://chromedevtools.github.io/devtools-protocol/tot/Accessibility/)
- [Bubblewrap upstream](https://github.com/containers/bubblewrap)

Viewport screenshots now use the shared PBLang PNG validator; see [BROWSER_IMAGES.md](BROWSER_IMAGES.md).
