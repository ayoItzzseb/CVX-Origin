# ADR-015: Browser Argon2id Candidate Evaluation

**Project:** CVX: Origin  
**Decision:** ADR-015  
**Status:** Accepted evaluation direction; dependency admission and password-mode activation remain blocked  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This decision does not approve a browser cryptographic dependency for release and does not enable password-mode encryption. CVX remains an experimental research project. Do not use current prototypes to protect sensitive information.

## 1. Context

ADR-013 defines the fixed Argon2id v=19 profile: 65,536 KiB memory, 3 iterations, 4 lanes, a 16-byte salt, and 32-byte output. ADR-014 implements the Python research adapter. Browser Web Crypto does not expose Argon2id, so browser parity requires a locally bundled implementation.

The browser implementation must accept the same raw UTF-8 password bytes and salt as Python and produce exactly the same 32-byte output. It must not choose parameters from untrusted envelope data, fetch executable code remotely, or silently fall back to another KDF.

## 2. Candidates reviewed

### Candidate A: hash-wasm

- Upstream: https://github.com/Daninet/hash-wasm
- Package: hash-wasm
- Source metadata inspected: version 4.13.0
- License declared in package metadata: MIT
- Browser delivery: WebAssembly binaries embedded in package bundles; no runtime CDN is required.
- API: argon2id() accepts byte arrays, explicit memory, iteration, parallelism and output-length parameters, and can return binary output.
- Documentation describes Web Worker use, modern browser support, TypeScript definitions, zero runtime dependencies, and tests for supported algorithms.
- The implementation source sets Argon2 version 0x13, maps the parallelism, memory, iteration, salt, password, and output length into the Argon2 initialization data, and exposes parallelism as a parameter.
- The library creates a WebAssembly instance for an Argon2 operation. Its memory lifecycle, garbage-collection behavior, and cleanup properties require explicit browser testing; no reliable zeroization guarantee is assumed.

**CVX assessment:** Best current candidate for an isolated compatibility prototype. Its byte-array API, explicit parallelism field, browser/Web Worker support, TypeScript declarations, and active release history make it a practical candidate to test against ADR-013. This is not a security audit or dependency approval.

### Candidate B: openpgpjs/argon2id

- Upstream: https://github.com/openpgpjs/argon2id
- Package: argon2id, source metadata version 1.0.1
- License: MIT
- Implements Argon2id using JavaScript and WebAssembly, and its documented API exposes the required parallelism, passes, memory size and byte-array inputs.
- Documentation describes a small bundle and SIMD/non-SIMD selection.
- Its documentation notes that WebAssembly memory is cleared after an operation but is not deallocated from that instance; re-instantiation is suggested when a different memory footprint is needed.
- The inspected repository has a comparatively small project footprint and a development toolchain that requires its own review.

**CVX assessment:** Technically plausible and worth retaining as a fallback comparison, but not preferred over hash-wasm for the first prototype. Its smaller stated bundle size is not enough to outweigh the need for broader maintenance, build, and memory-lifecycle review.

### Candidate C: @noble/hashes

- Upstream: https://github.com/paulmillr/noble-hashes
- Pure JavaScript implementation option.
- It avoids a WebAssembly binary but would need separate performance and memory benchmarking at the fixed 64 MiB profile.
- No performance or compatibility assumption is made without a measured test on supported browsers.

**CVX assessment:** Retain as a non-WASM alternative for comparative benchmarking, not the initial browser implementation candidate.

### Excluded candidate: argon2-browser

The project is familiar and has browser-focused WebAssembly builds, but its package metadata and release history indicate an older release line. It is not selected for new CVX work while more actively maintained candidates are available.

## 3. Decision

Select hash-wasm as the **preferred candidate for a controlled browser prototype only**.

This is not admission of hash-wasm as an approved CVX runtime dependency. ADR-016 adds an isolated Worker prototype that imports the package name, but no package has been installed, bundled, or added to an application manifest or lockfile.

The prototype must use only these fixed values from ADR-013:

| Parameter | Value |
|---|---:|
| Function | Argon2id |
| Version | 19 |
| Memory | 65,536 KiB |
| Iterations | 3 |
| Parallelism | 4 |
| Salt | Exactly 16 bytes |
| Output | 32 bytes |
| Secret input | Empty |
| Associated data | Empty |

The wrapper must pass password bytes as a Uint8Array, salt as a Uint8Array, request binary output, and verify the returned output length. It must not expose caller-controlled KDF costs.

## 4. Required wrapper behavior

The CVX browser adapter must:

