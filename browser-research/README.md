# CVX Browser KDF Research Prototype

This directory contains an isolated browser-side Argon2id adapter prototype for ADR-013. It is not connected to the CVX application, envelope parser, encryption/decryption flow, or public decryptor.

## Status

- Strict UTF-8 password conversion and input validation: implemented.
- Dedicated one-shot module Worker wrapper: implemented.
- Fixed ADR-013 Argon2id parameters in the Worker: implemented.
- Dependency admission for hash-wasm: **not complete**.
- Browser KAT execution and Python/browser parity: **not yet run**.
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

## Run the validation-only tests

With Node.js available:

```sh
node --test browser-research/argon2id.test.mjs
```

These tests cover password encoding and validation only. They do not execute Argon2id because the dependency is not admitted yet.

## Security limitations

- This is prototype code, not a production password KDF service.
- A Worker improves responsiveness and provides a termination boundary; it is not protection against malicious same-origin code.
- Terminating a Worker does not prove that all secrets or WebAssembly memory were securely erased.
- Application-owned byte buffers are cleared on a best-effort basis.
- The module-local busy guard is not a cross-tab, cross-worker, or system-wide resource limit.
- No derived key is persisted or logged.
- Do not use this prototype to protect sensitive information.
