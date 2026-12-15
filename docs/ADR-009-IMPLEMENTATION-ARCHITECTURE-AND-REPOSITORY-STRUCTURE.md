# ADR-009: Implementation Architecture and Repository Structure

**Status:** Accepted architecture direction; concrete package layout and implementation pending  
**Version:** 1.0  
**Date:** 2026-12-15

## Context

CVX has documented its threat model, provisional practical AEAD direction, password/key-management requirements, envelope proposal, file-handling constraints, cross-language test strategy, and dependency policy. The next step is to define an implementation architecture that keeps those responsibilities separate and makes the Python and browser implementations independently testable.

The architecture must avoid mixing the practical, standards-based encryption path with research into a possible original primitive. It must also make the wire format and test vectors the shared interoperability contract rather than relying on one implementation's internal behavior.

This ADR records a logical architecture and an intended repository layout. It does not select exact dependency versions, freeze the envelope format, approve a KDF profile, or claim production security.

## Decision

### 1. Separate the practical path from custom-primitive research

The repository will maintain two clearly separated tracks:

**Practical interoperability track**
- Uses the provisional established AES-256-GCM profile recorded in ADR-002.
- Uses the browser Web Crypto API and a reviewed Python high-level cryptography API.
- Implements the versioned envelope proposal only after its unresolved validation gates are met.
- Must not call or depend on an experimental CVX-1 primitive.

**Experimental primitive research track**
- Contains mathematical notes, candidate definitions, analysis scripts, and research-only experiments if and when justified.
- Must not be imported by the practical encryption path.
- Must not be presented as a secure replacement for established AEAD.
- Must carry clear research-only warnings in documentation and user-facing interfaces.

The word CVX-1 remains the project/specification name. It does not imply that an original cipher is complete or approved.

### 2. Use a layered architecture

Both implementations should follow the same conceptual layers. Their internal code may differ where the platform APIs require it, but responsibilities and externally observable behavior must match.

| Layer | Responsibility | Must not do |
|---|---|---|
| User interface / adapters | Collect input, show status, handle cancellation and file selection | Implement cryptographic primitives or parse formats independently |
| Application service | Coordinate encrypt/decrypt workflows and enforce operation policy | Invent alternate formats or silently downgrade algorithms |
| Input validation | Validate types, sizes, mode choices, and bounds before expensive work | Trust filenames, metadata, or untrusted header fields |
| Envelope codec | Parse and serialize exact versioned bytes and canonical text transport | Perform KDF or release plaintext |
| Key management | Convert password input, invoke the approved KDF, handle random-key input/output boundaries | Log or persist secrets by default |
| Crypto provider | Call the platform/high-level AEAD API with exact key, nonce, AAD, and payload bytes | Define serialization or silently select a different algorithm |
| File adapter | Preserve raw bytes, enforce limits, stage outputs until success | Publish partially authenticated plaintext |
| Test and vector harness | Verify primitive, envelope, interoperability, and application behavior | Treat passing tests as proof of security |

### 3. Python implementation boundaries

The Python implementation should be a reference library with a thin optional command-line or demonstration interface, not a monolithic script.

Intended logical modules:

- `envelope`: strict binary parsing, serialization, and canonical Base64url transport.
- `validation`: input bounds, identifiers, lengths, and mode/profile consistency.
- `aead`: narrow adapter around the approved AES-GCM API.
- `kdf`: interface for the approved password KDF; no concrete Argon2id profile until ADR-003 is resolved.
- `keys`: random-key generation and explicit key-input/output boundaries.
- `service`: application-level encrypt/decrypt orchestration.
- `files`: bounded raw-byte file processing and staged output behavior.
- `errors`: stable internal error categories and safe external messages.
- `tests`: primitive, parser, vector, cross-language, and application tests.

The Python code should use type annotations, explicit byte-oriented interfaces, and narrow functions. Cryptographic operations should be delegated to maintained high-level APIs. Avoid implementing AES, GCM, Argon2, or other standard primitives from scratch.

### 4. Browser implementation boundaries

The browser implementation should be a standalone local-first application, with the same logical boundaries as Python.

