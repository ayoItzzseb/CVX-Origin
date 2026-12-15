# CVX-1 Technical Specification

**Project:** CVX: Origin  
**Document version:** 0.1.0  
**Status:** Experimental research proposal  
**Last updated:** 2026-12-15

> [!WARNING]
> This document does not specify a completed or secure cipher. The original encryption construction has not been designed, selected, implemented, or reviewed. This specification is a research framework only. Do not use prototypes based on it to protect sensitive information.

## 1. Scope

CVX-1 is the working name for the first candidate construction investigated by CVX: Origin. The project aims to research an original encryption construction and provide interoperable implementations in Python and JavaScript.

This document distinguishes:
- **Requirements:** properties the project intends to require.
- **Proposals:** possible components under consideration.
- **Unresolved questions:** decisions that must not be guessed by implementers.

Nothing in this draft should be treated as a final normative cryptographic standard.

## 2. Goals

1. Define a precise, reviewable algorithm specification.
2. Define an unambiguous, versioned message format.
3. Support independent Python and browser implementations.
4. Provide reproducible test vectors.
5. Document assumptions, limitations, and security claims.
6. Obtain independent cryptographic review before any stable-release decision.

## 3. Non-goals

- Claiming that a new design is automatically safer than established algorithms.
- Replacing established cryptography before the new construction has earned confidence.
- Hiding the algorithm as a security measure.
- Treating Base64, obfuscation, or a custom file extension as encryption.
- Claiming production readiness based on self-generated tests alone.

## 4. System components

| Component | Responsibility | Status |
|---|---|---|
| Password input | Strict UTF-8 conversion, invalid-surrogate rejection, non-empty input, maximum 1,024 UTF-8 bytes | Defined in ADR-013; implementation tests pending |
| Password KDF | Derive cryptographic key material | Fixed Argon2id research profile selected in ADR-013; implementation and activation pending |
| Key separation | Derive independent subkeys where required | Candidate: HKDF-SHA-256 |
| Practical encryption | Established AEAD integration | Recommended direction; algorithm/library not selected |
| Experimental core | Original encryption construction | Research-only; not designed |
| Serialization | Canonical message encoding | Draft in FORMAT.md |
| File handling | Bounded raw-byte I/O and safe output publication | Direction recorded in ADR-006; implementation limits unresolved |
| Python implementation | Reference implementation | Not started |
| Browser implementation | Interoperable local implementation | Not started |

## 5. Architecture decisions

See [ADR-001: Cryptographic Direction](ADR-001-CRYPTOGRAPHIC-DIRECTION.md) for the project's practical-vs-custom research direction.

See [ADR-002: Practical AEAD and Implementation Baseline](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md) for the provisional AES-256-GCM prototype profile and browser/Python API pairing.

See [ADR-003: Password Derivation and Key Management](ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md) and [ADR-013: Argon2id Password KDF Profile](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md) for the fixed Argon2id research parameters, browser dependency requirements, password-byte handling, salt requirements, and user-managed random-key custody.

See [ADR-004: Nonce Lifecycle and Per-Key Usage](ADR-004-NONCE-LIFECYCLE.md) for the fresh-nonce and per-object key direction. See [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md) for the version 1 binary envelope, identifiers, canonical text transport, and AAD byte range. See [ADR-006: File Handling and Streaming Design](ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md) for bounded single-shot file processing, output staging, metadata handling, and the decision not to invent custom chunking. See [ADR-007: Cross-Language Compatibility and Test Vector Strategy](ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md) for layered testing, deterministic vectors, and interoperability requirements. See [ADR-008: Cryptographic Dependency and Software Supply-Chain Policy](ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md) for dependency admission, pinning, vulnerability response, browser delivery, and release-integrity requirements. See [ADR-009: Implementation Architecture and Repository Structure](ADR-009-IMPLEMENTATION-ARCHITECTURE-AND-REPOSITORY-STRUCTURE.md) for module boundaries, shared test-vector contracts, and separation of practical encryption from research-only experiments. See [ADR-010: Test Vector Schema and Validation Framework](ADR-010-TEST-VECTOR-SCHEMA-AND-VALIDATION-FRAMEWORK.md) for the JSON Schema record format, upstream provenance requirements, and initial AES-GCM corpus. See [ADR-011: Automated Test Infrastructure](ADR-011-AUTOMATED-TEST-INFRASTRUCTURE.md) for the Python corpus validator, primitive-vector tests, and GitHub Actions CI. See [ADR-012: Strict Envelope Parser and Serialization Tests](ADR-012-STRICT-ENVELOPE-PARSER-AND-SERIALIZATION-TESTS.md) for the initial random-key structural parser, serializer, canonical transport codec, and shared fixtures. See [ADR-013: Argon2id Password KDF Profile](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md) for the fixed research KDF profile and password-mode activation gates.

