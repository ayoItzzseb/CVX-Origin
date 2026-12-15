# ADR-013: Argon2id Password KDF Profile

**Project:** CVX: Origin  
**Decision:** ADR-013  
**Status:** Accepted parameter profile for research prototypes; implementation and password-mode activation blocked pending review  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This decision does not make CVX a secure encryption product. The selected parameters are a standards-based prototype profile, not a security certification. Do not use CVX prototypes to protect sensitive information.

## 1. Context

ADR-003 selected Argon2id as the preferred password-KDF candidate but left its exact parameters open. ADR-005 reserves KDF profile ID `0x01` for Argon2id. ADR-008 requires cryptographic dependencies to be reviewed before admission. ADR-012 currently implements only the random-key structural envelope profile and deliberately rejects password mode.

A single fixed profile is required for deterministic Python/browser interoperability. The profile must also bound resource consumption: KDF parameters must not be freely selected by untrusted envelope data.

## 2. Decision

CVX selects the RFC 9106 second recommended Argon2id profile as the initial password-KDF parameter profile for research prototypes:

| Parameter | Selected value |
|---|---:|
| Algorithm | Argon2id |
| Argon2 version | 0x13 (decimal 19) |
| Memory cost | 65,536 KiB (64 MiB) |
| Iterations / passes | 3 |
| Lanes / parallelism | 4 |
| Salt length | 16 bytes (128 bits) |
| Derived output | 32 bytes (256 bits) |
| Associated data | Absent / empty |
| Optional secret input | Absent / empty |
| CVX KDF profile ID | 0x01 |

RFC 9106 identifies this as its second recommended option for environments with less available memory. Its first recommended option uses 2 GiB and one pass. CVX chooses the 64 MiB profile as the initial cross-platform research target, not because it is universally optimal, but because it is a more practical starting point for a standalone browser and desktop Python prototype. Browser and supported-device benchmarking remains mandatory before enabling it.

The output is exactly 32 bytes for the provisional AES-256-GCM key input. This decision does not change ADR-002's provisional AEAD direction.

## 3. Fixed profile and envelope behavior

KDF profile ID `0x01` now identifies the complete fixed profile in this ADR. The envelope must not carry attacker-selected memory, iteration, lane, version, or output-length parameters.

Password-mode envelopes continue to require:
- Key mode ID `0x01`.
- KDF profile ID `0x01`.
- Exactly 16 salt bytes generated freshly with a platform CSPRNG for each encryption operation.
- Exactly 12 nonce bytes under the provisional AES-256-GCM suite.
- The exact parsed envelope prefix as AAD, as defined in ADR-005.

An implementation must reject unknown or unsupported identifiers and invalid mode combinations before invoking Argon2id. It must not silently fall back to PBKDF2 or another KDF.

**Profile ID `0x01` is defined but not yet enabled.** Password mode remains unavailable until both implementations, their dependencies, and shared vectors pass the review and validation gates in this ADR.

## 4. Password byte representation

The password input is a Unicode string converted to UTF-8 bytes with the following exact rules:

1. No trimming, case folding, Unicode normalization, locale conversion, or newline rewriting.
2. The UTF-8 encoding must be strict.
3. Reject invalid Unicode input, including unpaired UTF-16 surrogate code units. A browser implementation must check for these before using `TextEncoder`, which otherwise replaces malformed surrogate input.
4. Reject an empty password.
5. Reject passwords whose encoded UTF-8 representation exceeds 1,024 bytes.
6. Apply the same rules in Python and JavaScript before KDF execution.

The 1,024-byte maximum is a CVX input-policy limit, not an Argon2id algorithm limit. It must be enforced before allocating KDF memory. The UI should explain that a KDF cannot make a weak or reused password strong.

Passwords, derived keys, and intermediate secret material must never be written to logs, telemetry, URLs, browser storage, crash reports, or exception messages. Best-effort clearing of mutable buffers may be used, but managed runtimes do not guarantee complete erasure of immutable strings, copies, or internal library memory.