Intended logical modules:

- `ui`: presentation, input controls, status, and accessibility.
- `app`: operation orchestration and user-facing workflow.
- `envelope`: strict binary codec and canonical Base64url transport.
- `validation`: input bounds and format/profile validation.
- `crypto`: narrow adapter around Web Crypto API AES-GCM.
- `kdf`: adapter interface only until ADR-003 approves a browser implementation.
- `keys`: ephemeral key handling and explicit random-key workflow.
- `files`: raw-byte file handling, limits, and staged output.
- `errors`: internal error categories and safe user-facing messages.

The browser implementation must not load cryptographic code from a CDN or send plaintext, passwords, derived keys, or random encryption keys to a server. It must not place secrets in URLs, local storage, session storage, analytics, or console logs. The exact browser support baseline and Content Security Policy remain implementation tasks under ADR-008.

### 5. Shared format contract

The binary envelope and canonical text representation are the contract shared by Python and browser implementations.

- Keep format constants and field definitions aligned with ADR-005 and FORMAT.md.
- Parse the original input bytes and authenticate the exact specified AAD bytes; do not authenticate a reserialized approximation.
- Reject unsupported versions, suite identifiers, key modes, KDF profiles, flags, invalid lengths, truncation, trailing bytes, and noncanonical text encodings.
- Apply encoded and decoded size bounds before unbounded allocation or expensive KDF work.
- Keep KDF work behind successful structural validation.
- Do not silently fall back to another suite or KDF.
- Do not release plaintext until AEAD authentication succeeds.

Any change to this shared contract must update the format document, ADRs, test vectors, and both implementations together. Compatibility-breaking changes require an explicit format-version decision.

### 6. Shared test-vector contract

The `test-vectors/` directory will be the language-neutral source of truth for deterministic fixtures.

It should contain:
- A documented JSON schema.
- Primitive known-answer and negative vectors with upstream provenance.
- Envelope serialization and parsing vectors.
- Cross-language encrypt/decrypt fixtures using fixed test-only keys and nonces.
- Malformed-input and authentication-failure cases.
- Password-mode fixtures only after ADR-003 approves an exact KDF profile.

Python and browser tests should consume the same fixtures rather than maintain independent copies. A fixture must identify its source, version, expected result, and whether it is an upstream primitive vector or a CVX envelope vector. Test fixtures must never be copied into production defaults.

### 7. Intended repository layout

The following is a target structure, not a claim that implementation files already exist:

```text
CVX-Origin/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/                 # CI and security checks, added with implementation
├── docs/
│   ├── ADR-001-CRYPTOGRAPHIC-DIRECTION.md
│   ├── ADR-002-AEAD-IMPLEMENTATION-BASELINE.md
│   ├── ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md
│   ├── ADR-004-NONCE-LIFECYCLE.md
│   ├── ADR-005-MESSAGE-ENVELOPE-FORMAT.md
│   ├── ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md
│   ├── ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md
│   ├── ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md
│   ├── ADR-009-IMPLEMENTATION-ARCHITECTURE-AND-REPOSITORY-STRUCTURE.md
│   ├── CVX-1-SPEC.md
│   ├── FORMAT.md
│   ├── ROADMAP.md
│   └── SECURITY.md
├── python/
│   ├── src/cvx_origin/             # Python package
│   └── tests/
├── browser/
│   ├── src/                        # Browser application modules
│   ├── public/                     # Static assets only
│   └── tests/
├── test-vectors/
│   ├── schema/
│   ├── primitive/
│   ├── envelope/
│   └── negative/
├── research/
│   ├── notes/
│   └── experiments/                # Research-only; never imported by practical path
├── CONTRIBUTING.md
├── LICENSE
├── CODE_OF_CONDUCT.md
├── README.md
└── .gitignore
```

The exact package manager, build system, test framework, and dependency versions are intentionally not selected here. Those choices must follow ADR-008 and be recorded when implementation begins.

### 8. Error and secret-handling boundaries

