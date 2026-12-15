# ADR-001: Cryptographic Direction

**Project:** CVX: Origin  
**Decision record:** ADR-001  
**Version:** 1.0  
**Date:** 2026-12-15  
**Status:** Accepted as a research and project-direction recommendation; implementation decisions remain open.

> [!WARNING]
> This record does not approve a cipher, protocol, implementation, or security claim. CVX-1 remains experimental research. Do not use any CVX prototype to protect sensitive information.

## 1. Context

CVX: Origin began with two related ambitions:

1. Explore an original cryptographic construction under the working name CVX-1.
2. Deliver a portable encryption experience with a standalone browser decryptor and a Python implementation, supporting text and files, password-derived and random-key modes, and mandatory integrity protection.

The project threat model includes passive interception, active tampering, malformed ciphertext, chosen-input scenarios, offline password guessing, nonce misuse, resource exhaustion, and cross-language divergence.

The research comparison in [STANDARDS-VS-CUSTOM.md](STANDARDS-VS-CUSTOM.md) identifies two broad paths:

- **Path A:** use established authenticated encryption for the practical encryption engine, while CVX develops the envelope, application workflow, browser/Python interoperability, tooling, and documentation.
- **Path B:** develop a custom cryptographic primitive, which would require a precise mathematical specification, extensive cryptanalysis, specialist review, and a much longer evidence-gathering process.

The project has not demonstrated that a new primitive is necessary to meet its practical goals.

## 2. Decision

**CVX adopts Path A as its recommended practical development direction. Path B remains a separate, explicitly educational research track and is not approved for protecting real data.**

This is a direction-setting decision, not an algorithm-selection decision.

The practical track should build around a well-established authenticated-encryption construction implemented by maintained cryptographic libraries. Candidate algorithms may include AES-GCM and ChaCha20-Poly1305, subject to a separate compatibility and implementation evaluation.

The custom-primitive track may continue as mathematical and cryptanalytic study. It must remain clearly separated from the practical encryption path and must not be presented as secure or production-ready.

## 3. Why this direction

- **Security evidence:** established constructions have public specifications and substantial analysis. A new primitive begins without that accumulated evidence.
- **Project goals:** text/file workflows, a portable format, local browser processing, Python support, and reliable interoperability do not inherently require a new cipher.
- **Smaller novel cryptographic surface:** using a reviewed AEAD avoids making the project depend on an unreviewed custom encryption primitive.
- **Reviewability:** standard algorithms and maintained libraries provide clearer reference behavior and test material.
- **Room for original work:** CVX can still create meaningful original work in its format, application architecture, file workflow, user experience, compatibility tooling, test vectors, and educational research.

This rationale does not mean that integrating an established AEAD automatically makes the complete CVX system secure. Key derivation, nonce management, serialization, metadata authentication, file streaming, parser limits, error handling, key lifecycle, and implementation quality remain security-critical.

## 4. Alternatives considered

### A. Established AEAD as the practical baseline

Use a standardized authenticated-encryption construction through maintained libraries. CVX would define and test the surrounding format and application behavior.

**Advantages:** a smaller novel cryptographic surface, established specifications, mature implementations, and a clearer path to cross-language testing.

**Costs and open work:** library selection, browser support, nonce rules, password KDF choice, authenticated metadata, large-file handling, and key management still require careful design and review.

### B. Custom encryption primitive as the practical engine

Design a new primitive and use it for the practical encryption product.

**Advantages:** directly explores the original-cipher ambition.

**Costs and risks:** no accumulated confidence, a large cryptanalysis burden, more complex implementation review, and no defensible basis for real-world security claims until substantial independent evidence exists.

**Decision:** not selected for practical encryption.

### C. Stop custom-primitive research entirely

Focus only on the practical product path.

**Advantages:** simpler scope and less risk of confusing experimental research with usable encryption.

**Costs:** abandons the project's educational objective of studying original cryptographic design.

**Decision:** not selected. Custom research may continue, but it stays separate and research-only.

## 5. Consequences

### Practical development

The project has recorded a provisional AEAD/API prototype baseline in [ADR-002](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md): AES-256-GCM through browser Web Crypto and Python's cryptography package.

This is not production approval. The next design work must still settle nonce lifecycle and usage limits, KDF selection, random-key management, canonical authenticated metadata, file streaming, parser limits, and cross-language tests.

Password-based mode needs a separate KDF evaluation. Argon2id remains a candidate, not an approved requirement. Browser implementation availability, dependency provenance, maintenance, resource bounds, and denial-of-service considerations must be examined before selection.

Random-key mode requires a CSPRNG and a documented key lifecycle, including storage, transfer, backup, rotation, and loss behavior.

Large-file support must not be implemented by inventing an informal chunking scheme. If streaming is required, evaluate a reviewed streaming-AEAD design and define authenticated framing, ordering, truncation detection, and resource limits.

### Research track

Any custom primitive proposal must include a precise mathematical definition, stated security goals and assumptions, relevant attack analysis, falsification criteria, and a plan for qualified independent review. Passing round-trip tests, statistical tests, or benchmarks is not proof of security.

### Project communication

Documentation and user interfaces must distinguish the practical standards-based path from the experimental custom-research track. No CVX component may be described as secure, unbreakable, military-grade, or production-ready without appropriate evidence and review.

## 6. Decisions deliberately not made

This ADR does **not** select or freeze:

- AES-GCM versus ChaCha20-Poly1305.
- A specific Python or browser cryptographic library.
- Argon2id or any other password KDF.
- KDF parameters, password encoding, or normalization.
- Nonce generation policy or nonce sizes.
- A random-key representation or key-management format.
- A large-file or streaming-AEAD construction.
- The binary envelope layout, associated-data fields, or canonical encoding.
- A custom cipher family, round structure, key schedule, or CVX-1 primitive.
- Any production security level or release approval.

Each decision requires its own documented evaluation and, where appropriate, a separate decision record.

## 7. Required next steps

- [ ] Evaluate browser and Python support for candidate AEAD algorithms and maintained libraries.
- [ ] Compare candidate implementations, maintenance, provenance, and test-vector support.
- [ ] Evaluate a password KDF for both platforms, including resource limits and dependency review.
- [ ] Define random-key lifecycle requirements.
- [ ] Determine whether large-file streaming is a required first-release capability.
- [ ] Draft a format design that authenticates all security-relevant metadata.
- [ ] Define parser limits and uniform failure behavior.
- [ ] Build independent cross-language test vectors only after the algorithm profile is specified.
- [ ] Obtain external security review before any real-world security claim.

## 8. Review and amendment

Revisit this ADR if platform constraints invalidate the practical direction, a concrete requirement cannot be met with established constructions, or new evidence materially changes the trade-off.

A proposal to use a custom primitive for practical encryption must explain why established constructions are insufficient and must undergo a separate, explicit review. Convenience or novelty alone is not sufficient justification.

## 9. Related documents

- [ADR-002: Practical AEAD and Implementation Baseline](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md)
- [Standards vs custom cryptography evaluation](STANDARDS-VS-CUSTOM.md)
- [CVX-1 threat model](THREAT-MODEL.md)
- [CVX-1 technical specification](CVX-1-SPEC.md)
- [Message format proposal](FORMAT.md)
- [Cryptographic research foundation](RESEARCH-FOUNDATION.md)
- [Construction-family comparison](CONSTRUCTION-COMPARISON.md)
- [Development roadmap](ROADMAP.md)
