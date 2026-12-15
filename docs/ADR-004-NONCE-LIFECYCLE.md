# ADR-004: Nonce Lifecycle and Per-Key Usage

**Project:** CVX: Origin  
**Decision:** ADR-004  
**Status:** Accepted research direction; implementation details remain subject to review  
**Version:** 1.0  
**Date:** 2026-12-15

> [!WARNING]
> This is a design record for an experimental prototype, not a security certification. CVX: Origin is not approved for protecting sensitive information.

## 1. Context

ADR-002 provisionally selected AES-256-GCM as the practical prototype baseline, with a 96-bit nonce and 128-bit authentication tag. It left nonce generation, uniqueness, key scope, and usage limits unresolved.

AES-GCM requires careful nonce management. Reusing a nonce with the same key can compromise confidentiality and authentication. CVX must account for password-derived and random-key modes, browser tabs, Python processes, multiple devices, restarts, and restored or copied application state.

## 2. Decision summary

For the first research prototype, CVX records the following conservative direction:

- **Nonce length:** 96 bits (12 bytes), matching the provisional AES-GCM profile in ADR-002.
- **Nonce generation:** generate a fresh nonce for each encryption operation using the platform cryptographically secure random-number generator (CSPRNG). Do not use timestamps, ordinary pseudo-random generators, counters without a reviewed allocation protocol, or user-selected nonce values.
- **Per-key encryption policy:** the initial application profile will permit at most one encryption invocation for a given encryption key. A newly generated key or newly derived per-message key is required for each new encryption operation.
- **Password mode:** each encryption operation receives a fresh 16-byte salt as described by ADR-003, so the password-derived key is message-specific. The salt and nonce are separate values with separate purposes.
- **Random-key mode:** generate a fresh 32-byte random key for each encrypted object. The initial workflow must not offer reuse of that generated key for another encryption operation.
- **Decryption:** the nonce is carried with the encrypted object and may be used for decryption. Repeated decryption does not constitute a new encryption invocation.
- **Failure policy:** if an implementation cannot establish that it is using newly generated key material for an encryption operation, it must refuse encryption and require a fresh key. It must not guess, silently reset a counter, or silently reuse key material.
- **No custom nonce construction:** CVX will not invent a counter layout, device identifier field, or distributed nonce-allocation protocol for this initial profile.

This policy is intentionally restrictive. It avoids introducing persistent counters and cross-device coordination into the first prototype. It does not eliminate the need for sound CSPRNG behavior, key lifecycle controls, or later quantitative security analysis.

## 3. Alternatives considered

### 3.1 Random 96-bit nonces

A fresh random 96-bit nonce is straightforward to generate in both browser and Python environments. It avoids maintaining a persistent counter shared across tabs, processes, and devices.

However, random generation is probabilistic. Collisions are possible, and the risk accumulates with the number of invocations under a key. Random nonces alone do not justify unlimited use of one key. NIST SP 800-38D specifies requirements for random-bit-generator-based IV construction and invocation limits; the exact applicable requirements must be rechecked against the current revision before a profile is frozen.

**Assessment:** selected as the nonce-generation method for the prototype, paired with a strict one-encryption-per-key application policy.

### 3.2 Counter-based or deterministic nonces

A counter can provide distinct values when its allocation is correct and durable. In a distributed application, however, uniqueness requires coordination or a carefully specified partitioning scheme.

Potential failure cases include:
- Two browser tabs allocating the same value.
- Two devices using the same key and counter range.
- State rollback after restoring a backup or snapshot.
- Lost, corrupted, or reset persistent state.
- Concurrent writes and interrupted updates.
- Counter exhaustion or format-version changes.

**Assessment:** not selected for the initial prototype. Reconsider only with a precise allocation protocol, concurrency design, rollback strategy, and independent review.

### 3.3 Reusable keys with coordinated nonce state

A reusable key with a durable counter can be suitable in a protocol designed around that lifecycle. It creates persistent-state and synchronization responsibilities that are not currently justified by CVX's standalone browser/Python goals.

**Assessment:** deferred. CVX will not imply that a key can safely be reused across multiple encryptions.

## 4. Key scope and lifecycle requirements

The one-encryption-per-key rule must be reflected in the application API and user experience, not merely written in documentation.

### Password mode

- Generate a fresh salt for every encryption operation.
- Derive a message-specific key according to the eventual ADR-003 KDF profile.
- Generate a fresh 96-bit nonce independently from the CSPRNG.
- Do not cache a derived key for subsequent encryption operations.
- Do not reuse the same salt and derived key for a new encryption operation.
- A repeated password does not authorize reuse of a previous derived key.

The KDF profile and salt encoding remain governed by ADR-003 and the future envelope decision.

### Random-key mode

- Generate a fresh 32-byte key for each encrypted object.
- Generate a fresh 96-bit nonce independently.
- Do not expose a workflow that reuses the generated key for another encryption operation in the initial profile.
- Keep the key separate from the encrypted object unless a future, separately reviewed key-wrapping design is adopted.
- Explain that losing the key means the object cannot be decrypted.

