# ADR-005: CVX Message Envelope Format

**Project:** CVX: Origin  
**Decision:** ADR-005  
**Status:** Accepted draft format direction; implementation freeze pending validation  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This is a proposed interoperable envelope for future research prototypes, not a security certification. CVX is not approved for protecting sensitive information.

## 1. Context and scope

CVX needs one portable envelope that Python and browser implementations can parse identically. Earlier notes listed possible fields without fixing byte order, lengths, canonical encoding, authenticated metadata, or tag representation.

This decision records a compact binary envelope for the provisional AES-256-GCM profile in ADR-002, using the password and key lifecycle directions in ADR-003 and ADR-004.

The envelope is a serialization format, not a new cipher. The separate research track for an original primitive does not change the practical AEAD suite defined here.

## 2. Decision summary

Version 1 proposes:
- A four-byte magic value and one-byte format version.
- Explicit AEAD suite, key-mode, and KDF-profile identifiers.
- One reserved flags byte, which must be zero.
- Explicit salt and nonce lengths.
- An unsigned 64-bit big-endian AEAD-output length.
- An optional password salt, a 96-bit nonce, and the AEAD output.
- A canonical text form using unpadded Base64url.

For the provisional AES-256-GCM suite, the AEAD output is ciphertext immediately followed by the 128-bit authentication tag. There is no separate HMAC field.

## 3. Binary envelope layout

All multi-byte integers use network byte order (big-endian). Fields appear in exactly this order:

| Order | Field | Size | Version 1 rule |
|---:|---|---:|---|
| 1 | Magic | 4 bytes | ASCII bytes CVX followed by 0x00 |
| 2 | Format version | 1 byte | 0x01 |
| 3 | AEAD suite ID | 1 byte | 0x01 = provisional AES-256-GCM |
| 4 | Key mode ID | 1 byte | 0x01 = password-derived; 0x02 = random key |
| 5 | KDF profile ID | 1 byte | 0x00 = none; 0x01 = Argon2id profile defined by ADR-013 |
| 6 | Flags | 1 byte | 0x00 only; all other values rejected |
| 7 | Salt length | 1 byte | 16 in password mode; 0 in random-key mode |
| 8 | Nonce length | 1 byte | 12 |
| 9 | AEAD output length | 8 bytes | Unsigned big-endian length of ciphertext plus tag |
| 10 | Salt | Variable | Present only in password mode |
| 11 | Nonce | 12 bytes | Required for AES-GCM |
| 12 | AEAD output | Variable | Ciphertext followed by the 16-byte GCM tag |

The fixed header through the AEAD-output length is 19 bytes. The salt and nonce follow it, then the AEAD output.

### 3.1 Identifier registry

**AEAD suite IDs**

| ID | Meaning | Status |
|---:|---|---|
| 0x01 | AES-256-GCM, 96-bit nonce, 128-bit tag | Provisional baseline from ADR-002 |

**Key mode IDs**

| ID | Meaning |
|---:|---|
| 0x01 | Password-derived key |
| 0x02 | Randomly generated key |

**KDF profile IDs**

| ID | Meaning | Status |
|---:|---|---|
| 0x00 | No password KDF; random-key mode only | Defined |
| 0x01 | Argon2id profile defined by ADR-013 | Defined; implementation unavailable until both implementations and dependencies are reviewed |

The KDF profile identifier names a complete fixed profile, not caller-selected resource parameters. Version 1 does not carry arbitrary Argon2 memory, pass, or lane values. Profile 0x01 is specified by [ADR-013](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md), but password mode remains unavailable until its Python/browser implementations and dependencies are reviewed. A parser must reject unknown or unavailable profile IDs before attempting key derivation.

### 3.2 Mode-specific consistency rules

Password mode (key mode 0x01):
- KDF profile ID must be a supported non-zero value.
- Salt length must be exactly 16.
- The salt must be freshly generated for each password-encryption operation as directed by ADR-003.
- The derived key is message-specific.
- No raw password or derived key is stored in the envelope.

Random-key mode (key mode 0x02):
- KDF profile ID must be 0x00.
- Salt length must be zero.
- The 32-byte random key is kept outside the envelope.
- The key must be freshly generated for each encrypted object under ADR-004.