These decisions do not freeze the final message format, browser KDF dependency, nonce lifecycle, file-size limits, streaming design, or production security status. The Argon2id research parameters are defined in ADR-013 but remain disabled pending implementation review and cross-language validation.

## 6. Research foundation

See [RESEARCH-FOUNDATION.md](RESEARCH-FOUNDATION.md) for the project's educational review of construction families, mathematical vocabulary, analysis concepts, and candidate-selection criteria. See [CONSTRUCTION-COMPARISON.md](CONSTRUCTION-COMPARISON.md) for a qualitative comparison of SPN, Feistel, and permutation/sponge families. See [STANDARDS-VS-CUSTOM.md](STANDARDS-VS-CUSTOM.md) for the comparison of established AEAD integration with a custom-primitive research path. These documents do not approve a cipher architecture or algorithm.

## 7. Security model to develop

See [THREAT-MODEL.md](THREAT-MODEL.md) for the initial project threat model. It is a research draft, not evidence that any candidate meets its objectives.

Before a candidate construction is selected, the project must define:
- The assets and messages being protected.
- The capabilities of an attacker.
- Whether attackers can choose plaintexts or request encryptions.
- Whether attackers can modify, replay, truncate, or reorder messages.
- The consequences of password guessing and weak passwords.
- The intended confidentiality and integrity properties.
- The limits of the implementation environment, including browser and desktop side channels.

A candidate must be evaluated against a clearly stated security goal. Terms such as IND-CPA, IND-CCA, and authenticated encryption should be used precisely and only where the relevant model and argument apply.

## 8. Password-based key derivation

Argon2id is the preferred password-KDF candidate, subject to a reviewed and interoperable implementation in both Python and the browser. The browser Web Crypto API defines PBKDF2 but does not define Argon2id as a built-in KDF. Browser Argon2id therefore requires a separately reviewed dependency, potentially WebAssembly. Python's maintained `cryptography` package documents an Argon2id API, but runtime/backend capability and supported versions must be checked.

PBKDF2 remains an alternative for evaluation, not an automatic fallback. Any future PBKDF2 support must have an explicit identifier and separately reviewed parameters. Implementations must never silently switch KDFs based on platform capability.

The provisional password-processing direction is:
- Encode password input as UTF-8 using one documented rule.
- Do not trim whitespace, change case, or silently normalize Unicode.
- Reject invalid Unicode input rather than allowing runtime-specific replacement behavior.
- Enforce a maximum encoded password length before KDF execution.
- Generate a fresh 16-byte salt with a platform CSPRNG for each password-encryption operation.
- Derive 32 bytes for the provisional AES-256-GCM key profile.

The fixed research profile is Argon2id version 19, 65,536 KiB memory, 3 passes, 4 lanes, a 16-byte salt, and 32-byte output, as defined in [ADR-013](ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md). The earlier 1-lane combination is superseded. The profile is not enabled until both implementations, dependencies, vectors, and resource behavior pass review.

## 9. Key separation

HKDF-SHA-256 is a candidate for deriving domain-separated subkeys from suitable key material. The final specification must define the exact input key material, salt and context/info strings, output lengths, and key lifecycle.

Encryption and authentication must never accidentally reuse the same key. The final design must also explain whether a separate MAC is necessary or whether an established authenticated-encryption construction is more appropriate.

## 10. Experimental encryption core

The central research objective is an original construction. No specific mathematical design is approved in version 0.1.0.

A future candidate specification must define, without ambiguity:
- State size and representation.
- Key and nonce inputs.
- Initialization.
- Every transformation and its exact arithmetic domain.
- Round structure and constants.
- Encryption and decryption behavior.
- Input-length handling and padding, if any.
- Domain separation.
- Known security assumptions.
- Known and investigated attack classes.
- Test vectors sufficient for independent implementation.

A candidate must not be described as secure merely because its operations appear complex or because a prototype can reverse its own output.

## 11. Authentication and failure behavior

Message integrity is a required design goal. The practical path will evaluate established authenticated-encryption constructions rather than assume that a custom encryption core provides integrity.

The final design must specify:
- Exactly which bytes are authenticated.
- Tag length and comparison behavior as defined by the selected construction.
- How malformed headers are rejected.
- How authentication failures are handled.
- That plaintext is not released before successful authentication.
- Whether replay protection is in scope.

