# ADR-007: Cross-Language Compatibility and Test Vector Strategy

**Status:** Accepted research direction; test-vector schema and implementation pending  
**Version:** 1.0  
**Date:** 2026-12-15

## Context

CVX intends to provide independent Python and browser implementations of the same versioned envelope. Agreement between two implementations is essential, but a successful encrypt/decrypt round trip inside one implementation is not sufficient evidence of interoperability or correctness.

A single implementation can contain matching encryption and decryption mistakes. Two implementations can also appear compatible while sharing the same misunderstanding of the specification. CVX therefore needs published, deterministic test inputs and expected outputs, tests sourced from established cryptographic validation projects, negative cases, and automated cross-implementation checks.

This ADR defines the test strategy. It does not claim that test vectors prove cryptographic security, validate an implementation, or replace independent review.

## Decision

### 1. Test in distinct layers

CVX validation will be separated into layers so a failure can be localized.

1. **Primitive/API tests:** Verify AES-256-GCM behavior against independently published known-answer and negative test vectors.
2. **Byte and envelope tests:** Verify exact header encoding, field lengths, byte order, salt/nonce placement, AAD construction, ciphertext-plus-tag representation, and canonical Base64url handling.
3. **Cross-language tests:** Verify that Python and browser implementations produce and consume identical results for the same fixed test inputs.
4. **Application behavior tests:** Verify resource limits, file-byte preservation, authentication-failure behavior, cancellation, and staged output publication.
5. **KDF tests:** Add password-mode vectors only after ADR-003 selects an exact KDF profile and both implementations are independently reviewed.

Passing one layer does not imply that another layer has passed.

### 2. Use independent primitive test sources

The AES-GCM implementation must be tested against applicable published vectors, including:

- NIST CAVP GCM test vectors, used as informal correctness checks. NIST explicitly notes that using the vectors does not replace formal validation.
- Project Wycheproof AES-GCM test vectors, including valid and invalid cases intended to expose implementation bugs and specification inconsistencies.

The test harness must preserve source attribution and the upstream version or commit used. It must not silently modify upstream vector inputs or expected results. If a vector is excluded because an API cannot represent its parameters, the exclusion and reason must be documented.

External primitive vectors validate the cryptographic API integration. They do not validate the CVX envelope or establish CVX security.

### 3. Publish deterministic CVX known-answer vectors

CVX-specific vectors will use a documented, machine-readable JSON format. Each vector must include, as applicable:

- A stable vector identifier and vector-set version.
- Test category and a short human-readable description.
- Source/provenance when adapted from an external standard or test project.
- Key bytes, nonce bytes, plaintext bytes, and AAD bytes as lowercase hexadecimal strings.
- Expected ciphertext and authentication tag as separate hexadecimal strings, or an explicitly documented combined representation.
- Expected complete AEAD output where useful for comparison with high-level APIs.
- Expected binary envelope bytes and canonical text form for envelope vectors.
- Expected result: valid, invalid, or rejected-before-cryptography.
- Expected failure category for parser tests, without requiring different secret-dependent error messages.
- Any test-only warning or special execution constraint.

The schema must distinguish primitive vectors from envelope vectors. A primitive vector does not implicitly define a CVX envelope.

### 4. Fixed test keys and nonces are test-only

Known-answer tests require reproducible inputs, so published vectors may contain fixed keys and nonces. These values are strictly for tests.

- Test-vector keys and nonces must never be copied into production defaults, examples presented as secure configuration, or application runtime code.
- Production encryption must continue to obtain fresh key material and nonces according to ADR-003 and ADR-004.
- Test code must make the test-only status obvious and keep test fixtures separate from production code.
- Reusing a fixed key/nonce pair is acceptable only inside deterministic test fixtures; it must not be used as an application encryption pattern.

### 5. Cross-language agreement requirements

For every supported primitive vector, both implementations must:

- Accept valid inputs and produce the exact expected ciphertext and tag.
- Reject invalid authentication inputs.
- Agree on the byte representation of ciphertext followed by the authentication tag at the API boundary.
- Use identical nonce, key, and AAD bytes.
- Avoid implicit text encoding, normalization, or lossy conversions in byte-oriented tests.

For every CVX envelope vector, both implementations must:

- Parse the same fields and offsets.
- Interpret multi-byte lengths as unsigned big-endian integers.
- Construct AAD from the exact original bytes specified by ADR-005, not by reserializing parsed fields.
- Accept valid canonical envelopes and reject invalid or non-canonical ones.
- Reject unknown versions, suite IDs, key modes, KDF profile IDs, and nonzero reserved flags.
- Reject truncated input, trailing bytes, inconsistent lengths, invalid tag lengths, and resource-limit violations.
- Return no plaintext when authentication fails.
- Produce byte-for-byte identical serialization for deterministic test inputs.

The Python and browser test suites must each run independently. A cross-language test must not merely call one implementation from the other or share the same serializer/parser code.

### 6. Required test categories

The initial vector set must cover the following groups.

**AES-GCM primitive**
- Empty plaintext and empty AAD.
- Empty plaintext with non-empty AAD.
- Non-empty plaintext with empty AAD.
- Non-empty plaintext and AAD.
- Inputs spanning relevant block boundaries.
- Valid authentication.
- Modified ciphertext, tag, nonce, key, and AAD.
- Truncated tags and malformed input lengths where the API permits direct testing.
- Applicable NIST and Wycheproof valid/invalid vectors.