- Internal code may use distinct error categories for debugging and tests.
- User-facing decryption errors should not reveal secret-dependent details or distinguish authentication failure subtypes.
- Do not log passwords, keys, plaintext, decrypted file contents, or full secret-bearing payloads.
- Clear or release secret buffers when practical, while documenting that managed runtimes and browser APIs may make guaranteed memory erasure impossible.
- Avoid secret persistence. Any future key export, backup, or recovery feature requires a separate design.
- Keep cancellation and cleanup behavior explicit, especially for file operations and staged output.

### 9. CI and implementation sequencing

Implementation should proceed in small, testable stages:

1. Create the target directories and project metadata without adding unnecessary dependencies.
2. Define the language-neutral test-vector schema and import a pinned, provenance-recorded subset of upstream primitive vectors.
3. Implement strict envelope parsing and serialization with no encryption UI yet.
4. Verify parser and codec behavior independently in Python and browser environments.
5. Add the AES-GCM adapters and test them against independent known-answer vectors.
6. Add deterministic cross-language fixtures and both directions of cross-decryption.
7. Resolve ADR-003 before implementing password-based encryption.
8. Add random-key workflow, bounded file handling, and staged output behavior.
9. Add CI, dependency checks, lock files, and release controls under ADR-008.
10. Obtain external review before considering any stable release.

CI should run separate jobs for Python, browser unit tests, shared vector validation, and dependency/security checks. Release workflows must remain separate from untrusted pull-request workflows and follow ADR-008.

### 10. Explicitly unresolved decisions

This ADR does not decide:
- Exact Python package versions or supported Python versions.
- Browser bundler, package manager, or supported browser versions.
- Exact Argon2id parameters or browser implementation.
- Final envelope freeze or compatibility guarantee.
- Numeric maximum message and file sizes.
- A streaming file format or library.
- A command-line interface, desktop wrapper, or hosted deployment.
- A release signing or provenance provider.
- The design or selection of any original CVX cipher primitive.

These decisions require separate review and, where appropriate, additional ADRs.

## Consequences

### Positive

- Python and browser code share a clear conceptual architecture.
- Cryptographic operations are isolated behind narrow adapters.
- Format parsing, KDF work, AEAD operations, file handling, and UI concerns can be tested independently.
- The test-vector corpus becomes the common interoperability contract.
- Custom primitive research cannot accidentally become a dependency of the practical encryption path.
- The repository can grow without placing all logic in one file or duplicating format behavior.

### Trade-offs

- Layer boundaries introduce some initial structure and interface work.
- Maintaining two implementations requires disciplined shared fixtures and compatibility testing.
- A strict separation between practical encryption and research experiments may feel slower, but avoids confusing experimental work with established cryptography.
- Exact toolchain choices remain open until the dependency review and implementation setup.

## Required work

- [ ] Create the target Python and browser directory structure.
- [ ] Choose and document Python and browser toolchains under ADR-008.
- [ ] Define the shared test-vector JSON schema.
- [ ] Implement and test strict envelope codec in both languages.
- [ ] Add independent AES-GCM primitive vectors.
- [ ] Implement narrow Python and Web Crypto adapters.
- [ ] Resolve ADR-003 before password-mode implementation.
- [ ] Add shared cross-language and negative test suites.
- [ ] Add bounded file handling and staged output.
- [ ] Add CI and dependency checks.
- [ ] Keep experimental primitive research isolated from practical modules.
- [ ] Review the architecture after the first working interoperability prototype.

## References

- [ADR-002: Practical AEAD and Implementation Baseline](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md).
- [ADR-003: Password Derivation and Key Management](ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md).
- [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md).
- [ADR-006: File Handling and Streaming Design](ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md).
- [ADR-007: Cross-Language Compatibility and Test Vector Strategy](ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md).
- [ADR-008: Cryptographic Dependency and Software Supply-Chain Policy](ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md).
- [W3C Web Cryptography API](https://www.w3.org/TR/WebCryptoAPI/).
- [Python cryptography AEAD documentation](https://cryptography.io/en/stable/hazmat/primitives/aead/).

This ADR defines an intended architecture. It does not claim that the target directories, modules, tests, CI jobs, or dependency controls have already been implemented.