The project must avoid error behavior that leaks secret-dependent information.

## 12. Nonce and randomness requirements

ADR-004 records the current prototype direction for the provisional AES-256-GCM profile:

- Generate a fresh 96-bit nonce for each encryption operation using the platform CSPRNG.
- Use newly generated or derived key material for each encrypted object, with at most one encryption invocation per key in the initial application profile.
- In password mode, generate a fresh salt and derive a message-specific key for each encryption operation.
- In random-key mode, generate a fresh 32-byte key for each encrypted object.
- Do not use counters, timestamps, ordinary pseudo-random generators, or caller-supplied nonces in the initial application workflow.
- Refuse encryption if the implementation cannot establish that it is using fresh key material.

This is a conservative research direction, not a proof that collisions are impossible or a complete production policy. Recheck current NIST GCM guidance, CSPRNG assumptions, applicable usage limits, and key lifecycle behavior before freezing an implementation profile. See [ADR-004: Nonce Lifecycle and Per-Key Usage](ADR-004-NONCE-LIFECYCLE.md).

Random values must come from a cryptographically secure random-number generator provided by the platform. General-purpose pseudo-random functions are not acceptable substitutes.

## 13. Message envelope

The current version 1 envelope proposal is defined in [ADR-005](ADR-005-MESSAGE-ENVELOPE-FORMAT.md) and summarized in [FORMAT.md](FORMAT.md). It uses explicit format, suite, key-mode, and KDF-profile identifiers; a fixed 19-byte header; a mode-dependent salt; a 12-byte nonce; and a length-prefixed AEAD output containing ciphertext followed by the 16-byte GCM tag. The AAD is the exact original byte sequence from the start of the envelope through the nonce. The canonical text transport is `cvx1:` followed by unpadded Base64url.

This remains a draft proposal. Password-mode profile ID 0x01 is defined by ADR-013 but remains unavailable until the Python/browser implementations, dependencies, test vectors, and resource behavior are reviewed. Maximum message sizes and streaming remain unresolved.

## 14. Cross-language requirements

Python and JavaScript implementations must agree on:
- Password-to-byte conversion.
- KDF parameters and output.
- Key derivation and domain separation.
- Nonce and salt interpretation.
- Binary serialization.
- Encryption and decryption results.
- Authentication and error behavior.

The project will publish test vectors for both valid and invalid inputs. Test vectors must be independently checked, not copied from a single implementation without verification. ADR-007 separates primitive known-answer tests, envelope/serialization tests, cross-language tests, and application behavior tests. Fixed keys and nonces may appear in deterministic test fixtures only; they must never be reused as production defaults. Password-mode vectors must wait until both implementations can consume the exact ADR-013 profile and an independent expected output has been verified. Test success demonstrates conformance only to the tested cases, not cryptographic security.

## 15. Performance, file handling, and resource limits

See [ADR-006](ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md) for the file-handling decision.

The initial file prototype is restricted to bounded, single-shot AEAD operations. Files must be processed as raw bytes without text conversion. The maximum file size must be selected after measuring peak memory and processing time in supported browser and Python environments; no numeric maximum is approved yet. Implementations must reject files above their configured limit before unbounded allocation or expensive cryptographic work.

Decryption output must not be published unless authentication succeeds. A future streaming design must stage output and publish it only after successful end-of-stream/finalization, so truncation or later failure cannot leave a completed-looking partial plaintext file. CVX will not invent its own chunked AES-GCM construction. A future streaming mode requires a reviewed Streaming AEAD construction, maintained compatible implementations, and a separate decision.

The final specification must define safe bounds for:
- Input message and file size.
- Password size.
- KDF memory and iteration parameters.
- Encoded message size.
- Browser memory use.
- Processing time and cancellation behavior.

A parser must reject unsupported or excessive resource parameters before performing expensive operations.

## 16. Open questions

The following are intentionally unresolved:

1. What security model and threat model should CVX target?
2. Which browser Argon2id implementation can be admitted and supported safely and consistently for the profile defined in ADR-013?
3. Should a separately identified PBKDF2 profile be supported for environments that cannot run the reviewed Argon2id implementation?
4. What supported-runtime policy and user-facing password guidance are appropriate for the fixed 1,024-byte input limit?
5. What reviewed random-key export, backup, and transfer workflow should be provided?
6. Is a custom primitive justified, or should originality be limited to a higher-level protocol or format?
7. What nonce requirements follow from the selected construction?
8. What measured maximum file/message sizes are appropriate?
9. If larger files are required, which reviewed Streaming AEAD implementation can be supported in both target environments?
10. What independent expertise is required before a release decision?

