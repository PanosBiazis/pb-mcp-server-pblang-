# Secure OpenSSH slice

This slice replaces the three Rust-compatible SSH/SFTP plans with tested
PBLang-native policy and process orchestration. Cryptographic SSH transport is
provided by a descriptor-held, fixed system OpenSSH executable; no Rust source
was added.

## Security properties

- strict host-key verification against explicit project-confined `known_hosts`
- one DNS resolution and pinned IPv4 connection with the original host retained
  as the host-key identity
- password, keyboard-interactive, agent, proxy command, local command, tunnel,
  X11 and forwarding paths disabled
- private key and known-hosts bytes copied into immutable mode-0600 anonymous
  kernel files before child execution
- bounded wall time, memory, output, stdin, process group and download size
- real SFTP batch protocol rather than the Rust reference's SCP wrapper
- descriptor-confined upload snapshots and no-replace download publication by
  default; atomic content visibility is reported honestly per filesystem

## Verification

- `pblang_linux_process`: configurable child file ceiling and empty argv entry
- `pblang_linux_dirfs`: private immutable/mutable inheritable descriptors
- `pblang_openssh_client_contract`: strict policy and malformed-input denial
- `pb_mcp_openssh_contract`: isolated real `sshd`, SSH exec, binary upload,
  binary download, exact SHA-256, second-download no-replace denial and
  descriptor/root cleanup postconditions

The benchmark measures only deterministic PBLang policy/status construction.
It deliberately does not present localhost SSH handshake time as a programming
language comparison.

Twenty warm samples of 200 status constructions measured `0.396917 ms` median
and `0.403728 ms` p95 per construction. Network, process startup, key exchange
and cryptographic transport are intentionally excluded from this number and
are exercised by the real isolated-server contract instead.

The project checkout is on exFAT, which cannot persist Unix private mode bits.
The production adapter therefore copies project-confined key material into a
verified mode-0600 sealed anonymous kernel object before OpenSSH starts. This
protects child handoff but does not retroactively encrypt the source credential
at rest; deployments should provision that source through an encrypted volume
or secret-management boundary.
