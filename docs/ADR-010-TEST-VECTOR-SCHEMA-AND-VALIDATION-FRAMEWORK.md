# ADR-010: Test Vector Schema and Validation Framework

**Status:** Accepted initial schema and corpus direction; validation tooling pending  
**Version:** 1.0  
**Date:** 2026-12-15

## Context

ADR-007 established a layered testing strategy for primitive behavior, envelope bytes, cross-language interoperability, and application behavior. ADR-009 established a language-neutral shared test-vector directory. This ADR turns those directions into a concrete, versioned JSON record format and initial corpus layout.

The test corpus must distinguish upstream primitive vectors from CVX-authored envelope and application fixtures. It must preserve provenance, expected outcomes, and exact byte sequences. It must not turn test-only keys or nonces into application defaults.

## Decision

### 1. Canonical record format

CVX will use JSON records validated against:

- `test-vectors/schema/cvx-test-vector.schema.json`
- Schema dialect: JSON Schema Draft 2020-12.
- Record schema version: `1.0`.
- Binary values: lowercase hexadecimal strings, with no prefix, whitespace, or separators.
- Byte order: byte sequences are recorded in the exact order consumed or emitted by the relevant API or format.

Each record must have a stable ID, category, description, provenance, input, and expected outcome. The schema deliberately supports both primitive-level and CVX-level tests without conflating their semantics.

Categories:
- `primitive`: known-answer and negative tests for established cryptographic APIs.
- `envelope`: CVX binary envelope serialization and parsing.
- `transport`: canonical CVX text transport encoding and decoding.
- `negative`: malformed, truncated, noncanonical, unsupported, or tampered input.
- `application`: file handling, resource bounds, cancellation, and output publication behavior.

### 2. Provenance is mandatory

Every record must identify its origin.

For upstream vectors, record:
- Original project or standards body.
- Exact source URL.
- Immutable revision, release, or document identifier where available.
- Original vector identifier.
- Applicable license or terms.
- Import date.

For CVX-authored vectors, identify the specification or ADR that defines the expected behavior and the source revision of that project document.

Do not silently edit upstream expected values. If an upstream vector needs adaptation for an API, retain the original source identity and document the transformation separately. Never label a CVX-authored fixture as an official standards-body vector.

### 3. Initial primitive corpus

The initial AES-GCM corpus will include a small, traceable subset of Project Wycheproof AES-GCM vectors, imported from an immutable upstream commit. It will include:
- A valid AES-256-GCM known-answer/decryption case.
- An invalid AES-256-GCM case with a modified authentication tag.

These are deliberately test-only values. Fixed keys and nonces are permitted in published test fixtures and must never be used as runtime defaults or real encryption material.

The full upstream corpus should be imported or consumed through a pinned revision in a later tooling milestone. Any imported corpus must retain upstream licensing and provenance notices.

NIST CAVP GCM vectors should also be evaluated and imported as a separate source set. NIST explicitly states that its published vectors support informal correctness checks and do not replace formal CAVP validation.

### 4. CVX envelope and parser fixtures

CVX-authored envelope fixtures must be added only against the reviewed envelope proposal and its exact byte-level rules.

Required cases include:
- Valid structural header and exact byte layout.
- Each supported key mode and identifier combination.
- Header/AAD byte equality.
- Declared output length boundaries.
- Truncated fixed header, salt, nonce, and AEAD output.
- Trailing bytes.
- Unknown version, suite, key mode, or KDF profile.
- Reserved flag bits.
- Invalid mode/KDF/salt combinations.
- Noncanonical Base64url, padding, whitespace, and invalid unused pad bits.
- Authentication failure after a structurally valid parse.

Password-mode expected outputs remain blocked until ADR-003 selects an exact KDF profile and both implementations use the approved profile. No placeholder KDF parameters may be treated as normative.

### 5. Expected outcomes

The schema uses an explicit outcome:
- `success`: the operation should succeed and any expected output bytes are specified.
- `reject`: the input must be rejected during validation or parsing.
- `authentication_failure`: AEAD authentication must fail and no plaintext may be released.

A negative vector must not include expected plaintext output. Tests must verify that failed authentication does not publish partial or unauthenticated plaintext.

The implementation test harness may map these outcomes to language-specific assertions, but the shared JSON record remains language-neutral.

