# Releases

This project uses named source snapshots so a checkout can be reproduced and compared without replacing a working installation.

## Source snapshot · 2026-10-11

- **Application source base:** [`5fb70bffba2233bf2c9470b7038e97555062520f`](https://github.com/PanosBiazis/pb-mcp-server-pblang-/commit/5fb70bffba2233bf2c9470b7038e97555062520f). The snapshot adds repository navigation and this guide; it does not change application behavior.
- **Snapshot tag:** [`snapshot-2026-10-11`](https://github.com/PanosBiazis/pb-mcp-server-pblang-/releases/tag/snapshot-2026-10-11). The GitHub release resolves to the exact documentation commit on `main`.
- **Distribution:** prerelease source snapshot. GitHub provides source archives; no installable binaries or platform packages were built or attached for this snapshot.

### Start here

The [README](README.md) remains authoritative for commands, supported modes and current limitations. Use the compatible PBLang runtime and dependencies it specifies. A version label alone does not establish runtime or backend compatibility; record the actual runtime revision and binary hash when reproducing a result. This snapshot does not select or certify a new runtime installation.

### Dependency record

These files are preserved from the source base, without dependency upgrades:

- [`pblang.toml`](pblang.toml), SHA-256 `c49f0277beed42689b908beacda2eb4ab626374ccb1835013469c375085d2999`.
- [`pblang.lock`](pblang.lock), SHA-256 `09fa447028ce1b420f5906dd0698d72932aeea9350075943a9cd21a7d3f4d527`.

Sibling dependencies may require separate repositories and are not automatically included in GitHub source archives. Follow the documented dependency setup before running the product.

### Validation and limits

The documentation refresh checks the newly added relative links, intended two-file change, whitespace, and newly added content for local paths or credentials. It verifies the repository remains private and the delivered commit reaches remote `main`.

No new runtime, installation, hardware or cross-platform tests are performed for this documentation snapshot. Existing test and audit results remain scoped to their original revisions and environments. This release does not convert unavailable, blocked or unrun hosted CI into a pass, and does not certify production readiness.

### Reproduce or return to an earlier snapshot

Check out the release tag in a separate working directory and follow the README. Preserve uncommitted work before switching versions. Existing installations are unchanged by downloading this snapshot.
