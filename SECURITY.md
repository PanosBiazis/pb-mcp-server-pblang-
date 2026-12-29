# Security Policy — PB-MCP-Server (`v1.0.0`)

## Supported Versions

| Version | Supported | Notes |
| :--- | :---: | :--- |
| `1.0.x` | ✅ Yes | Active Public Edition (`100%` Pure `PBLang`, `1,033` live MCP tools, `275` offline sealed tools) |
| `< 1.0.0` | ❌ No | Pre-release / release-candidate snapshots; upgrade to `v1.0.0` |

## Reporting a Vulnerability

Please report suspected security or privacy vulnerabilities privately via [GitHub Security Advisories](https://github.com/PanosBiazis/pb-mcp-server-pblang-/security/advisories/new) rather than opening a public issue.

When submitting a report, please include:
- A clear description of the issue and affected `.sapp` module(s) or command(s)
- Minimal reproduction steps and expected vs. observed behavior
- Output of `pblang --version` and host OS/architecture

Please avoid including real credentials, secrets, or sensitive personal/local paths in reports.

## Scope, Honest Verification & Hygiene

- Prefer least-privilege sandbox flags (`--sandbox` / explicit `--deny-*`) when executing untrusted inputs.
- All HTTP/SSE endpoints enforce strict Content-Security-Policy (`Zero-JS`), anti-SSRF checks, secret redaction, and fail-closed capability admission.
- **Honest Verification Boundary:** Linux & macOS handle-confined filesystem backends are verified ready; Windows `NtCreateFile` handle confinement is implemented and explicitly marked `windows_physical_verification_pending: true` (fail-closed) until `tools/run_windows_dirfs_matrix.sapp` is executed on a physical Windows `x86_64` host. Emulated Windows `PE32+` runs never spoof physical host verification.
- Keep `.env`, private keys (`*.pem`, `*.key`), local databases (`*.sqlite`, `*.db`), and generated binaries outside version control.
