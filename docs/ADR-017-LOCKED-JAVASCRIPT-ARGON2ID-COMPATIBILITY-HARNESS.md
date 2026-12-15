# ADR-017: Locked JavaScript Argon2id Compatibility Harness

**Project:** CVX: Origin  
**Decision:** ADR-017  
**Status:** Accepted for isolated development/test use only; Chromium Worker test added, CI result pending; production dependency approval remains blocked  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This admits hash-wasm only into the isolated browser-research test harness. It does not approve it as an application runtime dependency, connect password mode to encryption, or establish that CVX's custom construction is secure.

## 1. Context

ADR-015 selected hash-wasm for a controlled prototype. ADR-016 added a fixed-profile Worker and strict input adapter but did not install a dependency or execute the shared vector.

This ADR records a reproducible JavaScript compatibility harness using the exact package release and an integrity-bearing npm lockfile.

## 2. Package selection and pin

- Package: `hash-wasm`
- Version: exactly `4.13.0`
- Registry tarball: `https://registry.npmjs.org/hash-wasm/-/hash-wasm-4.13.0.tgz`
- SHA-512 SRI: `sha512-GrWl7wsV46fKIXQZB5ebskLZLAmKL6d9RS0fspCxDeQyjoNu1AfTJTMLPOJyfzaQm0ldFiwFN21/w+sE/kgEFQ==`
- License declared in package metadata: MIT
- Published package metadata reports zero runtime dependencies.
- The package is declared only in `browser-research/package.json` and locked in `browser-research/package-lock.json`.

The exact tarball URL and integrity value were corroborated against multiple public lockfiles, including:
- https://github.com/requarks/wiki/blob/da7436eba3ff6fcfb9e1ef6e40d30c0b8287391d/frontend/package-lock.json
- https://github.com/altcha-org/altcha/blob/9139b1d851633ee942743789724d8b849df6fc44/package-lock.json
- https://github.com/WoltLab/WCF/blob/5992cad8aa323589c64fc0a988b260f9a180905f/package-lock.json
- https://github.com/box/box-node-sdk/blob/a1ff5cda94b14244e0152d8be42293a554003484/package-lock.json

The CI installation uses `npm ci`, which checks the downloaded tarball against the committed integrity value. The repository has not independently downloaded and recomputed the tarball digest in a separate controlled audit environment; this remains a supply-chain evidence limitation.

## 3. Source and license review

The upstream v4.13.0 source was inspected for:
- Argon2id API shape and binary output.
- Argon2 version constant 0x13 (version 19).
- Memory-size units (KiB).
- Parallelism, iterations, salt, password, and output-length handling.
- WebAssembly compilation and instantiation behavior.
- WebAssembly module caching and per-call instance creation.

The package LICENSE declares MIT and explicitly warns that embedded C implementations may have other permissive licenses. It names upstream contributors but does not provide a complete per-file attribution map in the package metadata. The CVX notice records this limitation. A full embedded-source licensing audit remains open before any application redistribution approval.

## 4. Compatibility test

A JavaScript known-answer test reads the exact shared fixture:

`test-vectors/kdf/argon2id-adr013-cvx-independent-cross-check.json`

It passes the fixture's raw password bytes and salt to `argon2id()` with the fixed ADR-013 parameters and checks the exact 32-byte output.

The test is run in Node.js using the package's JavaScript/WASM implementation. The repository also includes a headless Chromium smoke test that serves the source locally and executes the actual module Worker. The smoke test checks the Worker result against the same fixture. It is run separately from the Node.js known-answer test.

The CI workflow runs:
- `npm ci --ignore-scripts --no-audit --no-fund --prefix browser-research`
- `npm test --prefix browser-research`
- `npm run test:browser --prefix browser-research` (requires Chromium/Chrome)

## 5. Scope and dependency boundary

The package is a development dependency of the isolated research harness only. It is not a dependency of the main application, decryptor, or released browser bundle.

The Worker source still requires a real browser bundling/serving path to resolve the bare `hash-wasm` import. No CDN or remote executable script is permitted. Browser execution, CSP, offline packaging, Worker lifecycle, memory measurements, and browser/Python interoperability remain open.

## 6. Consequences

### Completed
- Exact version pin and npm lockfile integrity entry committed.
- Package API and upstream v4.13.0 source reviewed for the parameters used.
- MIT license and upstream embedded-C licensing caveat recorded.
- Shared JavaScript known-answer test added.
- CI installs from the lockfile with lifecycle scripts disabled.

### Still blocked
- Direct independent tarball digest recomputation.
- Full embedded C/WASM source attribution audit.
- Security advisory and maintenance review beyond metadata inspection.
- Browser Worker execution and supported-browser testing.
- Python/browser Worker parity test.
- CSP/offline bundling review and performance/memory/cancellation tests.
- Independent cryptographic implementation review.
- Application runtime dependency admission and password-mode activation.

## 7. Required work

- [x] Pin hash-wasm 4.13.0 in the isolated research harness.
- [x] Commit SHA-512 integrity in npm lockfile.
- [x] Add shared Argon2id known-answer test in JavaScript.
- [x] Run the harness in GitHub Actions.
- [ ] Independently download and recompute the npm tarball digest.
- [ ] Complete embedded-source license and attribution review.
- [x] Add a headless Chromium test that executes the actual module Worker against the shared vector.
- [ ] Confirm the Chromium test passes in GitHub Actions and expand coverage to other supported browsers.
- [ ] Verify Python/browser Worker output equality.
- [ ] Measure memory, latency, cancellation, and repeated use.
- [ ] Obtain independent implementation review before any activation.

## 8. References

- [ADR-008: Cryptographic Dependency and Supply-Chain Policy](ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md)
- [ADR-013: Argon2id Password KDF Profile](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md)
- [ADR-014: Python Argon2id Adapter](ADR-014-PYTHON-ARGON2ID-ADAPTER.md)
- [ADR-015: Browser Argon2id Candidate Evaluation](ADR-015-BROWSER-ARGON2ID-CANDIDATE-EVALUATION.md)
- [ADR-016: Browser Argon2id Worker Prototype](ADR-016-BROWSER-ARGON2ID-WORKER-PROTOTYPE.md)
- [hash-wasm 4.13.0 on npm](https://www.npmjs.com/package/hash-wasm/v/4.13.0)
- [hash-wasm v4.13.0 source](https://github.com/Daninet/hash-wasm/tree/v4.13.0)
- [RFC 9106](https://www.rfc-editor.org/rfc/rfc9106.html)

This ADR admits the dependency to the isolated compatibility harness only. It does not approve production use or enable password-mode encryption.
