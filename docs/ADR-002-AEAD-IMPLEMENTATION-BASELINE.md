# ADR-002: Practical AEAD and Implementation Baseline

**Project:** CVX: Origin  
**Decision record:** ADR-002  
**Version:** 1.0  
**Date:** 2026-12-15  
**Status:** Accepted as a provisional implementation-direction decision; not a production security approval.

> [!WARNING]
> CVX remains an experimental project. This record selects a direction for future prototypes, not a finished secure product. Do not use CVX prototypes to protect sensitive information.

## 1. Context

ADR-001 recommends established authenticated encryption for CVX's practical path and keeps original-primitive work in a separate educational research track.

CVX needs one interoperable authenticated-encryption baseline for:
- A standalone browser implementation.
- A Python reference implementation.
- Text and file workflows.
- Password-derived and randomly generated key modes.
- Mandatory authentication of ciphertext and security-relevant metadata.

The choice should minimize custom cryptographic code, use documented APIs, and allow both implementations to produce and consume the same byte-level format.

## 2. Candidates evaluated

### AES-GCM

AES-GCM is an authenticated-encryption mode standardized by NIST. The browser Web Crypto API defines AES-GCM encryption and decryption, including authenticated additional data (AAD). The Python cryptography package provides an AESGCM API.

**Strengths for CVX**
- Directly available in the standardized browser Web Crypto API.
- Mature Python support through a maintained cryptographic package.
- Provides confidentiality and integrity in one AEAD operation.
- Supports AAD, allowing unencrypted envelope metadata to be authenticated.
- Common 96-bit IV/nonce use is documented by the relevant standards and library guidance.

**Responsibilities and constraints**
- A nonce must never be reused with the same key.
- CVX must define a key/nonce lifecycle and enforce safe limits.
- AAD must be serialized canonically and identically in both languages.
- Authentication failure must prevent plaintext release.
- Large-file handling needs a separate design; one-shot APIs and memory use may constrain practical file sizes.

### ChaCha20-Poly1305

ChaCha20-Poly1305 is an established AEAD construction specified by RFC 8439. Python's cryptography package provides a ChaCha20Poly1305 API.

**Strengths for CVX**
- Provides authenticated encryption and AAD.
- Has a well-defined 256-bit key and 96-bit nonce interface in the IETF construction.
- Is a useful alternative candidate for environments where AES performance characteristics are less favorable.

**Constraints for CVX**
- It is not part of the baseline algorithm set defined by the Web Cryptography API specification used for broad browser interoperability.
- Browser support therefore cannot be assumed from Python support or from a particular server-side JavaScript runtime.
- Adding a browser-side third-party implementation would increase dependency, provenance, maintenance, and review obligations.

ChaCha20-Poly1305 remains a possible later optional suite if browser support and dependency policy justify it. It is not selected as the initial cross-browser baseline.

## 3. Decision

**CVX adopts AES-256-GCM as the provisional practical AEAD baseline for the first interoperable prototype.**

The intended API pairing is:

- **Browser:** standardized Web Crypto API SubtleCrypto AES-GCM.
- **Python:** the AESGCM high-level AEAD API from the maintained cryptography package.

The provisional profile to evaluate is:
- Key size: 256 bits.
- Nonce/IV size: 96 bits.
- Authentication tag: 128 bits.
- AAD: canonical serialized security-relevant envelope metadata.
- Authentication failure: fail closed; do not release plaintext.

These are a prototype profile recommendation, not a frozen wire-format specification or production approval. Before implementation, the project must confirm exact API behavior, serialization, input bounds, nonce lifecycle, and cross-language test vectors.

## 4. Why AES-256-GCM is the initial baseline

The deciding factor is not that AES-GCM is universally faster or stronger than every alternative. It is that the browser platform provides a standard API for it, and Python has a mature high-level AEAD API. This gives CVX a smaller and easier-to-review implementation surface than introducing a separate browser cryptography dependency.

Using one baseline also reduces the chance that browser and Python implementations diverge in algorithm behavior. It makes interoperability testing more straightforward while keeping the cryptographic primitive itself standardized.

The choice of a 256-bit key is a consistent project profile choice, not a claim that AES-256 is always preferable to AES-128 in every environment.

## 5. Library and API policy

### Browser

Use the browser Web Crypto API for AES-GCM in secure contexts. Do not implement AES or GCM manually.

The browser implementation must:
- Check that the required API is available.
- Use the exact same nonce, tag, and AAD conventions as Python.
- Keep passwords, keys, and plaintext local to the browser workflow.
- Avoid transmitting secrets to a server.
- Handle authentication failures without exposing partial plaintext.
- Apply conservative input and memory limits.

### Python

Use the high-level AESGCM API from the cryptography package rather than assembling AES and GCM manually.

The Python implementation must:
- Declare and maintain a supported dependency range.
- Use platform-backed secure randomness for key and nonce generation.
- Pass exactly the same AAD bytes as the browser implementation.
- Treat authentication exceptions as a complete decryption failure.
- Enforce application-level input limits before expensive processing or allocation.