All version 1 modes:
- Nonce length must be exactly 12.
- Flags must be exactly zero.
- Suite ID must be supported.
- AEAD output length must be at least 16 bytes, because the 128-bit tag is included.
- The nonce and salt are public metadata, not secret key material.

## 4. Authenticated associated data (AAD)

For version 1, the AAD is the exact byte sequence from the first magic byte through the final nonce byte:

**AAD = fixed 19-byte header || salt bytes || nonce bytes**

This includes the magic, format version, suite ID, key mode, KDF profile, flags, declared lengths, salt, and nonce. Implementations must authenticate the exact bytes parsed from the envelope. They must not parse fields and then re-serialize them using a different encoding to construct AAD.

The nonce is also supplied as the AEAD nonce input. Including it in AAD is intentional: it makes the complete visible header prefix part of the authenticated envelope representation.

The AEAD output is passed unchanged to AES-GCM authenticated decryption. For the selected API profile, it consists of ciphertext followed by the 16-byte tag.

Authentication failure must produce a single decryption-failure outcome. No plaintext, partial plaintext, or unauthenticated output may be released.

## 5. Length and parser rules

The 8-byte output-length field is an unsigned 64-bit integer in big-endian order. It counts the complete AEAD output, including the tag, but does not count the header, salt, or nonce.

A version 1 parser must:
1. Check that the input contains the complete 19-byte fixed header before reading fields.
2. Validate magic, version, suite, mode, KDF profile, flags, salt length, and nonce length.
3. Validate mode-specific field combinations before KDF work.
4. Check length arithmetic safely and confirm the input contains exactly the declared salt, nonce, and AEAD output.
5. Reject truncated data and all trailing bytes.
6. Reject output lengths shorter than the GCM tag.
7. Enforce an implementation-specific maximum input size before large allocations or cryptographic work.
8. Reject unsupported KDF profiles without silently substituting another profile.
9. Perform authenticated decryption only after structural validation.
10. Return plaintext only after successful authentication.

The wire field can represent lengths larger than any intended browser or Python implementation should accept. A 64-bit field is not permission to allocate that amount of memory. The actual maximum message size remains for a separate resource-limit decision and must be applied before allocation.

## 6. Canonical text transport

The canonical text form is:

    cvx1:<UNPADDED_BASE64URL_BINARY_ENVELOPE>

Rules:
- The prefix is exactly lowercase ASCII cvx1:.
- The payload uses the Base64url alphabet from RFC 4648 section 5.
- Padding characters are omitted.
- No spaces, tabs, line breaks, or other separators are permitted inside the payload.
- No additional textual header fields are permitted.
- Decoders must reject characters outside the permitted alphabet and reject non-canonical encodings, including non-zero unused pad bits.
- After decoding, the binary envelope must independently pass every version 1 structural check.

Base64url is only a transport encoding. It does not provide confidentiality, authenticity, or integrity. The previous illustrative BEGIN CIPHERVAULT CVX block is superseded by this canonical text form for the version 1 proposal.

## 7. Versioning and extensibility

The format version is independent of the AEAD suite ID and KDF profile ID.

- Unknown format versions must be rejected.
- Unknown suite, key mode, or KDF profile identifiers must be rejected.
- Version 1 flags are reserved and must be zero.
- Version 1 has no extension area and no optional trailing fields.
- Any incompatible structural change requires a new format version.
- Adding a new cryptographic suite or KDF profile requires a separately reviewed identifier assignment and compatibility tests.
- Implementations must never guess an algorithm or reinterpret unknown identifiers.

No implementation may infer that a message is encrypted with a custom CVX-1 primitive merely because the project is named CVX: Origin.

## 8. Decisions deliberately left open

This ADR does not freeze:
- A reviewed and interoperable Argon2id implementation for profile 0x01; its parameters are now defined by ADR-013.
- Maximum ciphertext, message, or file size.
- Streaming or chunked file encryption.
- Key export, backup, or recovery workflows.
- A production key lifecycle or multi-message key reuse policy.
- Optional metadata, compression, attachments, or multi-recipient support.
- A stable public compatibility guarantee.

