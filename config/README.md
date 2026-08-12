# Security policies

`file_crypto_worker.security.json` is intentionally scoped to the native
PBLang crypto worker. The worker reads requests only from a fresh
`/tmp/pb-mcp-crypto-runtime` queue, which the server creates and verifies with
mode `0700`, and accepts only random 32-character lowercase hexadecimal request
identifiers. The project filesystem stores only the reproducible worker binary
and non-secret integrity metadata.

The C99 worker has no argv dependency. It scans only the fixed private queue,
then atomically claims at most one marker-last request. Concurrent callers wait
with a bounded deadline for their own random request ID, so one worker cannot
consume an unbounded batch or cause another caller to read a premature result.
This keeps passphrases out of argv, environment variables, process listings,
logs, and stdout while preserving concurrent request isolation and avoiding
ambient `/tmp` discovery.

Queue file reads are therefore inside this worker's authenticated local trust
boundary and are not configured as external taint sources. Argument,
environment, network, and interactive inputs remain tainted. The worker still
checks every request field, byte limit, salt and nonce size, operation name,
AES-GCM authentication tag, and its PBKDF2 implementation before publication.
