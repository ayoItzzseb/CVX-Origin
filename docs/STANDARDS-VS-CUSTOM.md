# Standards-Based vs Custom Cryptography Evaluation

**Project:** CVX: Origin  
**Document version:** 0.1.0  
**Status:** Research evaluation, no algorithm selected  
**Last updated:** 2026-12-15

> [!WARNING]
> This document is a research comparison, not a cryptographic design or security approval. CVX-1 remains experimental and has no established security level. Do not use CVX prototypes to protect sensitive information.

## 1. Executive summary

CVX has two broad paths:

- **Path A: standards-based cryptography.** Use established authenticated-encryption and key-derivation components, while developing an original portable envelope, file workflow, browser experience, Python reference tooling, and interoperability tests.
- **Path B: custom encryption primitive.** Research and define a new primitive, then build a complete system around it and seek substantial independent cryptanalysis.

The current evidence strongly favors Path A as the responsible baseline for any practical encryption tool. Path B remains a possible academic research track, but it carries a much larger and long-lasting security burden. This is a research recommendation, not a final algorithm selection.

**Important distinction:** an original file format or application protocol built from reviewed cryptographic components can be a meaningful engineering project. Inventing a new cipher is not required for originality.

## 2. CVX requirements

The existing threat model establishes the following goals:

- Protect both text and arbitrary file contents.
- Support password-derived and randomly generated keys.
- Require integrity/authenticity verification.
- Reject modified, truncated, malformed, or unsupported messages.
- Avoid releasing plaintext before authentication succeeds.
- Keep Python and browser implementations byte-for-byte compatible.
- Bound untrusted input sizes and KDF parameters.
- Document metadata exposure, key management, and operational limits.

These requirements describe a complete encryption system. They do not imply that CVX needs a new primitive.

## 3. Path A: established authenticated encryption

### 3.1 Concept

Use a reviewed authenticated-encryption-with-associated-data (AEAD) algorithm for confidentiality and integrity. AEAD provides a single interface for encryption and authenticated decryption, including optional associated data that is authenticated but not encrypted.

This avoids designing a new combination of encryption and authentication. The CVX project would still need to specify key derivation, nonce handling, envelope encoding, file framing, limits, and error behavior.

### 3.2 Candidate standards to study

These are research candidates, not final selections:

| Candidate | Relevant standard | Research notes |
|---|---|---|
| AES-GCM | NIST SP 800-38D; RFC 5116 | Widely standardized AEAD. Nonce discipline is critical. Browser Web Crypto defines AES-GCM operations. |
| ChaCha20-Poly1305 | RFC 8439 | Standardized AEAD construction with explicit nonce requirements. Browser-native Web Crypto support must not be assumed. |

The choice should be based on the supported platforms, maintained library quality, nonce strategy, file workflow, and independent guidance. Do not implement either primitive from scratch.

### 3.3 Advantages

- The core cryptographic algorithm has extensive public analysis and standardization history.
- AEAD combines confidentiality and integrity under a defined interface.
- The project can focus on the parts that actually need CVX-specific design: format, metadata, file handling, compatibility, and user experience.
- A standard algorithm identifier makes future interoperability and independent testing easier.
- The project can retain a clear separation between experimental research and practical protection.

### 3.4 Remaining responsibilities

Using an established AEAD does not make the entire application automatically secure. CVX must still correctly handle:

- Nonce uniqueness requirements for each key.
- Password-to-byte conversion and password KDF parameters.
- Key generation, storage, backup, transfer, and loss.
- Authenticated metadata and canonical serialization.
- Large-file processing and authenticated chunk boundaries, if streaming is required.
- Parser limits and denial-of-service resistance.
- Browser dependency integrity and local-only processing.
- Cross-language test vectors and negative tests.

## 4. Password-based and random-key modes

### 4.1 Password-based mode

A password is not a uniformly random encryption key. A reviewed password-based KDF is required.

Argon2id is a candidate documented by RFC 9106. That RFC describes profiles for different resource environments, but CVX must not copy a parameter set blindly. The final choice needs benchmarking on supported devices, conservative bounds on untrusted parameters, and review of the browser implementation path.

A browser implementation must not assume Argon2id is natively available through Web Crypto. If a WebAssembly or JavaScript implementation is considered, its provenance, maintenance, audit status, build process, and dependency delivery become part of the security review. A weak or compromised dependency can undermine an otherwise sound design.

PBKDF2 is exposed by the Web Crypto API, but availability alone does not make it the preferred choice. Any KDF choice must be based on current expert guidance and the complete deployment constraints.

### 4.2 Random-key mode

Random-key mode should use the platform's cryptographically secure random-number generator and a reviewed AEAD key size. CVX must clearly explain how the key is stored, transferred, backed up, and recovered. Losing a random key generally means losing access to the data.

A custom cipher does not improve key storage or solve key distribution.

