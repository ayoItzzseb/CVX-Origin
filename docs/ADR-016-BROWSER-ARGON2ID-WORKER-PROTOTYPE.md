# ADR-016: Browser Argon2id Worker Prototype

**Project:** CVX: Origin  
**Decision:** ADR-016  
**Status:** Prototype source added; dependency admission, browser KAT, and activation blocked  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This is a research prototype only. It is not connected to the CVX encryption application and must not be used to protect sensitive information. Password-mode envelopes remain disabled.

## 1. Context

ADR-013 defines one fixed Argon2id v=19 profile. ADR-014 implements the Python research adapter. ADR-015 selects hash-wasm as the preferred candidate for a controlled browser prototype only, while explicitly withholding runtime dependency approval.

This ADR records the first isolated browser adapter and Worker source. It does not override ADR-008 or admit a package into the application.

## 2. Prototype files

- `browser-research/argon2id.mjs`: strict UTF-8 conversion, surrogate validation, password byte limit, exact salt validation, one-shot Worker lifecycle, cancellation, output-length validation, and a module-local concurrent-operation guard.
- `browser-research/argon2id.worker.mjs`: fixed Argon2id parameter set, transferred input buffers, binary output, generic failure messages, and best-effort clearing of application-owned buffers.
- `browser-research/argon2id.test.mjs`: Node built-in tests for password encoding and input boundaries.
- `browser-research/README.md`: scope, status, test instructions, and limitations.

ADR-017 adds hash-wasm 4.13.0 to an isolated development/test harness with a committed integrity-bearing lockfile. It is not an application runtime dependency. The Worker still requires a browser bundling/serving path to resolve its bare package import; real browser execution remains pending.

## 3. Fixed profile

The Worker hard-codes the ADR-013 values and does not accept cost parameters from callers:

| Parameter | Value |
|---|---:|
| Algorithm | Argon2id |
| Version | 19 |
| Memory | 65,536 KiB |
| Iterations | 3 |
| Parallelism | 4 |
| Salt | 16 bytes |
| Output | 32 bytes |
| Secret | Empty |
| Associated data | Empty |

The wrapper accepts a Unicode string, rejects unpaired UTF-16 surrogate code units, encodes strict UTF-8, rejects empty input and values over 1,024 encoded bytes, and copies a 16-byte Uint8Array salt.

## 4. Worker and failure behavior

- Each request receives a fresh module Worker.
- The main module refuses overlapping derivations in the same JavaScript module instance.
- Password and salt buffers are transferred rather than cloned.
- The Worker validates transferred buffer types and fixed input lengths.
- Only a 32-byte result is accepted.
- The Worker sends generic error codes and never includes password or key material in error messages.
- The caller may cancel through AbortSignal; cancellation terminates the Worker.
- Main-thread and Worker-owned mutable buffers are cleared on a best-effort basis.

A Worker is not a security boundary against malicious same-origin script execution. Worker termination and buffer clearing do not guarantee erasure of WebAssembly internals, runtime copies, immutable strings, or garbage-collected memory. The busy guard is local to one module instance and is not a global resource policy.

## 5. Dependency admission status

The npm package page reports hash-wasm 4.13.0, an MIT license, and zero runtime dependencies. ADR-017 records the exact tarball URL and SHA-512 lockfile integrity, corroborated across several public lockfiles. The upstream MIT license warns that embedded C implementations may carry other permissive licenses. Full per-component attribution review and independent tarball digest recomputation remain open.

Before installing or approving the package, CVX must still record:
- The exact registry tarball URL and integrity digest from npm registry metadata.
- Verification that the registry artifact corresponds to the reviewed upstream release/source.
- Embedded WASM and C source licensing notices and third-party attribution.
- Security policy, advisory review, and maintainer/update process.
- Exact dependency and build-tool inventory, including whether the package's published runtime really has no transitive dependencies.
- Offline bundling, CSP, Worker packaging, supported-browser behavior, and memory lifecycle test results.

No CDN or remote script loading is permitted. No floating version range is permitted.

## 6. Tests and current evidence

The validation-only tests can run with Node's built-in test runner:

```sh
node --test browser-research/argon2id.test.mjs
```

They cover:
- ASCII and multibyte UTF-8.
- Empty password rejection.
- Unpaired high- and low-surrogate rejection.
- Exact and over-limit UTF-8 byte boundaries.
- Exact 16-byte salt validation and defensive copying.

These tests do not invoke Argon2id. The shared vector in `test-vectors/kdf/argon2id-adr013-cvx-independent-cross-check.json` has not yet been run in a browser. Python/browser output equality is therefore not established.

## 7. Consequences

### Completed
- Isolated browser adapter and Worker source added.
- Fixed-profile values are not caller-configurable.
- Strict input policy and validation-only tests added.
- Cancellation and generic failure handling are represented.

### Still blocked
- hash-wasm registry integrity and provenance admission.
- Dependency package manifest and committed lockfile.
- Executable browser build and Worker integration.
- Browser known-answer test using the shared ADR-013 vector.
- Independent Python/browser byte-for-byte comparison.
- Browser memory, latency, cancellation, and repeated-operation measurements.
- Independent implementation review.
- Any password-mode envelope or application activation.

## 8. Required work

- [x] Add isolated browser adapter source.
- [x] Add dedicated Worker source with fixed ADR-013 parameters.
- [x] Add validation-only tests for strict UTF-8 and input limits.
- [ ] Complete hash-wasm registry integrity, source correspondence, and licensing review.
- [x] Add exact development-only dependency pin and integrity-bearing lockfile to the isolated harness (ADR-017).
- [ ] Run browser tests against the shared Argon2id vector.
- [ ] Verify Python/browser derived-key equality.
- [ ] Test Worker cancellation, concurrency, memory use, and supported browsers.
- [ ] Obtain independent review before considering password-mode activation.

## 9. References

- [ADR-008: Cryptographic Dependency and Supply-Chain Policy](ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md)
- [ADR-013: Argon2id Password KDF Profile](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md)
- [ADR-014: Python Argon2id Adapter](ADR-014-PYTHON-ARGON2ID-ADAPTER.md)
- [ADR-015: Browser Argon2id Candidate Evaluation](ADR-015-BROWSER-ARGON2ID-CANDIDATE-EVALUATION.md)
- [hash-wasm 4.13.0 on npm](https://www.npmjs.com/package/hash-wasm)
- [hash-wasm upstream repository](https://github.com/Daninet/hash-wasm)
- [RFC 9106](https://www.rfc-editor.org/rfc/rfc9106.html)

This ADR records an isolated prototype only. It does not approve the dependency or enable password-mode encryption.