**Envelope and transport**
- Valid random-key-mode envelopes with deterministic test-only key and nonce.
- Empty and non-empty payloads.
- Header fields and AAD byte-for-byte fixtures.
- Minimum structurally valid AEAD output.
- Every supported boundary and length-encoding case.
- Unknown identifiers and reserved flag values.
- Truncation at each field boundary.
- Trailing bytes and declared-length mismatches.
- Invalid Base64url characters, padding, whitespace, and non-canonical encodings.
- Inputs that exceed configured resource limits.

**Application behavior**
- Byte-exact file round trips for empty, text-like, and arbitrary binary test fixtures.
- No text decoding or newline transformation of file contents.
- Authentication failure does not publish plaintext.
- Cancellation and I/O failure do not mark partial output as complete.
- Temporary output cleanup and collision handling.
- Consistent size-limit behavior across Python and browser implementations.

Password-mode vectors remain blocked until the KDF profile and implementation are selected. Do not invent Argon2id parameters to fill this gap.

### 7. Independent generation and review

Each CVX known-answer vector must be generated or verified using at least two independent paths before publication. For the AES-GCM profile, this means independently invoking the Python high-level API and browser Web Crypto API with identical fixed inputs, then comparing both results to the published expected output.

A vector generated by one implementation and merely replayed by that same implementation is not independent verification.

The test-vector review must verify:
- Input bytes and expected output bytes.
- Header and AAD offsets.
- Ciphertext/tag split and combined API representation.
- Canonical text encoding.
- Negative-case classification.
- Provenance and licensing of externally sourced vectors.

### 8. Automation and release gates

Both implementations must run their applicable tests automatically in continuous integration when code or vector files change.

A change must not be described as interoperable until:
- The Python suite passes.
- The browser suite passes in the documented supported environment.
- Cross-language known-answer and decrypt-the-other-side tests pass.
- Negative and malformed-input tests pass.
- The exact test-vector set and runtime/library versions are recorded.

Test success is evidence of conformance to the tested cases, not proof of security. Independent cryptographic and implementation review remains a separate release requirement.

## Consequences

### Positive

- Tests can detect errors that round-trip tests miss.
- Primitive behavior is separated from CVX-specific serialization.
- Python and browser implementations have the same byte-level target.
- Negative tests make rejection behavior part of interoperability.
- Test-vector provenance and deterministic reproduction become reviewable.

### Trade-offs

- Maintaining external vector sources and local CVX vectors adds ongoing work.
- Browser tests require a documented browser/runtime environment.
- Some API-specific invalid cases may need adapter-level tests rather than direct primitive calls.
- Password-mode interoperability cannot be completed until ADR-003 is resolved.
- Passing test suites does not provide a security proof or formal algorithm validation.

## Required work before implementation freeze

- [ ] Define and publish a JSON schema for CVX vector files.
- [ ] Pin or record the upstream NIST and Wycheproof vector versions used.
- [ ] Build an AES-GCM primitive test adapter for Python.
- [ ] Build an AES-GCM primitive test adapter for browser Web Crypto.
- [ ] Create CVX envelope known-answer vectors with independently verified expected bytes.
- [ ] Create parser, canonical Base64url, and malformed-envelope negative vectors.
- [ ] Add Python/browser CI jobs and record supported runtime versions.
- [ ] Add cross-decryption tests in both directions.
- [ ] Add file behavior tests after ADR-006 size limits are measured.
- [ ] Add password-mode vectors only after ADR-003 is finalized.
- [ ] Obtain independent review of the test plan and vector corpus.

## References

- NIST, [Cryptographic Algorithm Validation Program: Block Cipher Modes](https://csrc.nist.gov/Projects/cryptographic-algorithm-validation-program/cavp-testing-block-cipher-modes): GCM test vectors and the explicit limitation that vectors do not replace formal validation.
- C2SP, [Project Wycheproof](https://github.com/C2SP/wycheproof): community-maintained test vectors for known attacks, implementation bugs, and specification inconsistencies.
- C2SP, [Wycheproof test-vector files](https://github.com/C2SP/wycheproof/blob/main/doc/files.md): AEAD test-vector structure and valid/invalid classifications.
- IETF, [RFC 5116: An Interface and Algorithms for Authenticated Encryption](https://www.rfc-editor.org/rfc/rfc5116.html): AEAD interface, associated data, nonce considerations, and ciphertext/tag representation.
- W3C, [Web Cryptography API](https://www.w3.org/TR/webcrypto-1/): browser cryptographic API behavior.
- MDN, [AesGcmParams](https://developer.mozilla.org/en-US/docs/Web/API/AesGcmParams): browser AES-GCM nonce, additional authenticated data, and tag-length parameters.
- [ADR-002: Practical AEAD and Implementation Baseline](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md).
- [ADR-003: Password Derivation and Key Management](ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md).
- [ADR-004: Nonce Lifecycle and Per-Key Usage](ADR-004-NONCE-LIFECYCLE.md).
- [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md).
- [ADR-006: File Handling and Streaming Design](ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md).

This ADR defines a testing strategy. It does not certify CVX, validate a cryptographic implementation, or establish that any prototype is safe for sensitive data.
