# ADR-003: Password Derivation and Key Management

**Project:** CVX: Origin  
**Decision:** ADR-003  
**Status:** Accepted research direction; fixed Argon2id profile selected by ADR-013; implementation remains blocked  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This record is a design decision for future prototypes, not a security certification. CVX: Origin remains experimental. Do not use a CVX prototype to protect sensitive information.

## 1. Context

ADR-002 provisionally selected AES-256-GCM as the practical encryption baseline, but deliberately left password derivation and key management open. The threat model requires two modes:

1. Password mode, where a password is converted into key material.
2. Random-key mode, where a cryptographically secure random key is generated and managed by the user.

Both modes must work consistently in Python and a standalone browser implementation. They must reject unsupported or excessive parameters and must not silently downgrade to a different KDF.

## 2. Decision summary

CVX records the following direction:

- **Preferred password-KDF candidate:** Argon2id, subject to a viable, reviewed, reproducible implementation in both target environments.
- **Python candidate:** the Argon2id API in the maintained Python `cryptography` package, subject to supported-version and backend-capability checks.
- **Browser candidate:** a separately evaluated Argon2id implementation, potentially WebAssembly. Web Crypto does not currently define Argon2id as a built-in KDF.
- **PBKDF2:** retained as a compatibility alternative for evaluation, not an automatic fallback. Any future PBKDF2 support must have its own explicit suite/profile identifier and independently chosen parameters.
- **Password bytes:** use a precisely specified UTF-8 conversion. Do not trim whitespace, change case, or silently normalize passwords. Reject invalid Unicode input rather than allowing runtimes to encode it differently.
- **Salt:** generate a fresh 16-byte salt using a platform CSPRNG for each password-encryption operation. The salt is public metadata, not a secret.
- **Derived key length:** 32 bytes for the provisional AES-256-GCM baseline.
- **Random-key mode:** generate a 32-byte key using the platform CSPRNG. The user is responsible for preserving and securely transferring it until a reviewed key-management workflow is designed.
- **No recovery promise:** a lost password or random key cannot be recovered by CVX. The application must not imply otherwise.

The fixed research profile and password input policy are defined in [ADR-013](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md). The profile is not enabled: browser dependency admission, Python/backend verification, cross-language vectors, benchmarking, and independent review remain outstanding.

## 3. Password KDF evaluation

### 3.1 Argon2id

Argon2id is the preferred candidate because it is memory-hard and RFC 9106 recommends it for most users. RFC 9106 describes two recommended profiles. CVX selected its 64 MiB, 3-pass, 4-lane option for the initial research profile in ADR-013; supported-device benchmarking and implementation review are still required before activation.

The Python `cryptography` documentation exposes an Argon2id KDF API. Its availability can depend on the OpenSSL version used by that installation, so runtime capability and dependency versions must be checked rather than assumed.

The browser Web Crypto API defines PBKDF2, HKDF, and other listed operations, but not Argon2id. Browser Argon2id therefore requires an additional implementation. A candidate dependency must be reviewed for:
- Public source and reproducible release provenance.
- Maintenance and security-response history.
- Independent review and known issues.
- Exact algorithm/version compatibility with the Python implementation.
- Memory allocation behavior and limits.
- WebAssembly/runtime compatibility and supported browsers.
- Licensing, packaging, and update strategy.
- No transmission of passwords or derived keys to a remote service.

A dependency that cannot meet these requirements is not acceptable merely because it works in a demo.

### 3.2 PBKDF2

PBKDF2 is defined by the Web Crypto API and is available in Python's `cryptography` package. This makes it easier to implement without a browser-specific third-party Argon2id module.

However, PBKDF2 is CPU-hard rather than memory-hard. Its availability is an interoperability advantage, not proof that it is the best password KDF for CVX. If PBKDF2 is ever supported, it must be explicitly identified in the envelope, use a separately reviewed iteration policy, and be tested across both languages.

CVX must never attempt Argon2id and silently fall back to PBKDF2 when the browser lacks support. That would make the security profile depend on the environment and could create confusing or downgrade-prone behavior.

### 3.3 Parameter selection

ADR-013 defines the fixed profile: Argon2id version 19, 65,536 KiB memory, 3 passes, 4 lanes, 16-byte salt, and 32-byte output. The earlier 1-lane combination is superseded and must not be used. The profile is defined for research but is not enabled until both implementations, dependencies, vectors, and resource behavior pass review.

Before enabling the selected profile, the project must:
1. Recheck current authoritative guidance and document any relevant updates.
2. Benchmark realistic supported browser and Python devices.
3. Define a supported-device and compatibility policy based on measured results.
4. Enforce the fixed profile and 1,024-byte password limit before KDF work.
5. Reject unknown profiles and invalid mode combinations before expensive KDF work.
6. Test memory pressure, concurrency, cancellation, and repeated decrypt attempts.
7. Confirm that both implementations derive identical output against independently verified vectors.

KDF parameters are untrusted input when read from a ciphertext envelope. Parsing and strict bounds must happen before KDF execution. The resulting key must then authenticate the envelope metadata and ciphertext before any plaintext is released.

## 4. Password representation

For interoperable password mode:

