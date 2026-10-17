# Inert Browser Document Creation, HTML Interchange & CSP-Locked Page Review (`browser_document_review`)

`browser_document_review` creates, validates, imports (`<article><h1>...</h1>...</article>`), exports, and optionally renders a CSP-locked standalone HTML page for a canonical PBLang browser document (`pblang-browser-document` over `pblang.ui-document.v1`) via `stdlib:browser_document.sapp`.

## Bounds & Safety Contract
- **Modes & Budgets**: Accepts exactly one input mode (`source` for strict `<article>` HTML import up to `16384` UTF-8 bytes; `title` + `blocks` (`0..8` blocks of `h2`, `p`, or `a` with `pb://<id>` links) for creation; or `document` for canonical UI document inspection).
- **CSP-Locked Standalone Page**: When `include_page: true` or `targets` (`<= 16` mappings from `pb://<id>` to `<slug>.html`) is supplied, renders a standalone HTML page with `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'` and `referrer: no-referrer`. Unexported `pb://` links render as disabled `<button disabled>` controls and never invoke OS protocol handlers.
- **Pre-Enumeration Guard**: Checks `type(args) == "map"` and `1 <= len(args) <= 4` in `O(1)` before `map_keys(args)` enumeration.
- **Privacy & Caps**: Returns detached canonical UI document, blocks, and HTML (`contains_document_text: true`, `safe_to_log: false`, `scripts_executed: false`); serialized input and output each `<= 65536` UTF-8 bytes; never echoes rejected caller payloads in error responses.