## 5. Browser and Python compatibility

### 5.1 Browser considerations

The Web Cryptography API specifies AES-GCM operations. This is a useful compatibility advantage for a browser-first tool, but it does not solve all application requirements.

The browser design must consider:
- Secure-context requirements and supported browser behavior.
- Key import/export and non-extractable key handling where appropriate.
- Memory use for large files.
- Clear handling of authentication failure.
- Whether any third-party code or network request could access passwords or plaintext.
- KDF availability and the provenance of any additional implementation.

The browser tool should process data locally by design and should be tested to verify that secrets are not transmitted.

### 5.2 Python considerations

The Python implementation should use a maintained cryptographic library with a documented AEAD interface. It should not implement AES, GCM, ChaCha20, Poly1305, or a password KDF manually.

Python and browser implementations must share exact test vectors for keys, salts, nonces, associated data, ciphertext, tags, parsing, and failure cases.

### 5.3 Large files

A simple one-shot AEAD call may require substantial memory for large files, especially in browser environments. Splitting a file into chunks introduces additional protocol requirements: each chunk needs authenticated context, ordering and truncation must be detected, and chunk boundaries must be unambiguous.

CVX must not invent a streaming construction casually. If streaming encryption is a requirement, evaluate a maintained, reviewed streaming-AEAD design and its availability across both runtimes before specifying a custom chunk format.

## 6. Path B: custom encryption primitive

### 6.1 Concept

CVX could continue researching an original primitive and build an encryption system around it. This would require a precise mathematical definition, a security model, extensive cryptanalysis, independent implementations, and external review.

A custom primitive does not eliminate the need for standard supporting components. Password derivation, randomness, key separation, serialization, and implementation safety still need established methods and careful specification.

### 6.2 Potential research value

- It offers a genuine academic design question.
- It provides an opportunity to study cryptographic construction and cryptanalysis in depth.
- The project can publish hypotheses, reproducible experiments, and analysis without claiming practical security.

### 6.3 Costs and risks

- A new primitive begins with no inherited confidence from established analysis.
- Passing avalanche tests, statistical tests, benchmarks, or round-trip tests does not demonstrate security.
- Novel designs can contain subtle weaknesses that are difficult to identify without specialist expertise.
- A design change can invalidate earlier analysis and test evidence.
- Independent cryptanalysis may be difficult to obtain and cannot be replaced by self-review.
- A custom primitive may delay practical functionality without providing a measurable user benefit.

### 6.4 Safe boundary

If CVX continues this path, it should remain a separate experimental research track. It must not be presented as a practical alternative to established encryption, and it must not protect real user data.

## 7. Direct comparison

| Criterion | Path A: established AEAD | Path B: custom primitive |
|---|---|---|
| Core algorithm confidence | Uses established, publicly analyzed algorithms | Starts without established confidence |
| Integrity | Built into the AEAD interface | Must be separately and correctly designed unless the primitive is part of a complete AEAD construction |
| Research burden | Focuses on correct integration and protocol design | Requires primitive design, cryptanalysis, integration, and review |
| Browser compatibility | AES-GCM is specified by Web Crypto; other options need platform review | Requires a new implementation and review in each runtime |
| Python compatibility | Maintained library interfaces are available | Requires independent implementation and validation |
| Large-file support | Requires a reviewed streaming design or carefully bounded approach | Requires additional custom protocol design and analysis |
| Originality | Format, tooling, UX, file workflow, interoperability, and research can be original | Primitive itself is original |
| Practical readiness | More realistic after careful integration and review | Not realistic without extensive independent analysis |
| Main risk | Integration, configuration, nonce, KDF, parser, and key-management mistakes | All integration risks plus unknown primitive weaknesses |

This is a qualitative project comparison, not a mathematical security ranking.

## 8. What would be original about CVX under Path A?

A standards-based design can still make substantial contributions:

1. **CVX envelope:** a canonical, versioned, portable format with strict parser behavior.
2. **Cross-language reference:** matching Python and browser implementations.
3. **File workflow:** clear support for text and files, with a reviewed approach to large-file processing.
4. **Key modes:** a well-documented password mode and random-key mode.
5. **Interoperability suite:** public test vectors, malformed-input tests, and compatibility checks.
6. **Local-first browser tool:** transparent processing and verifiable absence of secret transmission.
7. **Research transparency:** public decisions, threat model, design rationale, and security limitations.

The original contribution would be the complete, carefully engineered system around standard cryptography, rather than a new low-level cipher.

## 9. Evaluation against the current threat model

