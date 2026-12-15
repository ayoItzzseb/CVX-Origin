# ADR-012: Strict Envelope Parser and Serialization Test Suite

**Status:** Accepted initial random-key version 1 structural profile; Python CI passed; password mode and compatibility freeze remain blocked  
**Version:** 1.0  
**Date:** 2026-12-15

## Context

ADR-005 proposes a version 1 binary envelope and canonical Base64url transport. ADR-007 requires byte-exact, malformed-input, and cross-language tests. ADR-010 defines the shared vector schema, and ADR-011 provides Python validation and CI.

The repository does not yet contain a complete encryption application. The immediate goal is to implement a small, independently testable format codec that validates the currently usable structural profile. It must not derive keys, perform encryption/decryption, or imply that the draft format is frozen.

## Decision

### 1. Strict parser scope

The initial parser accepts only the version 1 random-key structural profile:
- Magic `CVX\0`, format version `0x01`, suite `0x01`.
- Key mode `0x02` (random key), KDF profile `0x00`, flags `0x00`.
- Salt length zero and nonce length exactly 12 bytes.
- AEAD output length encoded as unsigned 64-bit big-endian and at least 16 bytes.
- Exact input length; no truncation or trailing bytes.
- Caller-supplied maximum envelope size, checked before field-dependent processing.

Password mode is deliberately rejected by this initial codec. KDF profile `0x01` is now defined by ADR-013, but remains unavailable until the Python/browser implementations, dependencies, test vectors, and resource behavior are reviewed. The parser must not silently enable or substitute a KDF.

### 2. Parsing and AAD

The fixed header is exactly 19 bytes. The nonce begins immediately after the header because the accepted initial profile has no salt. The AAD returned by the parser is the exact original input prefix from byte zero through the final nonce byte (31 bytes for this profile). The parser does not reserialize parsed fields to reconstruct AAD.

All parsing is structural only. It does not authenticate the AEAD output, verify a key, or release plaintext.

### 3. Serialization

The initial serializer creates only the same random-key version 1 structural profile. It accepts a 12-byte nonce and an AEAD output of at least 16 bytes, writes the exact fixed header and big-endian output length, and validates the resulting bytes through the strict parser before returning them.

No encryption primitive, key generation, nonce generation, or key custody workflow is included in this codec.

### 4. Canonical text transport

The codec supports the exact `cvx1:` prefix and unpadded Base64url payload. It rejects padding, whitespace, non-ASCII text, characters outside the Base64url alphabet, empty payloads, and non-canonical encodings including non-zero unused pad bits. Decoded bytes must still pass the binary parser.

### 5. Error handling

Malformed and unsupported input raises a single public codec exception type with safe, non-secret-revealing messages. The codec does not include raw input bytes or key material in exception messages.

The parser checks the fixed header before accessing fields, validates identifiers and mode combinations before trusting declared lengths, and compares the calculated exact length with the actual input without allocating from the untrusted length field.

### 6. Resource limits

No universal maximum encoded or decoded size is approved by ADR-006. Every parse, serialize, encode, and decode operation therefore requires a caller-supplied maximum size. The caller must choose that value from a separately measured application profile. The codec does not invent a project-wide limit.

### 7. Test strategy

The shared corpus gains:
- A valid random-key structural envelope with exact expected bytes.
- Negative fixtures for short header, invalid magic, unsupported version/suite/key mode/KDF profile, nonzero flags, invalid salt/nonce lengths, too-short AEAD output, truncation, trailing bytes, and configured size-limit rejection.
- Canonical transport encode/decode fixtures and invalid alphabet, padding, whitespace, empty payload, and non-canonical pad-bit cases.
- A serializer known-answer fixture with exact nonce, AEAD output, and expected envelope bytes.

The Python suite consumes these language-neutral fixtures. The browser suite remains pending until a browser codec exists. CVX envelope fixtures are project-authored test expectations, not independent evidence that the draft format is secure or interoperable.

The initial GitHub Actions run for this suite passed (run #48): schema/corpus validation and the combined Python primitive, envelope, serializer, and transport test command all completed successfully. See [run #48](https://github.com/ayoItzzseb/CVX-Origin/actions/runs/49473901756). The passing run confirms only the included test cases; independent review and browser parity remain open.

## Consequences

### Positive
- The binary layout becomes executable and byte-exact.
- Parser behavior is explicit and regression-tested.
- Resource limits are required at the API boundary.
- AAD is preserved as the original input prefix.
- The same fixtures can later be consumed by browser tests.

### Limitations
- Only random-key structural envelopes are accepted.
- Password mode remains rejected by this initial codec. Its fixed Argon2id profile is defined in ADR-013, but the KDF adapters and cross-language validation are not complete.
- The codec performs no AEAD encryption or decryption.
- No universal maximum size is selected.
- Browser parity and independent format review remain outstanding.
- Passing parser tests does not establish cryptographic security.

## Initial implementation files

- `python/src/cvx_origin/envelope.py`: strict binary parser, serializer, and canonical transport codec.
- `tests/test_envelope_vectors.py`: shared-fixture parser, serializer, and transport tests.
- `test-vectors/envelope/`: valid structural and negative parser fixtures.
- `test-vectors/transport/`: canonical and non-canonical transport fixtures.

## Required work

- [x] Implement the strict random-key version 1 structural parser.
- [x] Implement the matching serializer and exact AAD-prefix extraction.
- [x] Implement canonical Base64url transport handling.
- [x] Add shared valid and negative envelope/transport fixtures.
- [x] Add Python tests that consume the shared fixtures.
- [ ] Obtain independent review of the byte layout and parser behavior.
- [ ] Select and document a measured application size profile.
- [x] Select the fixed Argon2id research profile in ADR-013.
- [ ] Implement and validate both KDF adapters before password-mode support.
- [ ] Implement the browser codec and run the same fixtures.
- [ ] Add independently verified Python/browser byte-for-byte interoperability tests.
- [ ] Freeze the format only after review and compatibility evidence.

## References

- [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md).
- [ADR-006: File Handling and Streaming Design](ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md).
- [ADR-007: Cross-Language Compatibility and Test Vector Strategy](ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md).
- [ADR-010: Test Vector Schema and Validation Framework](ADR-010-TEST-VECTOR-SCHEMA-AND-VALIDATION-FRAMEWORK.md).
- [ADR-011: Automated Test Infrastructure](ADR-011-AUTOMATED-TEST-INFRASTRUCTURE.md).
- [RFC 4648: Base-N Encodings](https://www.rfc-editor.org/rfc/rfc4648.html).
- [RFC 5116: An Interface and Algorithms for Authenticated Encryption](https://www.rfc-editor.org/rfc/rfc5116.html).

This decision establishes a testable draft codec profile only. It does not approve CVX for protecting sensitive information or establish production security.
