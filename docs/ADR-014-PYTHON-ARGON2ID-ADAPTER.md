# ADR-014: Python Argon2id Adapter and Validation

**Project:** CVX: Origin  
**Decision:** ADR-014  
**Status:** Accepted implementation milestone; Python CI passed; password-mode activation remains blocked  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This adapter is for controlled research and conformance testing. It does not make CVX suitable for protecting sensitive information and does not enable password-mode envelopes.

## 1. Context

ADR-013 defines the fixed Argon2id profile and strict password input policy. The Python implementation needs a narrow adapter that cannot accept caller-selected cost parameters, silently downgrade to another KDF, or start unbounded concurrent memory-hard operations.

## 2. Decision

Implement the Python adapter in \`python/src/cvx_origin/kdf.py\` using the Argon2id API from the pinned \`cryptography\` package.

The adapter enforces the ADR-013 profile:

| Parameter | Fixed value |
|---|---:|
| Argon2 version | 19 (the API's Argon2id version) |
| Memory cost | 65,536 KiB |
| Iterations | 3 |
| Lanes | 4 |
| Salt | Exactly 16 bytes |
| Output | Exactly 32 bytes |
| Password input | Strict UTF-8, non-empty, maximum 1,024 bytes |

The adapter does not accept KDF parameters from callers or envelope data.

## 3. Input and failure behavior

- Reject non-string, empty, invalid-Unicode, and over-limit passwords before loading or invoking the KDF.
- Do not trim, normalize, case-fold, or rewrite password input.
- Reject salts that are not exactly 16 bytes.
- Lazily load the Argon2id API and expose an explicit capability check.
- Report unsupported backend capability as unavailable; never fall back to PBKDF2 or another algorithm.
- Refuse a second in-process derivation while one is active. This initial conservative guard limits concurrent KDF memory use within one Python process.
- Treat memory-allocation failure as an unavailable operation and fail closed.
- Verify that the result is exactly 32 bytes.
- Do not log password, salt-derived secret material, or output key bytes.

The process-local concurrency guard is not a complete system-wide resource policy. Applications must still limit worker processes, request rates, and concurrent users.

## 4. Test vector

A fixed-profile test vector is stored at:

\`test-vectors/kdf/argon2id-adr013-cvx-independent-cross-check.json\`

Its expected output was cross-checked using two distinct implementations available in the development environment: Python \`cryptography\` Argon2id and \`argon2-cffi\`'s low-level Argon2id API. Both produced the same 32-byte result for the fixed test password and salt.

This is an implementation cross-check, not an upstream official vector or a substitute for independent cryptographic review. The CI job must also verify the vector against the repository's pinned \`cryptography\` dependency.

## 5. Automated tests

The Python test suite covers:
- Fixed-profile known-answer output.
- ASCII and multibyte UTF-8 conversion.
- Empty and invalid-surrogate rejection.
- Exact and over-limit password byte lengths.
- Salt length rejection.
- Unsupported backend behavior.
- Refusal of concurrent in-process derivations.
- Capability checking without running a derivation.

The shared vector schema now supports a \`derive\` operation and explicit password, salt, and derived-key hex fields.

## 6. Consequences and limitations

This milestone provides a testable Python KDF adapter only. It does not:
- Enable password-mode envelope parsing or serialization.
- Perform AEAD encryption or decryption.
- Approve a browser Argon2id dependency.
- Establish browser/Python interoperability.
- Provide a complete transitive dependency lock.
- Establish supported-device performance or memory limits.
- Constitute an independent security audit.

The 64 MiB profile can be costly on constrained devices. Benchmarking, concurrency policy, dependency provenance, and independent review remain required.

## 7. Required work

- [x] Implement fixed-profile Python adapter.
- [x] Enforce strict password and salt input rules.
- [x] Add backend capability and fail-closed behavior.
- [x] Refuse overlapping in-process derivations.
- [x] Add a two-implementation cross-checked fixed-profile test vector.
- [x] Verify on the pinned repository dependency in GitHub Actions (run #83 passed).
- [ ] Complete transitive dependency lock and supply-chain review.
- [ ] Benchmark latency, peak memory, and failure behavior on supported Python targets.
- [ ] Select and review a browser implementation or leave browser password mode unavailable.
- [ ] Add independently verified browser/Python cross-language vectors.
- [ ] Obtain independent implementation review before enabling password mode.

## 8. References

- [ADR-003: Password Derivation and Key Management](ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md)
- [ADR-008: Cryptographic Dependency and Supply-Chain Policy](ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md)
- [ADR-013: Argon2id Password KDF Profile](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md)
- [RFC 9106: Argon2 Memory-Hard Function](https://www.rfc-editor.org/rfc/rfc9106.html)
- [Python cryptography KDF documentation](https://cryptography.io/en/stable/hazmat/primitives/key-derivation-functions/)

This ADR records a Python research implementation milestone only. Password mode remains disabled.
