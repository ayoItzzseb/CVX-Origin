# CVX Message Format Proposal

**Status:** Draft 0.2.0; aligned with ADR-005; initial random-key structural codec implemented per ADR-012  
**Applies to:** CVX: Origin envelope version 1  
**Last updated:** 2026-12-15

> [!WARNING]
> This is an experimental format proposal, not a frozen interoperable standard or security certification. Do not use prototypes based on it to protect sensitive information.

## 1. Purpose

The CVX envelope defines a portable representation for one encrypted object. It is designed for matching Python and browser implementations and uses the provisional AES-256-GCM profile recorded in ADR-002.

The envelope is a serialization format, not a cipher. The original-primitive research track is separate from the practical AEAD suite.

The normative draft layout and rules are recorded in [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md). File I/O, size limits, safe output publication, and future streaming requirements are recorded separately in [ADR-006: File Handling and Streaming Design](ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md). The initial Python structural parser, serializer, and canonical transport codec are documented in [ADR-012](ADR-012-STRICT-ENVELOPE-PARSER-AND-SERIALIZATION-TESTS.md).

## 2. Binary layout

Version 1 uses this exact field order:

| Field | Size | Version 1 rule |
|---|---:|---|
| Magic | 4 bytes | CVX followed by 0x00 |
| Format version | 1 byte | 0x01 |
| AEAD suite ID | 1 byte | 0x01 = provisional AES-256-GCM |
| Key mode ID | 1 byte | 0x01 password; 0x02 random key |
| KDF profile ID | 1 byte | 0x00 none; 0x01 fixed Argon2id research profile defined in ADR-013, not yet enabled |
| Flags | 1 byte | Must be 0x00 |
| Salt length | 1 byte | 16 in password mode; 0 in random-key mode |
| Nonce length | 1 byte | 12 |
| AEAD output length | 8 bytes | Unsigned big-endian; includes tag |
| Salt | Variable | Password mode only |
| Nonce | 12 bytes | Required |
| AEAD output | Variable | Ciphertext followed by 16-byte GCM tag |

The fixed header is 19 bytes. In password mode, the salt is 16 bytes. In random-key mode, no salt bytes are present. The 96-bit nonce follows the salt in both modes.

The 64-bit length field counts ciphertext plus tag, not the header or nonce. It does not authorize implementations to allocate arbitrarily large buffers. A separate resource-limit decision must define practical maxima.

## 3. Authenticated metadata

The AES-GCM additional authenticated data (AAD) is the exact byte sequence from the first magic byte through the final nonce byte:

    fixed header || salt || nonce

Implementations authenticate the original parsed bytes. They must not parse and re-serialize metadata into a different representation before creating AAD.

The AEAD output is stored as ciphertext immediately followed by the 16-byte authentication tag. There is no separate HMAC field.

## 4. Canonical text transport

The text representation is:

    cvx1:<UNPADDED_BASE64URL_BINARY_ENVELOPE>

The prefix is exactly lowercase ASCII cvx1:. The payload uses the Base64url alphabet from RFC 4648 section 5. Padding is omitted. No whitespace, line breaks, or extra header fields are permitted. Non-canonical encodings are rejected. The binary envelope must still pass all structural checks after decoding.

Base64url is transport encoding only. It is not encryption or authentication.

## 5. Initial codec implementation status

The Python codec currently accepts only the version 1 random-key structural profile (key mode 0x02, KDF profile 0x00, no salt). It validates the 19-byte fixed header, supported identifiers, flags, field lengths, the 12-byte nonce, minimum 16-byte AEAD output, exact total length, and a caller-supplied maximum envelope size. It exposes the original authenticated-data prefix as the exact parsed bytes through the nonce. The serializer emits this same structural profile and validates its output through the parser.

The canonical text codec accepts only lowercase `cvx1:` plus unpadded Base64url and rejects padding, whitespace, invalid alphabet characters, non-canonical pad bits, and oversized encoded input. Binary structure is checked separately after decoding.

This codec performs no key derivation, encryption, decryption, or authentication. Password mode remains rejected even though its fixed Argon2id research profile is now defined in ADR-013; Python/browser KDF adapters, dependency review, shared vectors, and resource testing remain pending. No universal size maximum is approved; callers must supply a measured limit. The current Python tests consume project-authored fixtures in [test-vectors](../test-vectors/README.md). Browser parity and independent format review remain pending.

## 6. Important unresolved work

- Browser Argon2id dependency admission, implementation, and cross-language validation for the fixed profile in ADR-013.
- Maximum encoded and decoded message sizes.
- Streaming and large-file support, as described in ADR-006.
- Key export, backup, and recovery workflow.
- Independent format review and cross-language test vectors.

Password-mode KDF profile ID 0x01 is defined by ADR-013 but must not be enabled until both implementations, dependencies, shared vectors, and resource behavior are validated. Version 1 remains a single-object envelope; ADR-006 does not authorize custom chunking or a streaming extension to this format.

## 7. References

- [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md)
- [ADR-006: File Handling and Streaming Design](ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md)
- [ADR-012: Strict Envelope Parser and Serialization Tests](ADR-012-STRICT-ENVELOPE-PARSER-AND-SERIALIZATION-TESTS.md)
- [ADR-002: Practical AEAD and Implementation Baseline](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md)
- [ADR-003: Password Derivation and Key Management](ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md)
- [ADR-004: Nonce Lifecycle and Per-Key Usage](ADR-004-NONCE-LIFECYCLE.md)
- [RFC 5116: Authenticated Encryption](https://www.rfc-editor.org/rfc/rfc5116.html)
- [RFC 4648: Base64url](https://www.rfc-editor.org/rfc/rfc4648.html)