### 6. Corpus layout

The initial layout is:

```text
test-vectors/
├── README.md
├── schema/
│   └── cvx-test-vector.schema.json
├── primitive/
│   └── aes-gcm/
│       ├── README.md
│       ├── wycheproof-aes256-valid-091.json
│       └── wycheproof-aes256-invalid-130.json
├── envelope/
│   └── .gitkeep
├── transport/
│   └── .gitkeep
├── negative/
│   └── .gitkeep
└── application/
    └── .gitkeep
```

The schema validates individual vector records. Corpus-level manifests and automated schema validation may be added when CI is introduced.

### 7. Validation rules for future tooling

A future shared validation command must:
1. Parse JSON strictly and reject duplicate object keys.
2. Validate every record against the committed JSON Schema.
3. Validate hex syntax and even-length byte encoding.
4. Check record IDs for uniqueness across the corpus.
5. Check provenance fields and immutable upstream revision references.
6. Run primitive records through the supported Python and browser APIs.
7. Run CVX records through both envelope codecs and application adapters.
8. Compare Python and browser outputs byte-for-byte.
9. Verify all negative cases reject as specified.
10. Ensure no plaintext is emitted or published after authentication failure.

Schema validation alone is not cryptographic validation. A record can be structurally valid while containing an incorrect expected result. Upstream vectors and CVX-authored expected outputs must be independently verified.

### 8. No security claim from test success

Passing these tests demonstrates only that the tested implementation agrees with the tested vectors and expected behavior. It does not prove:
- The security of AES-GCM usage in the application.
- Correct nonce lifecycle across all environments.
- Correct password KDF parameters or implementation.
- Resistance to side channels, device compromise, or future cryptanalysis.
- Security of an original CVX primitive.
- Formal validation or independent cryptographic review.

## Consequences

### Positive
- Python and browser tests can consume the same records.
- Upstream vectors remain traceable to immutable sources.
- Negative cases become first-class test records.
- The corpus can grow without embedding test logic in application code.
- KDF-dependent vectors remain blocked until the KDF decision is complete.

### Trade-offs
- Provenance metadata adds maintenance work.
- The initial schema supports several test layers and requires clear category discipline.
- Imported upstream corpora may need a small adapter because source schemas differ.
- The project must independently verify CVX-authored expected outputs.

## Required work

- [x] Define the initial JSON Schema Draft 2020-12 record format.
- [x] Create the shared test-vector directory structure.
- [x] Import a valid AES-256-GCM Wycheproof fixture with immutable provenance.
- [x] Import an invalid AES-256-GCM modified-tag fixture with immutable provenance.
- [ ] Evaluate and import applicable NIST CAVP GCM vectors with source metadata.
- [ ] Add automated JSON Schema and corpus-wide uniqueness validation.
- [ ] Add Python and browser primitive-vector runners.
- [ ] Add CVX envelope, transport, and parser-negative fixtures after format review.
- [ ] Independently verify CVX-authored expected outputs.
- [ ] Add cross-language CI and authentication-failure output tests.
- [ ] Add password-mode fixtures only after ADR-003 is resolved.

## References

- NIST, [CAVP Testing: Block Cipher Modes](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/cavp-testing-block-cipher-modes): published GCM vectors are for informal correctness checks and do not replace formal validation.
- NIST, [SP 800-38D: Recommendation for Galois/Counter Mode](https://csrc.nist.gov/pubs/sp/800/38/d/final).
- C2SP, [Project Wycheproof](https://github.com/C2SP/wycheproof): test vectors for known attacks, specification inconsistencies, and implementation bugs.
- C2SP, [Wycheproof test-vector file documentation](https://github.com/C2SP/wycheproof/blob/main/doc/files.md): AES-GCM vector types and validity classifications.
- C2SP, [Wycheproof vector format documentation](https://github.com/C2SP/wycheproof/blob/main/doc/formats.md).
- [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md).
- [ADR-007: Cross-Language Compatibility and Test Vector Strategy](ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md).
- [ADR-009: Implementation Architecture and Repository Structure](ADR-009-IMPLEMENTATION-ARCHITECTURE-AND-REPOSITORY-STRUCTURE.md).

This ADR defines the initial test-record format and corpus policy. It does not claim that CVX implementations, schema validators, or CI test runners are already complete.
