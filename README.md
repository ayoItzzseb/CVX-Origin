<div align="center">

# CVX: Origin

### Researching an original cryptographic construction

**CVX-1 · Experimental specification · Version 0.1.0**

[![CVX Cryptographic Tests](https://github.com/ayoItzzseb/CVX-Origin/actions/workflows/crypto-tests.yml/badge.svg)](https://github.com/ayoItzzseb/CVX-Origin/actions/workflows/crypto-tests.yml)

[![Status](https://img.shields.io/badge/status-research--only-orange)](#security-status)
[![Specification](https://img.shields.io/badge/specification-0.1.0-purple)](docs/CVX-1-SPEC.md)
[![Platform](https://img.shields.io/badge/implementations-Python%20%7C%20Browser-blue)](#planned-implementations)

CVX: Origin is an open research project exploring the design of an original encryption construction and a portable message format, with planned Python and browser implementations.

</div>

> [!WARNING]
> **CVX-1 is experimental research, not a secure encryption product.** No original cipher has been finalized, independently analyzed, or demonstrated secure. Do not use CVX-1 or any prototype derived from this repository to protect passwords, personal information, confidential files, or other sensitive data. Use established, independently reviewed cryptography for real security needs.

---

## Overview

The purpose of CVX: Origin is to investigate whether a new cryptographic construction can be specified, implemented consistently, tested rigorously, and reviewed publicly.

This repository is the research home for:

- The evolving CVX-1 technical specification.
- Research notes and design decisions.
- A portable, versioned ciphertext envelope.
- A Python reference implementation (planned).
- A standalone browser implementation and decryptor (planned).
- Reproducible test vectors and cross-language compatibility tests.
- Security analysis and independent review.

**Originality is the research goal. Demonstrable security is a release requirement.**

A new name, complex-looking transformations, successful self-tests, or an ability to decrypt one's own output are not evidence of cryptographic security.

## Project status

<details>
<summary><strong>Current status: specification and research foundation</strong></summary>

| Area | Status |
|---|---|
| Project scope and goals | Defined |
| Initial architecture proposal | Draft |
| Threat model | Draft 0.1.0 |
| Cryptographic research foundation | Draft 0.1.0 |
| Construction-family comparison | Draft 0.1.0 |
| Standards vs custom cryptography evaluation | Draft 0.1.0 |
| Cryptographic direction ADR-001 | Accepted as a research-direction recommendation |
| AEAD/API baseline ADR-002 | Accepted provisionally for prototype planning |
| Password KDF/key-management ADR-003 | Accepted; fixed Argon2id profile defined by ADR-013; implementation remains blocked |
| Nonce lifecycle ADR-004 | Accepted conservative prototype direction; implementation remains open |
| Message envelope ADR-005 | Accepted draft binary and text envelope direction; validation remains open |
| File handling ADR-006 | Accepted research direction; bounded single-shot prototype first, streaming deferred |
| Cross-language test strategy ADR-007 | Accepted strategy; initial Python primitive and envelope tests run in CI; browser parity pending |
| Test-vector schema and validation ADR-010 | Accepted; schema and initial AES-GCM fixtures published |
| Automated test infrastructure ADR-011 | Python validator, primitive, envelope and transport tests added; GitHub Actions passing |
| Dependency and supply-chain policy ADR-008 | Accepted policy; dependency inventory, automation, and release controls pending |
| Implementation architecture ADR-009 | Accepted architecture direction; code layout, toolchains, and implementation pending |
| CVX-1 specification | Draft 0.1.0 |
| Binary message format | Proposed, not frozen |
| Original cipher construction | Not designed or selected |
| Practical AEAD algorithm and library | AES-256-GCM provisionally selected; implementation review pending |
| Python implementation | Partial format codec only; encryption application not started |
| Browser implementation | Isolated Argon2id Worker prototype added; dependency admission and browser KAT remain blocked |
| Shared test-vector schema | Added (Draft 2020-12) |
| AES-GCM primitive fixtures | Initial valid and invalid AES-256-GCM cases added |
| Python vector validation | Added; schema, provenance, hex, and unique-ID checks |
| Automated CI | Python primitive, envelope, and transport tests run in GitHub Actions; see [workflow](https://github.com/ayoItzzseb/CVX-Origin/actions/workflows/crypto-tests.yml) |
| CVX envelope parser/serializer vectors | Initial Python structural and transport suite added; independent review and browser parity pending |
| Argon2id KDF profile ADR-013 | Fixed RFC 9106 research profile defined; Python adapter tested; browser candidate evaluation in ADR-015; password mode disabled |
| Independent cryptanalysis | Not started |
| Production security approval | Not granted |

</details>

## Design principles

1. **Security before novelty.** A design must earn confidence through analysis, not marketing.
2. **Open specification.** The format, assumptions, limitations, and design changes should be documented.
3. **Reproducibility.** Independent implementations must agree on test vectors and message interpretation.
4. **Compatibility.** Python and browser implementations should exchange the same message format.
5. **Safe defaults.** Experimental functionality must be clearly separated from established encryption.
6. **No unsupported claims.** The project will not claim that CVX is unbreakable, military-grade, or secure without evidence.

## Architecture under investigation

The current direction recommends established authenticated encryption for the practical encryption path, while keeping custom-primitive work in a separate educational research track.

ADR-002 provisionally recommends AES-256-GCM as the first browser/Python prototype baseline, using the browser Web Crypto API and Python's cryptography package. The proposed profile uses a 256-bit key, 96-bit nonce, 128-bit authentication tag, and authenticated envelope metadata. ADR-003 and ADR-013 define Argon2id as the password-KDF direction and fix the initial research profile; browser dependency admission, benchmarking, and cross-language validation are still required. PBKDF2 is not an automatic fallback. Random-key mode is planned around a CSPRNG-generated 32-byte key with user-managed custody. The fixed Argon2id research profile is defined in ADR-013 (64 MiB, 3 passes, 4 lanes, 16-byte salt, 32-byte output). Python adapter tests pass. ADR-015 selects hash-wasm for a controlled browser prototype only. ADR-016 adds the isolated Worker prototype. ADR-017 adds a locked hash-wasm 4.13.0 development-only harness and a JavaScript test of the shared Argon2id vector. Browser Worker execution, full embedded-source licensing review, cross-language browser tests, and benchmarking remain pending. Password mode is not enabled. Key backup/transfer workflow, large-file streaming, and envelope validation also remain open. ADR-004 records a conservative prototype direction: fresh 96-bit CSPRNG nonces and one encryption operation per generated key, with a fresh key for every encrypted object.

ADR-006 records the initial file-handling direction: bounded single-shot AES-256-GCM file operations only, with the maximum size set after browser/Python memory testing. CVX will not invent its own chunked AES-GCM format. A future streaming mode requires a separately reviewed Streaming AEAD construction and compatible, maintained implementations. Decryption output must be staged and published only after the complete operation succeeds. These are research decisions, not production security approval.

See [ADR-001: Cryptographic Direction](docs/ADR-001-CRYPTOGRAPHIC-DIRECTION.md), [ADR-002: Practical AEAD and Implementation Baseline](docs/ADR-002-AEAD-IMPLEMENTATION-BASELINE.md), [ADR-006: File Handling and Streaming Design](docs/ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md), [ADR-007: Cross-Language Compatibility and Test Vector Strategy](docs/ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md), [ADR-008: Cryptographic Dependency and Supply-Chain Policy](docs/ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md), [ADR-009: Implementation Architecture and Repository Structure](docs/ADR-009-IMPLEMENTATION-ARCHITECTURE-AND-REPOSITORY-STRUCTURE.md),  [ADR-010: Test Vector Schema and Validation Framework](docs/ADR-010-TEST-VECTOR-SCHEMA-AND-VALIDATION-FRAMEWORK.md), [ADR-011: Automated Test Infrastructure](docs/ADR-011-AUTOMATED-TEST-INFRASTRUCTURE.md), [ADR-012: Strict Envelope Parser and Serialization Tests](docs/ADR-012-STRICT-ENVELOPE-PARSER-AND-SERIALIZATION-TESTS.md), and [ADR-013: Argon2id Password KDF Profile](docs/ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md), [ADR-014: Python Argon2id Adapter](docs/ADR-014-PYTHON-ARGON2ID-ADAPTER.md), and [ADR-015: Browser Argon2id Candidate Evaluation](docs/ADR-015-BROWSER-ARGON2ID-CANDIDATE-EVALUATION.md) for the recorded decisions.

The proposed system separates independently testable components:

- **Password handling:** define password encoding and input limits.
- **Key derivation:** evaluate a reviewed password-based KDF and parameter policy.
- **Practical encryption:** evaluate established AEAD implementations.
- **Experimental core:** research an original construction separately; it is not approved for real-data protection.
- **Serialization:** define a versioned, unambiguous message envelope.
- **File handling:** preserve raw bytes, enforce measured size limits, and stage outputs until authentication succeeds.
- **Implementations:** keep the Python and JavaScript implementations behaviorally consistent.
- **Compatibility testing:** verify primitive APIs, envelope bytes, transport encoding, and failure cases with independent known-answer vectors.
- **Supply-chain controls:** review dependencies, pin resolved versions and integrity data, monitor vulnerabilities, and record build provenance before distribution.
- **Implementation architecture:** isolate the envelope codec, validation, key management, AEAD adapters, file handling, UI, and research-only experiments into independently testable components.

## Message format concept

The proposed version 1 text form is `cvx1:` followed by unpadded Base64url encoding of the binary envelope. The binary layout, identifiers, lengths, and authenticated metadata are documented in [ADR-005](docs/ADR-005-MESSAGE-ENVELOPE-FORMAT.md) and [the format proposal](docs/FORMAT.md). File-handling constraints are documented separately in [ADR-006](docs/ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md).

Base64url is a transport encoding, not encryption.

## Planned implementations

### Python reference implementation

The Python implementation will serve as an auditable reference for parsing, serialization, test vectors, and (once a candidate construction exists) encryption and decryption behavior.

### Standalone browser tool

The planned browser tool will let people inspect and decrypt compatible CVX messages without installing CipherVault. The design goal is local processing: plaintext and passwords should remain in the browser and should not be sent to a server.

Neither implementation should expose experimental CVX as suitable for protecting sensitive information.

## Roadmap

The roadmap is research-gated. Later phases depend on evidence from earlier phases, not just completion of code.

| Phase | Goal | Status |
|---|---|---|
| 1. Foundation | Repository, scope, specification, threat-model outline | In progress |
| 2. Research | Study candidate constructions, assumptions, and known attacks | In progress |
| 3. Candidate evaluation | Compare designs and obtain specialist feedback | Planned |
| 4. Python prototype | Build a reference harness and serialization tests | Planned |
| 5. Browser prototype | Build a compatible local browser implementation | Planned |
| 6. Compatibility | Publish cross-language test vectors and parser tests | Planned |
| 7. Security review | Independent cryptanalysis and implementation review | Planned |
| 8. Integration | Optional experimental integration with CipherVault | Planned |
| 9. Release decision | Decide whether evidence supports a stable release | Not scheduled |

### Release milestones

- **0.1.x — Foundation:** scope, terminology, threat model, format proposal, and research notes.
- **0.2.x — Candidate research:** documented candidate designs and analysis.
- **0.3.x — Prototype:** non-production reference harness and test vectors.
- **0.4.x — Compatibility:** Python/browser interoperability.
- **0.5.x — Review:** external analysis and remediation.
- **1.0.0 — Release consideration:** only if a candidate has a defensible security argument, independent review, stable specification, and implementation evidence. A 1.0 release is not guaranteed.

## Repository structure

    CVX-Origin/
    ├── .github/
    │   └── ISSUE_TEMPLATE/
    │       ├── bug_report.md
    │       └── research_proposal.md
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
    ├── python/                 # Planned Python package and tests
    ├── browser/                # Planned browser application and tests
    ├── .github/workflows/       # Automated validation and test workflows
    ├── scripts/                 # Shared corpus validation tools
    ├── python/src/cvx_origin/  # Initial strict envelope and transport codec
    ├── tests/                   # Python primitive and envelope-vector tests
    ├── requirements-dev.txt     # Pinned direct test dependencies
    ├── test-vectors/
    │   ├── schema/
    │   ├── primitive/aes-gcm/  # Initial upstream AES-256-GCM fixtures
    │   ├── envelope/
    │   ├── transport/
    │   ├── negative/
    │   └── application/
    ├── research/               # Planned research-only notes and experiments
    ├── CONTRIBUTING.md
    ├── LICENSE
    ├── CODE_OF_CONDUCT.md
    ├── README.md
    └── .gitignore

## Getting involved

At this early stage, the most useful contributions are:

- Reviewing terminology and specification clarity.
- Identifying missing threat-model assumptions.
- Finding ambiguity in the proposed message format.
- Suggesting relevant academic papers and established cryptographic references.
- Reviewing test strategy and cross-language requirements.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Design proposals should explain assumptions, expected security properties, known limitations, and how the proposal could be falsified or attacked.

## Security status

CVX-1 has **no established security level**. It has not been selected as a complete cipher, formally analyzed, independently cryptanalyzed, or approved for production use.

Do not submit real secrets, credentials, private keys, or sensitive personal data to experimental builds. Do not rely on CVX to secure communications.

For established protection today, use a well-reviewed standard implementation such as AES-GCM or another appropriate authenticated-encryption scheme, with a properly designed key-management process.

See [SECURITY.md](docs/SECURITY.md) for the project's security policy and reporting guidance.

## Documentation

- [ADR-001: Cryptographic Direction](docs/ADR-001-CRYPTOGRAPHIC-DIRECTION.md)
- [ADR-002: Practical AEAD and Implementation Baseline](docs/ADR-002-AEAD-IMPLEMENTATION-BASELINE.md)
- [ADR-003: Password Derivation and Key Management](docs/ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md)
- [ADR-004: Nonce Lifecycle and Per-Key Usage](docs/ADR-004-NONCE-LIFECYCLE.md)
- [ADR-005: CVX Message Envelope Format](docs/ADR-005-MESSAGE-ENVELOPE-FORMAT.md)
- [ADR-006: File Handling and Streaming Design](docs/ADR-006-FILE-HANDLING-AND-STREAMING-DESIGN.md)
- [ADR-007: Cross-Language Compatibility and Test Vector Strategy](docs/ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md)
- [ADR-008: Cryptographic Dependency and Supply-Chain Policy](docs/ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md)
- [ADR-009: Implementation Architecture and Repository Structure](docs/ADR-009-IMPLEMENTATION-ARCHITECTURE-AND-REPOSITORY-STRUCTURE.md)
- [ADR-010: Test Vector Schema and Validation Framework](docs/ADR-010-TEST-VECTOR-SCHEMA-AND-VALIDATION-FRAMEWORK.md)
- [ADR-011: Automated Test Infrastructure](docs/ADR-011-AUTOMATED-TEST-INFRASTRUCTURE.md)
- [ADR-012: Strict Envelope Parser and Serialization Tests](docs/ADR-012-STRICT-ENVELOPE-PARSER-AND-SERIALIZATION-TESTS.md)
- [ADR-013: Argon2id Password KDF Profile](docs/ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md)
- [Shared test-vector corpus](test-vectors/README.md)
- [Automated test workflow](.github/workflows/crypto-tests.yml)
- [CVX-1 technical specification](docs/CVX-1-SPEC.md)
- [Message format proposal](docs/FORMAT.md)
- [Development roadmap](docs/ROADMAP.md)
- [Security policy](docs/SECURITY.md)
- [CVX-1 threat model](docs/THREAT-MODEL.md)
- [Cryptographic research foundation](docs/RESEARCH-FOUNDATION.md)
- [Construction-family comparison](docs/CONSTRUCTION-COMPARISON.md)
- [Standards vs custom cryptography evaluation](docs/STANDARDS-VS-CUSTOM.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Code of conduct](CODE_OF_CONDUCT.md)

## License

CVX: Origin is released under the **Apache License 2.0**. You may use, modify, and distribute the project in accordance with its terms. The license includes an express patent license from contributors, subject to its conditions.

See the [LICENSE](LICENSE) file for the complete license text.

---

<div align="center">

**CVX: Origin**  
*An open research effort by CipherVault.*

</div>


### Argon2id research adapter

The Python-only fixed-profile Argon2id adapter is available for testing under `python/src/cvx_origin/kdf.py`. It follows ADR-013's fixed parameters, validates password UTF-8 input and salt length, checks backend capability, and refuses concurrent derivations in-process. Password-mode envelope parsing and application support remain disabled pending browser parity, dependency review, benchmarking, and independent validation. See [ADR-013](docs/ADR-013-ARGON2ID-PASSWORD-KDF-PROFILE.md) and [ADR-014](docs/ADR-014-PYTHON-ARGON2ID-ADAPTER.md).

The fixed-profile Argon2id vector and Python adapter tests pass in [GitHub Actions run #83](https://github.com/ayoItzzseb/CVX-Origin/actions/runs/49475402087). This verifies only the tested Python implementation and fixture; it does not enable password mode or establish cryptographic security.


ADR-015 records hash-wasm as the preferred candidate for a controlled browser Argon2id prototype only. It is not yet an approved runtime dependency; package provenance, embedded-source licensing, browser Worker behavior, memory handling, shared vectors, and performance tests remain required.


The isolated browser KDF prototype is in [browser-research](browser-research/README.md), documented by [ADR-016](docs/ADR-016-BROWSER-ARGON2ID-WORKER-PROTOTYPE.md). Its input-validation tests run in CI. The hash-wasm dependency is not installed or approved, and the Worker has not yet been executed against the shared Argon2id vector.


The isolated [browser research harness](browser-research/README.md) now pins hash-wasm 4.13.0 with an integrity-bearing npm lockfile and runs the shared ADR-013 Argon2id known-answer vector in JavaScript. This dependency is development-only and is not included in the CVX application. See [ADR-017](docs/ADR-017-LOCKED-JAVASCRIPT-ARGON2ID-COMPATIBILITY-HARNESS.md) and [third-party notices](browser-research/THIRD-PARTY-NOTICES.md). The JavaScript known-answer test does not yet execute the browser Worker.


The browser research harness now includes a real headless Chromium module-Worker smoke test. CI serves the repository locally, loads the pinned hash-wasm ESM build inside the Worker, and checks the browser-derived key against the shared ADR-013 vector. This is still isolated research tooling, not password-mode activation.
