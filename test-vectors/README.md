# CVX Test Vectors

This directory contains language-neutral fixtures shared by the planned Python and browser implementations.

## Structure

- `schema/`: JSON Schema for an individual CVX test-vector record.
- `primitive/`: established primitive known-answer and negative tests.
- `envelope/`: CVX binary envelope serialization and parsing fixtures, including malformed headers, lengths, and unsupported identifiers.
- `transport/`: canonical and rejected Base64url text transport fixtures.
- `negative/`: malformed, truncated, unsupported, and tampered-input fixtures.
- `application/`: file handling, limits, cancellation, and output-publication fixtures.

## Record format

Each individual record is JSON and must validate against:

`schema/cvx-test-vector.schema.json`

Binary values use lowercase hexadecimal with no prefix or whitespace. Each record includes source provenance and an explicit expected outcome. See [ADR-010](../docs/ADR-010-TEST-VECTOR-SCHEMA-AND-VALIDATION-FRAMEWORK.md).

## Important rules

- Fixed keys and nonces are test fixtures only. Never use them in application encryption.
- Do not modify upstream expected values when importing vectors.
- Preserve immutable source revisions and applicable license notices.
- CVX-authored fixtures must cite the exact format/ADR requirement they test.
- A negative authentication case must never expect or expose plaintext.
- Passing vectors is not proof of cryptographic security or formal validation.
- Password-mode fixtures must wait until the exact KDF profile is approved.

The initial AES-256-GCM fixtures are a small, traceable subset of Project Wycheproof. They are not a substitute for the complete upstream corpus or independent review.


## Initial envelope codec corpus

The initial version 1 structural corpus covers the random-key mode only. It includes a valid parser fixture, a serializer known-answer fixture, and rejection fixtures for short headers, invalid magic, unknown version/suite/key mode/KDF profile, reserved password mode, flags, salt/nonce lengths, short AEAD output, truncation, trailing bytes, and oversized declared output.

The transport corpus covers canonical unpadded Base64url and rejects padding, whitespace, invalid alphabet characters, non-canonical unused pad bits, empty payloads, and incorrect prefixes.

These are project-authored draft-format expectations. They are not independent cryptographic known-answer vectors and do not establish that the proposed format is secure. Password mode remains unavailable while its KDF profile is reserved. The Python codec requires an explicit caller-supplied size limit; no universal project limit has been selected.
