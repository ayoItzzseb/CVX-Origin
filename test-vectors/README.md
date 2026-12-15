# CVX Test Vectors

This directory contains language-neutral fixtures shared by the planned Python and browser implementations.

## Structure

- `schema/`: JSON Schema for an individual CVX test-vector record.
- `primitive/`: established primitive known-answer and negative tests.
- `envelope/`: CVX binary envelope serialization and parsing fixtures.
- `transport/`: canonical text transport fixtures.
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
