# CVX Browser KDF Research Prototype

This directory contains an isolated browser-side Argon2id adapter prototype for ADR-013. It is not connected to the CVX application, envelope parser, encryption/decryption flow, or public decryptor.

## Status

- Strict UTF-8 password conversion and input validation: implemented.
- Dedicated one-shot module Worker wrapper: implemented.
- Fixed ADR-013 Argon2id parameters in the Worker: implemented.
- hash-wasm 4.13.0 is pinned with SHA-512 integrity in this isolated development/test harness only.
- Shared Argon2id vector is tested through hash-wasm in Node.js.
- Actual browser Worker execution and Python/browser Worker parity: **not yet run**.
- Application runtime dependency approval: **not granted**.
- Password-mode encryption: **disabled**.

The Worker imports `hash-wasm` as a package dependency. The package is deliberately not installed or declared here yet because the exact npm registry integrity value, published artifact correspondence, and complete embedded-source licensing/provenance review have not been independently recorded. Do not replace this import with a CDN URL or a floating package version.

## Input profile

- Argon2id version 19
- Memory: 65,536 KiB
- Iterations: 3
- Parallelism: 4
- Salt: exactly 16 bytes
- Output: exactly 32 bytes
- Password: strict UTF-8, non-empty, maximum 1,024 encoded bytes
- Secret and associated data: empty

The wrapper rejects unpaired UTF-16 surrogates before TextEncoder can replace them. The Worker accepts transferred byte buffers only and applies fixed parameters.

## Run the research tests

With Node.js 22 or later available:

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
```

The tests cover strict input validation and execute the shared ADR-013 known-answer vector through hash-wasm. They do not yet execute the actual browser Worker. The lockfile pins the package tarball integrity; the dependency remains isolated from the CVX application.

## Security limitations

- This is prototype code, not a production password KDF service.
- A Worker improves responsiveness and provides a termination boundary; it is not protection against malicious same-origin code.
- Terminating a Worker does not prove that all secrets or WebAssembly memory were securely erased.
- Application-owned byte buffers are cleared on a best-effort basis.
- The module-local busy guard is not a cross-tab, cross-worker, or system-wide resource limit.
- No derived key is persisted or logged.
- Do not use this prototype to protect sensitive information.


See [ADR-017](../docs/ADR-017-LOCKED-JAVASCRIPT-ARGON2ID-COMPATIBILITY-HARNESS.md) for the package pin, lockfile integrity, source inspection, and remaining supply-chain limitations.