1. Convert JavaScript strings to UTF-8 only after rejecting unpaired UTF-16 surrogate code units.
2. Reject empty passwords and inputs longer than 1,024 UTF-8 bytes before KDF allocation.
3. Require a 16-byte salt.
4. Hard-code the ADR-013 parameters in one reviewed module.
5. Reject concurrent derivations in the same worker or application context; do not rely on the library to enforce CVX resource policy.
6. Run derivation in a dedicated Web Worker so the UI remains responsive.
7. Terminate or retire the worker after fatal errors or cancellation; document that cancellation does not guarantee immediate secure erasure of all memory.
8. Avoid logs, telemetry, browser storage, URLs, and exception text containing passwords or derived keys.
9. Return only a 32-byte result and clear application-owned temporary mutable buffers on a best-effort basis.
10. Fail closed if WebAssembly is unavailable, memory allocation fails, the module fails to initialize, or output is malformed. No fallback KDF is permitted.

A Web Worker is a responsiveness and isolation boundary, not a defense against malicious same-origin script execution or a guarantee of secret erasure.

## 5. Dependency admission gates

Before hash-wasm can be approved as a runtime dependency:

- Pin an exact package version and integrity digest from the package registry.
- Verify that the published package corresponds to the reviewed upstream source and release.
- Review all embedded WebAssembly/C source licensing notices, including third-party notices.
- Review the package's complete runtime/build dependency and toolchain footprint.
- Review vulnerability reporting, security advisories, maintenance continuity, and update process.
- Confirm the package build and embedded WASM provenance; do not fetch executable code at runtime.
- Test supported browsers, offline operation, Content Security Policy compatibility, and Web Worker packaging.
- Inspect memory allocation and cleanup behavior under success, failure, cancellation, and repeated use.
- Run the shared ADR-013 vector and additional independent vectors.
- Obtain independent implementation review before enabling password mode.

## 6. Required compatibility tests

The browser prototype must consume the exact shared KDF vectors and match the Python adapter byte-for-byte.

Required tests include:
- Fixed ADR-013 known-answer vector.
- ASCII and multibyte UTF-8 passwords.
- Empty password rejection.
- Exact 1,024-byte and over-limit boundaries.
- Unpaired high- and low-surrogate rejection.
- Salt lengths below and above 16 bytes.
- Exact 32-byte binary output.
- Fixed parameter enforcement.
- Unsupported WebAssembly and worker failure behavior.
- Concurrent request rejection and cancellation behavior.
- No silent KDF fallback.
- Python-to-browser and browser-to-Python derived-key equality.

The existing test vector is a project cross-check, not an official Argon2 test vector. Additional independently sourced or independently verified vectors are required.

## 7. Consequences

### Positive
- Gives the browser implementation a concrete candidate to prototype.
- Uses an API that can accept the exact ADR-013 parallelism and memory profile.
- Keeps browser KDF execution local and compatible with a Worker-based architecture.
- Avoids committing to a dependency before supply-chain and memory behavior are reviewed.

### Limitations
- hash-wasm is not yet an approved CVX dependency.
- No browser adapter, browser package manifest, lockfile, or worker has been added by this ADR.
- Browser performance at 64 MiB and 4 lanes is unmeasured.
- WebAssembly memory cleanup and garbage collection are not secure-erasure guarantees.
- Cross-language parity and independent review remain outstanding.
- Password mode remains disabled.

## 8. Required work

- [x] Compare browser-capable Argon2id candidates.
- [x] Inspect candidate package metadata, API shape, license declaration, and relevant implementation behavior.
- [x] Select hash-wasm as the preferred candidate for a controlled prototype only.
- [x] Record exact package version and integrity-bearing lockfile for isolated research use (ADR-017).
- [ ] Independently download and recompute the registry tarball digest and verify upstream source correspondence.
- [ ] Complete embedded-source per-component license and attribution review; upstream MIT notice warns embedded C components may carry other permissive licenses.
- [x] Add an isolated research-harness manifest and lockfile, without admitting it to the application (ADR-017).
- [x] Add isolated fixed-profile Worker adapter source (ADR-016); execution remains blocked pending dependency admission.
- [ ] Add and run browser tests using shared KDF vectors; validation-only input tests are recorded in ADR-016.
- [ ] Verify Python/browser output equality.
- [ ] Benchmark memory, latency, cancellation, and repeated-operation behavior on supported browsers.
- [ ] Obtain independent implementation review before enabling password mode.

## 9. References

- ADR-008: Cryptographic Dependency and Supply-Chain Policy (ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md)
- ADR-013: Argon2id Password KDF Profile (ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md)
- ADR-014: Python Argon2id Adapter (ADR-014-PYTHON-ARGON2ID-ADAPTER.md)
- RFC 9106: https://www.rfc-editor.org/rfc/rfc9106.html
- hash-wasm upstream repository: https://github.com/Daninet/hash-wasm
- hash-wasm release history: https://github.com/Daninet/hash-wasm/releases
- openpgpjs/argon2id upstream repository: https://github.com/openpgpjs/argon2id
- noble-hashes upstream repository: https://github.com/paulmillr/noble-hashes

This ADR selects a candidate for evaluation only. It does not approve a browser cryptographic dependency or enable password-mode encryption.