Those topics require separate decisions and tests. Streaming encryption must use a reviewed construction and authenticate chunk order, boundaries, and finalization. This envelope is currently a single-object, single-AEAD-operation proposal.

## 9. Consequences

**Benefits**
- Python and browser implementations have one byte-level layout to target.
- Algorithm and key-mode interpretation is explicit.
- AAD construction is deterministic and does not depend on re-serialization.
- Ciphertext and tag representation matches the selected high-level AEAD APIs.
- Strict length and identifier rules reduce ambiguity and parser attack surface.
- Text transport has one canonical representation.

**Trade-offs**
- Password mode cannot be enabled until the ADR-013 profile is implemented, benchmarked, tested across languages, and reviewed.
- The single-operation format does not solve large-file streaming.
- The one-encryption-per-key rule in ADR-004 may be restrictive but remains the initial application policy.
- The 64-bit length field still requires conservative implementation-specific limits.
- A future incompatible format change will require a new version and migration policy.

## 10. Required validation before implementation freeze

- [ ] Review the byte layout independently.
- [ ] Follow ADR-007 to define machine-readable vectors, independently verify expected bytes, and run Python/browser cross-language tests.
- [x] Define the fixed Argon2id profile in ADR-013.
- [ ] Validate both implementations and dependencies before enabling password-mode profile ID 0x01.
- [ ] Confirm browser and Python AES-GCM APIs produce the same ciphertext-plus-tag representation.
- [ ] Verify exact AAD bytes with independent test vectors.
- [ ] Test empty plaintext, boundary lengths, malformed headers, truncation, and trailing data.
- [ ] Test unknown versions, suites, key modes, KDF profiles, and flags.
- [ ] Test non-canonical Base64url and invalid padding bits.
- [ ] Define maximum encoded and decoded sizes before implementation.
- [ ] Confirm no plaintext is returned on authentication failure.
- [ ] Obtain independent review before making any security claims.

### Initial executable validation status

ADR-012 now provides a Python structural parser/serializer for the random-key version 1 profile and canonical Base64url transport tests. The initial shared corpus checks a valid structure, exact AAD prefix, serialization bytes, malformed identifiers and lengths, truncation, trailing data, size limits, and non-canonical transport. The expanded Python CI suite passed in [run #48](https://github.com/ayoItzzseb/CVX-Origin/actions/runs/49473901756). This is not an independent review, does not implement AEAD decryption, and does not freeze the format. Password mode remains unavailable pending ADR-013 implementation, dependency, benchmark, and cross-language validation; browser validation remains outstanding.

## 11. References

1. **RFC 5116: An Interface and Algorithms for Authenticated Encryption.** Defines AEAD inputs, associated-data purpose, authentication failure behavior, and nonce considerations.  
   https://www.rfc-editor.org/rfc/rfc5116.html

2. **RFC 4648: The Base16, Base32, and Base64 Data Encodings, especially Sections 3 and 5.** Defines Base64url, padding behavior, and handling of non-alphabet characters.  
   https://www.rfc-editor.org/rfc/rfc4648.html

3. **W3C Web Cryptography API.** Defines browser AES-GCM operations and additional authenticated data.  
   https://www.w3.org/TR/webcrypto-1/

4. **Python cryptography: Authenticated encryption.** Documents the high-level AESGCM API and its ciphertext-plus-tag output behavior.  
   https://cryptography.io/en/stable/hazmat/primitives/aead/

5. **ADR-002: Practical AEAD and Implementation Baseline.**  
   https://github.com/ayoItzzseb/CVX-Origin/blob/main/docs/ADR-002-AEAD-IMPLEMENTATION-BASELINE.md

6. **ADR-003: Password Derivation and Key Management.**  
   https://github.com/ayoItzzseb/CVX-Origin/blob/main/docs/ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md

7. **ADR-004: Nonce Lifecycle and Per-Key Usage.**  
   https://github.com/ayoItzzseb/CVX-Origin/blob/main/docs/ADR-004-NONCE-LIFECYCLE.md

8. **ADR-007: Cross-Language Compatibility and Test Vector Strategy.**  
   https://github.com/ayoItzzseb/CVX-Origin/blob/main/docs/ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md

These references support format design and API interoperability. They do not certify CVX or its future implementation.