The project must review dependency versions, update policy, build provenance, and supported runtime versions before release.

## 6. Nonce and key lifecycle requirements

GCM nonce reuse with the same key is prohibited. This is a core security requirement, not an optional optimization.

Before a format or implementation is frozen, CVX must define:
- How each nonce is generated.
- Whether a key can encrypt more than one object.
- How nonce uniqueness is maintained across browser tabs, processes, devices, backups, and restored state.
- Per-key invocation and data-volume limits based on current authoritative guidance.
- What happens if nonce state is lost or uncertain.
- Whether each encrypted object receives independent key material.

A random 96-bit nonce is a candidate approach, not yet an approved complete lifecycle policy. Randomness alone does not remove the need for collision analysis and usage limits. The format must never encourage reusing a key/nonce pair.

## 7. Password-derived keys

This ADR does not select a password KDF.

Argon2id remains a candidate for password-based mode. The Web Crypto API baseline includes PBKDF2, but native availability is not by itself enough to select a KDF. The project must separately compare:
- Security properties and current recommendations.
- Browser implementation options and dependency provenance.
- Python implementation support.
- Memory, iteration, and parallelism parameters.
- User-device performance and denial-of-service limits.
- Password encoding and normalization.
- Salt generation and parameter serialization.

Do not silently substitute one KDF for another. KDF identifiers and parameters must be explicit in any future format.

## 8. Large-file handling

This ADR does not approve one-shot AES-GCM as the final large-file solution.

A single-operation API may require the full input and output to be present in memory. The Python high-level AESGCM API also has documented input-size limits. Browser memory constraints vary by device.

If large-file support is required, the project must evaluate a reviewed streaming-AEAD construction or another established, carefully specified approach. CVX must not invent an informal chunking scheme. Any streaming design must authenticate chunk order, boundaries, finalization, and truncation, and must fail closed without releasing unauthenticated content.

The maximum supported file size remains unresolved.

## 9. Cross-language interoperability requirements

Before calling the prototype interoperable, publish and verify vectors covering:
- Identical key bytes, nonce bytes, AAD bytes, and plaintext bytes.
- Exact ciphertext-plus-tag representation.
- Correct decryption in both directions.
- Wrong key and wrong nonce.
- Modified ciphertext and modified tag.
- Modified authenticated metadata.
- Empty and boundary-size inputs.
- Malformed and truncated envelopes.
- Unsupported versions and parameter values.

At least one independent test harness must verify the vectors. A round trip within one implementation is insufficient.

## 10. Consequences

**Positive**
- A common standardized browser/Python baseline is available.
- CVX avoids implementing AES-GCM itself.
- The initial interoperability surface is narrower.
- AAD and authentication behavior can be tested consistently.

**Trade-offs**
- AES-GCM nonce management becomes a critical system responsibility.
- Large-file streaming remains open.
- Password KDF selection remains open.
- A later ChaCha20-Poly1305 suite would require a separately reviewed browser support strategy and a new suite identifier.
- The overall system still requires independent security and implementation review.

## 11. Unresolved decisions

- Password KDF and exact profile.
- Password text encoding and normalization.
- Salt length and encoding.
- Nonce generation and per-key usage limits.
- Random-key storage, backup, transfer, and recovery.
- Large-file and streaming design.
- Canonical envelope serialization and AAD field set.
- Maximum message and file sizes.
- Supported browser, Python, and dependency versions.
- Whether ChaCha20-Poly1305 should be supported as a later optional suite.

## 12. Review conditions

Revisit this ADR if:
- Browser platform support changes materially.
- The chosen Python package changes its API or support policy.
- A required target environment cannot use the selected baseline.
- A security advisory or standards update changes the recommendation.
- A reviewed streaming design requires a different integration model.

No implementation may be described as production-secure solely because it follows this ADR.

## 13. References

1. **W3C Web Cryptography API:** browser cryptographic API and supported AES-GCM operations.  
   https://www.w3.org/TR/webcrypto-1/

2. **MDN Web Crypto API:** practical browser API overview and security cautions.  
   https://developer.mozilla.org/en-US/docs/Web/API/Web_Crypto_API

3. **Python cryptography: Authenticated encryption:** high-level AES-GCM and ChaCha20-Poly1305 APIs, AAD behavior, and nonce requirements.  
   https://cryptography.io/en/stable/hazmat/primitives/aead/

4. **NIST SP 800-38D:** GCM and GMAC specification. Check for the current revision before freezing a profile.  
   https://csrc.nist.gov/pubs/sp/800/38/d/final

5. **RFC 8439:** ChaCha20 and Poly1305 for IETF protocols.  
   https://www.rfc-editor.org/rfc/rfc8439.html

6. **RFC 5116:** authenticated-encryption interface and requirements.  
   https://www.rfc-editor.org/rfc/rfc5116.html

These references support candidate evaluation. They do not certify CVX or its future implementation.