## 5. Python implementation requirements

The Python implementation may evaluate the Argon2id API documented by the maintained `cryptography` package. Its Argon2id API was added in the 44.0 series, but runtime support can depend on the OpenSSL/backend capabilities available to the installed package.

Requirements:
- Pin a reviewed `cryptography` release and its complete resolved dependency set.
- Perform an explicit capability check at startup or before password-mode use.
- Treat unsupported backend capability as a clear unavailable-feature error.
- Do not silently substitute PBKDF2.
- Use only the fixed parameters in this ADR.
- Verify output length is exactly 32 bytes.
- Do not log password or derived-key material.

The repository's current direct test dependency pin is not a complete transitive lock and is not, by itself, approval of the runtime cryptographic dependency for release.

## 6. Browser implementation and dependency gate

Web Crypto does not currently provide Argon2id as a built-in KDF. Browser support therefore requires a separately bundled implementation, potentially WebAssembly.

No browser Argon2id dependency is approved by this ADR. A candidate must pass the admission process in ADR-008, including:
- Source and release provenance review.
- Algorithm/version conformance against RFC 9106.
- Independent test-vector agreement with Python.
- Maintenance and vulnerability-response assessment.
- Review of WebAssembly memory growth, concurrency, cancellation, and cleanup behavior.
- Supported-browser and offline operation tests.
- License and transitive dependency review.
- Reproducible, locally bundled build with no remote code loading.

A library's existence, popularity, small bundle size, or passing self-tests is not sufficient evidence of cryptographic correctness or suitability. If no candidate meets the gate, password mode remains unavailable in the browser prototype.

## 7. Resource controls and operational behavior

- The KDF profile is fixed by identifier; the envelope cannot request arbitrary resource settings.
- Structural validation, profile identification, password byte-length validation, and application policy checks must occur before Argon2id allocation.
- The initial profile uses 64 MiB per derivation. Implementations must prevent unbounded concurrent derivations and provide a clear busy/cancelled state where cancellation is supported.
- A failed allocation or unavailable backend must fail closed. No lower-cost KDF fallback is allowed.
- The application must not retry automatically with weaker parameters.
- The 64 MiB figure is the Argon2 working-memory parameter, not a promise that total process memory increases by exactly 64 MiB.
- Benchmark on the actual supported browser and Python environments. Record latency, peak memory, concurrency behavior, and failure behavior before activation.
- Resource limits and cancellation must not permit partial plaintext release. AEAD authentication remains mandatory before any plaintext is published.

## 8. Test-vector and interoperability requirements

Before enabling password mode, publish language-neutral vectors containing:
- Fixed test-only password UTF-8 bytes.
- Fixed test-only 16-byte salt.
- Exact Argon2 version and fixed parameters.
- Expected 32-byte derived output.
- Provenance identifying the independent source or verification method.

Tests must:
1. Compare Python and browser output against an independently verified expected output.
2. Verify both implementations derive identical 32-byte output.
3. Cover ASCII and multibyte UTF-8 passwords.
4. Cover empty input, 1,024-byte boundary, over-limit input, and invalid surrogate handling.
5. Reject unknown KDF profile IDs and invalid password-mode envelope combinations before KDF execution.
6. Verify no silent fallback occurs when Argon2id is unavailable.
7. Exercise memory-allocation failure and concurrent-operation limits.
8. Keep fixed salts and passwords strictly within deterministic test fixtures; never use them as production defaults.

Passing these tests demonstrates conformance to the published cases only. It is not proof of password strength, implementation security, or resistance to all attacks.

## 9. Consequences

### Positive
- Defines one fixed Argon2id profile for future Python/browser interoperability.
- Uses an RFC 9106 recommended memory-constrained profile.
- Keeps resource parameters out of untrusted envelope-controlled fields.
- Defines exact password byte conversion and a shared input-size policy.
- Prevents silent downgrade to a different KDF.