| Threat-model requirement | Path A | Path B |
|---|---|---|
| Passive interception | Can rely on a reviewed AEAD's stated security properties when used correctly | Depends on the new primitive and its analysis |
| Active ciphertext modification | AEAD authentication rejects tampering when correctly integrated | Requires a sound authenticated-encryption construction and analysis |
| Chosen-plaintext attacks | Evaluated under the selected AEAD's security model and correct use conditions | Requires substantial analysis of the new design |
| Chosen-ciphertext attacks | AEAD interface provides a defined authenticated-decryption failure model | Requires careful construction and independent analysis |
| Offline password guessing | Still requires a reviewed KDF and realistic password guidance | Same requirement; a new cipher does not prevent guessing |
| Nonce misuse | Must follow the chosen AEAD's exact rules | Must define and analyze new rules |
| Malformed input and resource exhaustion | Primarily parser, KDF-bound, and application concerns | Same concerns, plus custom primitive implementation |
| Cross-language divergence | Test established library behavior and shared format | Test all custom transformations and shared format |

Path A reduces the amount of novel cryptographic behavior CVX must ask reviewers to trust. It does not remove the need for a security review of the complete application.

## 10. Recommendation

**Recommended research direction: Path A as the practical baseline. Keep Path B as an isolated educational research track, not as the encryption engine for real data.**

Reasons:
- CVX's stated user goals do not require a new primitive.
- The most distinctive project work can happen in the format, tooling, file workflow, and interoperability.
- A reviewed AEAD reduces the number of unproven cryptographic components.
- Browser and Python implementations become easier to compare against published standards and test vectors.
- The custom-primitive question can remain open without blocking useful engineering work.

This recommendation does not select AES-GCM, ChaCha20-Poly1305, Argon2id parameters, a streaming format, or a final CVX envelope. Those decisions need separate compatibility, implementation, and security review.

## 11. Proposed decision gates

Before any practical prototype:

- [ ] Decide whether CVX's practical product path will use established AEAD.
- [ ] Select candidate AEAD options based on supported browser and Python environments.
- [ ] Research a reviewed large-file or streaming approach if large files are in scope.
- [ ] Select a password KDF only after checking browser availability, library provenance, resource limits, and current guidance.
- [ ] Define random-key lifecycle and user-facing recovery expectations.
- [ ] Specify exactly which envelope fields become associated authenticated data.
- [ ] Define parser limits, canonical encoding, and failure behavior.
- [ ] Publish cross-language test vectors from independent sources.
- [ ] Review the complete design before calling it suitable for real use.

Before any custom primitive proposal:

- [ ] Explain why established primitives cannot meet a specific requirement.
- [ ] Define a precise security model and mathematical construction.
- [ ] Identify applicable cryptanalysis and falsification criteria.
- [ ] Obtain qualified independent review.
- [ ] Keep all prototypes clearly marked research-only.

## 12. Current decision record

| Decision | Status |
|---|---|
| Mandatory integrity/authenticity | Project requirement |
| Text and file support | Project goal |
| Password-derived and random-key modes | Project goal |
| Established AEAD as practical baseline | Recommended, not yet approved |
| Custom primitive | Unselected; research-only possibility |
| AES-GCM | Candidate for evaluation |
| ChaCha20-Poly1305 | Candidate for evaluation |
| Argon2id | Candidate KDF; parameters and browser implementation unresolved |
| Large-file streaming design | Unresolved |
| Final envelope and associated-data layout | Unresolved |
| Production security approval | Not granted |

## 13. References

These primary standards and specifications are starting points for evaluation, not endorsements of CVX-1.

1. **RFC 5116, An Interface and Algorithms for Authenticated Encryption.** Defines the AEAD interface, associated data, authenticated-decryption failure behavior, and nonce-use guidance.  
   https://www.rfc-editor.org/rfc/rfc5116.html

2. **NIST SP 800-38D, Recommendation for Block Cipher Modes of Operation: GCM and GMAC.** Specifies GCM and GMAC. NIST has announced that this publication is being revised, so the project should check for updates before freezing a profile.  
   https://csrc.nist.gov/pubs/sp/800/38/d/final

3. **RFC 8439, ChaCha20 and Poly1305 for IETF Protocols.** Specifies the ChaCha20-Poly1305 AEAD construction and its nonce requirements.  
   https://www.rfc-editor.org/rfc/rfc8439.html

4. **RFC 9106, Argon2 Memory-Hard Function.** Defines Argon2 and documents Argon2id profiles and implementation guidance.  
   https://www.rfc-editor.org/rfc/rfc9106.html

5. **W3C Web Cryptography API.** Specifies browser cryptographic operations including AES-GCM, PBKDF2, and HKDF.  
   https://www.w3.org/TR/WebCryptoAPI/

6. **NIST Cryptographic Standards and Guidelines.**  
   https://csrc.nist.gov/projects/cryptographic-standards-and-guidelines

## 14. Change policy

This document records a research recommendation, not a frozen architecture. Any approved algorithm, KDF profile, streaming construction, or envelope layout must be documented in the technical specification and format proposal with exact versions, parameters, rationale, test vectors, and review status.