The application cannot reliably detect every form of manual key copying or external reuse. The specification and user interface must make the one-use requirement explicit, and the implementation must not claim to enforce behavior outside its control.

## 5. Cross-environment requirements

The browser and Python implementations must both:

- Use their platform cryptographic random-number facilities.
- Generate exactly 12 nonce bytes for the provisional AES-GCM profile.
- Never derive a nonce from a password, timestamp, filename, counter, or ordinary random source.
- Never accept an encryption nonce supplied by an untrusted caller in the ordinary application workflow.
- Store the nonce with the encrypted object so decryption can recover it.
- Treat nonce and key material as separate fields and separate concepts.
- Avoid logging keys, passwords, plaintext, or derived key material.
- Fail closed if random generation fails or produces an invalid result.
- Use matching test vectors to verify byte-level interoperability.

The nonce is not secret. Its authenticity and association with the correct ciphertext are protected by the authenticated-encryption operation and the future envelope/AAD design.

## 6. Usage limits and standards review

The one-encryption-per-key rule is the initial application-level limit. It is not a replacement for the complete GCM security analysis.

Before freezing the implementation profile, CVX must:
1. Check the current published NIST SP 800-38D revision and any finalized replacement.
2. Determine the applicable IV construction requirements and per-key invocation limits.
3. Review the random-number generation assumptions of each supported runtime.
4. Define maximum plaintext and AAD sizes, total data limits, and error behavior.
5. Confirm that key derivation and salt handling do not accidentally create key reuse.
6. Review whether any future feature would reuse keys across objects, devices, or sessions.
7. Document the probability assumptions and residual risks rather than describing random nonces as collision-proof.

No numeric multi-message key-usage allowance is approved by this ADR. Any relaxation of the one-encryption-per-key policy requires a new decision record supported by quantitative analysis.

## 7. Envelope implications

The future envelope must carry the nonce required for decryption. It must also distinguish the encryption suite and key mode, and carry the password-KDF metadata required by ADR-003 when applicable.

The exact field order, encoding, canonical serialization, versioning, and authenticated associated-data (AAD) representation are explicitly deferred to a separate message-envelope decision. Implementations must not invent those fields independently.

Security-relevant metadata must be authenticated as AAD under the eventual canonicalization rules. No plaintext may be released before successful authentication.

## 8. Consequences

**Benefits**
- Avoids persistent nonce counters in the first prototype.
- Reduces cross-tab, cross-process, and cross-device coordination complexity.
- Makes key reuse an explicit design concern.
- Gives browser and Python implementations a simple shared nonce length and generation rule.
- Establishes a conservative baseline for interoperability tests.

**Costs and limitations**
- A fresh key is required for every encryption operation.
- Random-key mode requires users to preserve a separate key for each encrypted object.
- Password mode must derive a fresh message-specific key for each operation.
- Random generation remains probabilistic and depends on trustworthy platform facilities.
- The policy may be restrictive for future bulk or multi-message workflows.
- This decision does not establish production security or replace independent review.

## 9. Implementation checklist

- [ ] Use a platform CSPRNG in browser and Python.
- [ ] Generate exactly 12 nonce bytes per encryption operation.
- [ ] Generate a new encryption key for every encrypted object.
- [ ] Ensure password mode derives a new message-specific key using a fresh salt.
- [ ] Prevent ordinary application APIs from reusing a key for another encryption operation.
- [ ] Add tests for random-source failure and malformed nonce lengths.
- [ ] Add cross-language test vectors for nonce serialization and decryption.
- [ ] Document key-per-object behavior in the user interface.
- [ ] Revisit the one-use policy before adding multi-message, multi-device, or streaming encryption.
- [ ] Recheck current NIST guidance before freezing any implementation profile.

## 10. References

1. **RFC 5116: An Interface and Algorithms for Authenticated Encryption.** Defines the AEAD nonce uniqueness requirement and discusses nonce generation across multiple devices and persistent operation.  
   https://www.rfc-editor.org/rfc/rfc5116.html

2. **NIST SP 800-38D: Recommendation for Block Cipher Modes of Operation: GCM and GMAC.** Specifies GCM IV uniqueness requirements and deterministic and random-bit-generator-based IV constructions. NIST announced a revision; check the current publication status before implementation freeze.  
   https://csrc.nist.gov/pubs/sp/800/38/d/final

3. **NIST: Decision to revise SP 800-38D.** Describes the announced revision scope, including IV-construction clarification and authentication-tag requirements.  
   https://www.nist.gov/news-events/news/2024/03/nist-revise-special-publication-800-38d-galoiscounter-mode-gcm-and-gmac

4. **NIST SP 800-90C: Recommendation for Random Bit Generator (RBG) Constructions.** Background for random-bit-generator constructions and their entropy-source/DRBG components.  
   https://csrc.nist.gov/pubs/sp/800/90/c/final

These sources inform the design direction. They do not certify CVX or its future implementation.