## 17. Versioning

Changes to the message format and changes to the cryptographic construction must be versioned separately or unambiguously linked. Implementations must reject unknown versions and algorithm identifiers rather than silently guessing.

A stable version must not be declared until the design, format, test vectors, security analysis, and independent review are complete.

## 18. Compatibility and test vectors

The compatibility test strategy is defined in [ADR-007](ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md), and the shared record schema and corpus policy are defined in [ADR-010](ADR-010-TEST-VECTOR-SCHEMA-AND-VALIDATION-FRAMEWORK.md). The current shared corpus lives in [test-vectors/](../test-vectors/README.md) and validates individual records against [cvx-test-vector.schema.json](../test-vectors/schema/cvx-test-vector.schema.json). Python and browser implementations must independently run the published primitive and envelope vectors. Both must produce byte-identical results for deterministic inputs, decrypt the other implementation's outputs, and reject the same malformed inputs. External NIST and Wycheproof vectors test primitive/API behavior; they do not validate the CVX envelope. Password-mode vectors remain blocked until Python and browser implementations can consume the fixed ADR-013 profile and independent expected outputs are verified. No vector or successful test suite is a security proof.

## 19. Dependency and build integrity

The dependency and software supply-chain requirements are defined in [ADR-008](ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md). Cryptographic dependencies require enhanced review, including exact package identity, maintenance, licensing, advisories, transitive dependencies, API suitability, and independent test coverage. Python and browser dependencies must be pinned with ecosystem-supported integrity data. Browser runtime code must be locally bundled rather than loaded from mutable remote scripts. Before executable distribution, the project should publish an SBOM and evaluate artifact signing and build provenance. These controls are planned requirements; this specification does not claim that they are already implemented.

## 20. Implementation architecture

The intended Python and browser architecture is defined in [ADR-009](ADR-009-IMPLEMENTATION-ARCHITECTURE-AND-REPOSITORY-STRUCTURE.md). Both implementations should share the same logical boundaries for validation, envelope encoding, key management, AEAD operations, file handling, and error behavior. The shared test-vector corpus is the interoperability contract. Experimental primitive research must remain isolated from the practical standards-based encryption path. ADR-009 records a target repository layout; it does not claim that implementation modules or tooling already exist.

## 21. Test-vector corpus status

The initial corpus includes one valid and one invalid AES-256-GCM primitive fixture imported from Project Wycheproof at an immutable upstream commit, plus project-authored draft envelope and transport fixtures. A Python schema/corpus validator, AES-GCM primitive tests, a strict random-key envelope parser/serializer, canonical Base64url transport codec, a fixed-profile Argon2id research adapter, and shared-fixture tests have been added. GitHub Actions runs these tests on pushes and pull requests. The current codec is structural only: it does not derive keys or encrypt/decrypt, rejects password mode pending the ADR-013 implementation and review gates, and requires a caller-supplied size limit. Browser vector runners, NIST CAVP imports, independent envelope review, and cross-language tests remain pending. These tests are conformance checks for the cases included, not evidence of overall security. See the [test-vector corpus README](../test-vectors/README.md).

## 22. Automated test infrastructure

The automated checks are defined in [ADR-011](ADR-011-AUTOMATED-TEST-INFRASTRUCTURE.md) and [ADR-012](ADR-012-STRICT-ENVELOPE-PARSER-AND-SERIALIZATION-TESTS.md). Run the corpus validator with `python scripts/validate_test_vectors.py` and the Python suites with `python -m unittest discover -s tests -v`, after installing the direct development dependencies from `requirements-dev.txt`. The workflow runs these same commands on pushes and pull requests. The current checks cover published AES-GCM primitive fixtures and project-authored structural envelope/transport fixtures; they do not test a CVX encryption application, password KDF, or browser implementation. Direct dependency versions are pinned, but a complete transitive lock with hashes remains pending.

## 23. References

The project should consult current primary specifications and expert guidance, including:
- RFC 9106: Argon2 Memory-Hard Function for Password Hashing and Proof-of-Work Applications.
- RFC 5869: HMAC-based Extract-and-Expand Key Derivation Function (HKDF).
- NIST SP 800-38D: Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC.
- NIST SP 800-57: Recommendation for Key Management.
- Google Tink documentation on Streaming AEAD, as a research reference for future large-file support.
- The Cryptographic Engineering and academic cryptanalysis literature relevant to any future candidate.

References are starting points for research, not endorsements of CVX-1.
