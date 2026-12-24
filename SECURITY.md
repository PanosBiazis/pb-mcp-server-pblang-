# Security Policy

## Reporting a Vulnerability

Please report suspected security or privacy vulnerabilities privately via [GitHub Security Advisories](https://github.com/PanosBiazis/pb-mcp-server-pblang-/security/advisories/new) rather than opening a public issue.

When submitting a report, please include:
- A clear description of the issue and affected `.sapp` module(s) or command(s)
- Minimal reproduction steps and expected vs. observed behavior
- Output of `pblang --version` and host OS/architecture

Please avoid including real credentials, secrets, or sensitive personal/local paths in reports.

## Scope & Hygiene

- Prefer least-privilege sandbox flags (`--sandbox` / explicit `--deny-*`) when executing untrusted inputs.
- Keep `.env`, private keys (`*.pem`, `*.key`), local databases (`*.sqlite`, `*.db`), and generated binaries outside version control.