### Trade-offs and limitations
- A 64 MiB derivation can be slow or unavailable on some devices and browsers.
- Browser support still requires an admitted third-party implementation.
- Python support must be checked against the actual cryptographic backend.
- Benchmarking and independent vector verification are still required.
- Password mode remains disabled until all activation gates are met.
- A strong KDF does not compensate for weak passwords, compromised devices, or insecure key handling.

## 10. Required work

- [x] Select a fixed RFC 9106 Argon2id profile for research prototypes.
- [x] Define exact password-to-UTF-8 conversion and input-size policy.
- [x] Define profile ID `0x01` as a fixed profile, not caller-selected parameters.
- [ ] Review and pin the Python runtime dependency and complete transitive lock.
- [x] Implement the Python Argon2id adapter with capability checks, strict password input validation, and single-operation concurrency control.
- [x] Evaluate browser candidates and select hash-wasm for a controlled prototype only (ADR-015).
- [ ] Complete ADR-008 dependency admission before adding or approving the browser package.
- [ ] Benchmark browser and Python memory, latency, and concurrency behavior.
- [x] Add an ADR-013 fixed-profile test vector cross-checked using Python cryptography 46.0.4 and argon2-cffi 25.1.0.
- [ ] Re-run the vector against the pinned repository cryptography dependency in CI and independently review vector provenance.
- [ ] Publish shared Python/browser KDF vectors and cross-language tests.
- [ ] Add password-mode envelope parser and application tests without enabling production use.
- [ ] Obtain independent implementation review before enabling profile ID `0x01`.

## 10A. Initial Python adapter status

The Python research adapter is implemented in `python/src/cvx_origin/kdf.py`. It enforces strict UTF-8 conversion, rejects empty passwords and inputs above 1,024 encoded bytes, accepts only 16-byte salts, and fixes Argon2id version 19 with 65,536 KiB memory, 3 iterations, 4 lanes, and 32-byte output. It lazily checks backend capability, fails closed when Argon2id is unavailable, and refuses overlapping in-process derivations. The shared test corpus contains one fixed-profile output cross-checked by two separate Python implementations. This is an implementation milestone, not approval to enable password mode: browser implementation, performance/resource benchmarking, full dependency lock, independent review, and cross-language vectors remain outstanding.

## 10B. Browser candidate evaluation

[ADR-015](ADR-015-BROWSER-ARGON2ID-CANDIDATE-EVALUATION.md) selects hash-wasm as the preferred candidate for a controlled browser prototype only. It is not an approved runtime dependency. Package integrity, embedded-source licensing, browser Worker behavior, memory lifecycle, and cross-language validation remain outstanding.

## 10A. Python adapter implementation

The Python research adapter and its validation scope are recorded in [ADR-014](ADR-014-PYTHON-ARGON2ID-ADAPTER.md). It does not enable password mode. Browser implementation, pinned-runtime CI verification, performance/resource benchmarking, a complete dependency lock, cross-language vectors, and independent review remain outstanding.

## 11. References

1. **RFC 9106: Argon2 Memory-Hard Function for Password Hashing and Proof-of-Work Applications.** Parameter-selection guidance and Argon2id definition.  
   https://www.rfc-editor.org/rfc/rfc9106.html
2. **Python cryptography: Key derivation functions.** Argon2id API, parameters, backend support, and errors.  
   https://cryptography.io/en/stable/hazmat/primitives/key-derivation-functions/
3. **W3C Web Cryptography API.** Browser cryptographic API and supported KDF algorithms.  
   https://www.w3.org/TR/webcrypto-1/
4. **NIST SP 800-132.** Password-based key derivation guidance for storage applications.  
   https://csrc.nist.gov/pubs/sp/800/132/final
5. **ADR-008: Cryptographic Dependency and Supply-Chain Policy.** Project dependency admission and provenance requirements.

This ADR selects a research prototype profile. It does not activate password mode, approve a browser dependency, or establish that CVX is suitable for protecting sensitive information.