- Convert the entered password to UTF-8 bytes using a single documented rule.
- Do not trim leading or trailing whitespace.
- Do not change case.
- Do not silently normalize Unicode.
- Reject invalid Unicode input, including unpaired surrogate values, rather than allowing language runtimes to replace or encode them differently.
- Enforce a documented maximum UTF-8 byte length before invoking the KDF.
- Never log, persist, or include the password in diagnostics, telemetry, crash reports, or error messages.

ADR-013 fixes the maximum at 1,024 UTF-8 bytes and defines strict Unicode handling. User-facing guidance and implementation tests remain required before the format is frozen. Passwords are not made strong merely by applying a KDF; weak or reused passwords remain vulnerable to offline guessing.

## 5. Salt and envelope requirements

- Generate a fresh 16-byte salt from the platform CSPRNG for every password-encryption operation.
- Do not reuse a salt-generation shortcut based on timestamps, counters, usernames, or ordinary pseudo-random generators.
- Store the salt and KDF identifier/parameters in the envelope; they are not secret.
- Authenticate the canonical representation of security-relevant envelope metadata as AAD under the selected AEAD.
- Do not trust envelope parameters to request arbitrary resource consumption.
- Do not silently reinterpret missing, unknown, or unsupported KDF identifiers.

A salt does not need to be secret. Its purpose is to make each password derivation distinct and prevent precomputed work from being reused across messages.

## 6. Random-key mode

Random-key mode must use a 32-byte key generated by a platform CSPRNG. The browser implementation should use the browser's cryptographic random-number API; Python should use the operating system-backed cryptographic randomness API.

The key is secret and must not be embedded in the ciphertext envelope. The envelope may identify the key mode and encryption suite, but it must not contain the raw key.

The current prototype direction is user-managed key custody:
- The user must preserve the key separately from the encrypted data.
- The application must explain that losing the key means the data cannot be decrypted.
- The application must not store raw keys in browser local storage, session storage, URLs, logs, or analytics.
- The application must not transmit keys to a server.
- Key transfer and backup guidance must make clear that anyone obtaining the key may be able to decrypt the associated data.

A future encrypted key container or key-wrapping workflow requires a separate design decision. CVX has not selected a key vault, recovery mechanism, cloud synchronization model, or hardware-backed storage integration.

## 7. Key separation and lifecycle

The 32-byte password-derived or random key is intended to supply key material to the selected AEAD profile. Any future derivation of multiple subkeys must use a reviewed KDF such as HKDF with precisely specified context labels and domain separation.

CVX must not reuse an AES-GCM key/nonce pair. The key lifecycle and nonce policy remain governed by ADR-002 and must be completed before the envelope or implementation is frozen.

Key rotation, revocation, multi-recipient encryption, password changes, and recovery are not defined by this ADR.

## 8. Consequences

**Positive**
- Establishes a consistent preferred KDF direction without pretending browser support is already solved.
- Avoids silent security-profile changes between platforms.
- Makes password encoding and salt handling explicit research requirements.
- Separates random-key generation from the harder problem of key custody.
- Keeps the envelope's resource-exhaustion risks visible.

**Trade-offs**
- Browser Argon2id requires an additional dependency and a substantial review.
- A single interoperable password profile may be delayed until browser and Python implementations are validated.
- Users of random-key mode must preserve their own keys until a separately reviewed management workflow exists.
- The fixed research parameters and input limit are defined, but their performance and suitability on supported devices remain unverified.

## 9. Required work before implementation

- [ ] Select and audit a browser Argon2id implementation or document why the project cannot support it. See ADR-013.
- [ ] Pin supported Python and cryptography dependency versions.
- [ ] Benchmark the selected Argon2id profile on supported target devices and record latency, peak memory, and concurrency behavior.
- [x] Define maximum password byte length and exact Unicode handling policy in ADR-013.
- [ ] Add exact Unicode handling tests.
- [x] Define fixed KDF profile ID 0x01 and parameters in ADR-013.
- [ ] Define random-key export, backup, and transfer UX without storing or transmitting raw keys.
- [ ] Publish cross-language KDF test vectors.
- [ ] Add malformed-header, excessive-parameter, memory-pressure, and unsupported-profile tests.
- [ ] Revisit this ADR before freezing the envelope.

## 10. References

1. **RFC 9106: Argon2 Memory-Hard Function for Password Hashing and Proof-of-Work Applications.** Defines Argon2 inputs and parameter-selection guidance, including Argon2id.  
   https://www.rfc-editor.org/rfc/rfc9106.html

2. **W3C Web Cryptography API, Level 1.** Defines browser PBKDF2 operations; its algorithm registry does not define Argon2id.  
   https://www.w3.org/TR/webcrypto-1/

3. **Python cryptography: Key derivation functions.** Documents Argon2id and PBKDF2 APIs, salt guidance, parameter behavior, and backend support considerations.  
   https://cryptography.io/en/stable/hazmat/primitives/key-derivation-functions/

4. **NIST SP 800-132: Recommendation for Password-Based Key Derivation.** Additional reference for password-based key derivation in storage applications.  
   https://csrc.nist.gov/pubs/sp/800/132/final

See [ADR-013: Argon2id Password KDF Profile](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md) for the selected fixed research profile and remaining activation gates.

These references support evaluation of established KDFs. They do not certify CVX or its future implementation.
