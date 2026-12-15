# CVX-1 Construction-Family Comparison

**Document version:** 0.1.0  
**Status:** Comparative research note, not a design selection  
**Last updated:** 2026-12-15

> [!WARNING]
> This document does not define or endorse a CVX-1 cipher. No family is selected and no security claim is made. It is an educational comparison only. Do not use experimental CVX designs to protect sensitive information.

## 1. Purpose

CVX aims to support text and files, password-derived and random-key modes, mandatory integrity, and interoperable Python and browser implementations. These are system requirements, not proof that a new cipher is necessary.

This note compares three broad families: substitution-permutation networks (SPNs), Feistel networks, and permutation/sponge constructions. It does not rank them or select one. The prior question remains: can CVX meet its goals more responsibly with established, reviewed primitives and an original message format or protocol?

## 2. Requirements for comparison

| Requirement | Research implication |
|---|---|
| Confidentiality | Define a security model and the attacker's capabilities. |
| Integrity/authenticity | Reject modified, truncated, or fabricated ciphertext before releasing plaintext. |
| Password mode | Use a reviewed password KDF with explicit encoding and bounded parameters. |
| Random-key mode | Generate keys with a cryptographically secure random-number generator and define key management. |
| Text and files | Specify arbitrary-byte handling, size limits, framing, and streaming behavior. |
| Python/browser compatibility | Define exact byte encodings, arithmetic, parsing, errors, and test vectors. |
| Safe failure | Bound resource use and reject malformed input consistently. |
| Reviewability | Publish precise definitions, rationale, known analysis, and independent review. |

A cipher alone does not provide key derivation, authentication, nonce management, file framing, replay protection, or safe key storage. These are separate system concerns.

## 3. SPN: substitution-permutation networks

### General structure

An SPN typically composes repeated layers involving key addition, nonlinear substitution, and linear or structured mixing. AES is a standardized, extensively studied example. Exact operations, state representation, key schedule, constants, and round count are design-specific.

### Research strengths

- Extensive public literature and established analysis methods.
- Distinct components can be specified and studied, while the full composition still requires analysis.
- AES provides a concrete reference for learning how a mature standard defines a block cipher.
- Fixed-size transformations can serve as components in larger schemes when the mode of use is correctly designed.

### Challenges and questions

- Substitution and mixing must be evaluated together across all rounds.
- Differential, linear, algebraic, related-key, and implementation analysis may reveal weaknesses invisible in isolated component tests.
- The key schedule, constants, symmetries, and reduced-round behavior require scrutiny.
- Resembling AES does not transfer AES's analysis or confidence to a new design.

For CVX: why create a new SPN instead of using an established primitive? What security notion is expected? What evidence supports each component and the full composition? Can independent Python and JavaScript implementations reproduce it byte-for-byte?

## 4. Feistel networks

### General structure

A conventional Feistel construction divides a state into parts and repeatedly applies a round function to one part, combines the result with another, and exchanges or reassigns the parts. A notable structural property is that the overall transformation can be invertible even if the round function itself is not.

### Research strengths

- A clear architecture for constructing an invertible fixed-size transformation.
- A round function can be studied as a component, while the complete network remains the object of security analysis.
- A long history of published research provides useful educational material.
- Demonstrates that invertibility and security are different properties.

### Challenges and questions

- Structural invertibility is not evidence of resistance to attacks.
- Security depends on the round function, key schedule, number of rounds, block size, and analysis assumptions.
- Weak or repetitive round functions, symmetries, and related-key relationships can undermine a design.
- Results for one Feistel variant cannot automatically be applied to another.

For CVX: what property must the round function provide? What justifies the round structure? How are related-key concerns evaluated? Does this family offer a defensible advantage on the target platforms?

## 5. Permutation-based and sponge constructions

### General structure

A cryptographic permutation is a bijective transformation over a fixed-size state. A sponge construction combines a permutation with an absorb-and-squeeze interface, typically with a defined rate, capacity, padding, and domain separation. The SHA-3 family is a prominent standardized example.

### Research strengths

- A useful framework for studying state transformations and domain separation.
- Substantial public literature and explicit standards.
- Encourages precise specification of state layout, framing, padding, and output extraction.
- Can support multiple functions when each use is appropriately defined and analyzed.

### Challenges and questions

- A permutation is not itself a complete encryption scheme.
- Hashing, authentication, and encryption have different security goals. A hash function cannot be turned into encryption simply by relabeling its output.
- Rate, capacity, padding, domain separation, and output limits are security-relevant.
- A custom permutation carries the high analysis burden of a custom primitive.
- Reusing a permutation in a new construction requires a security argument for that exact use.

For CVX: is the intended component a permutation, hash, PRF, or authenticated-encryption scheme? What established construction and analysis support that use? Is there a genuine reason to invent a permutation?

## 6. Qualitative comparison

| Criterion | SPN | Feistel | Permutation/sponge |
|---|---|---|---|
| Basic structure | Repeated substitution and mixing | Repeated keyed transformations over state parts | Fixed-state permutation; sponge adds absorb/squeeze framing |
| Study reference | AES | Published Feistel block-cipher designs | Keccak/SHA-3 |
| Common analysis topics | Differential, linear, algebraic, related-key, implementation | Round-function, key-schedule, differential, linear, structural | Permutation analysis, sponge assumptions, domain separation, implementation |
| Invertibility | Depends on component layers and composition | Conventional Feistel structure is invertible | Permutation is bijective; sponge interface is not an encryption interface |
| Common role | Block-cipher architecture | Block-cipher architecture | Hashing and related permutation-based functions |
| Main caution | Component resemblance is not evidence | Invertibility is not security | A hash/permutation is not automatically encryption |
| CVX status | Study only | Study only | Study only |

This is qualitative, not a scorecard or security ranking. Concrete security depends on a fully specified design and its intended use.

## 7. System architecture remains separate

Regardless of family, a complete CVX system must address:

- **Authenticated encryption:** define confidentiality and integrity together. Use a reviewed AEAD construction for real-world protection.
- **Password processing:** specify password encoding and a reviewed password KDF with bounded parameters.
- **Key separation:** use a reviewed derivation method to separate keys for distinct purposes.
- **Nonce and randomness:** specify uniqueness or randomness requirements and failure handling.
- **Envelope and versioning:** define canonical serialization, algorithm identifiers, parameter bounds, and version behavior.
- **File handling:** define chunking, ordering, truncation behavior, size limits, and when authenticated plaintext can be released.
- **Failure behavior:** authentication failure must be unambiguous; unauthenticated plaintext must not be released.
- **Cross-language behavior:** publish byte-exact vectors for valid and invalid cases.
- **Key management:** explain generation, storage, backup, transfer, rotation, and loss.

A custom primitive removes none of these obligations.

## 8. Decision gates

### Gate 1: Necessity
- [ ] Identify a requirement established primitives cannot meet.
- [ ] Compare an original primitive with a design based on established primitives.
- [ ] Explain the expected benefit and why it justifies the extra risk.

If no compelling need exists, prefer established primitives and focus originality on format, tooling, interoperability, or user experience.

### Gate 2: Precise definition
- [ ] Define security goals and the security interface.
- [ ] Define operations, state sizes, constants, key inputs, outputs, and encodings.
- [ ] Specify limits and failure conditions.
- [ ] Ensure an independent implementer would not need to guess.

### Gate 3: Analysis plan
- [ ] Identify relevant attacks and analysis methods.
- [ ] State what is known, unknown, and assumed.
- [ ] State what findings would invalidate the candidate.
- [ ] Do not treat statistical tests, avalanche measurements, benchmarks, or round-trip tests as security proofs.

### Gate 4: Independent review
- [ ] Obtain qualified cryptographic review.
- [ ] Publish scope, findings, and limitations.
- [ ] Address findings transparently and repeat review after material changes.

Passing these gates justifies further research, not automatic production approval.

## 9. Current conclusion and next step

No family is selected for CVX-1. SPNs and Feistel networks are useful families to study for fixed-size keyed transformations. Permutation and sponge constructions are useful for understanding state-based designs, but a sponge must not be mistaken for an encryption scheme. None is a shortcut to security.

The safer baseline for real confidentiality is a standard, reviewed authenticated-encryption implementation with sound password derivation and key management. CVX can still make an original contribution through its message format, cross-language reference tooling, test vectors, and educational research process.

**Next step:** compare a standards-based authenticated-encryption path with the proposed custom-primitive path. Do not begin a novel cipher implementation yet.

## 10. References

These sources are starting points for study and do not endorse CVX-1.

1. **NIST FIPS 197, Advanced Encryption Standard (AES), updated 2023.** A primary SPN specification. https://doi.org/10.6028/NIST.FIPS.197-upd1
2. **Howard M. Heys, A Tutorial on Linear and Differential Cryptanalysis.** An educational introduction to two important analysis methods. https://doi.org/10.1080/0161-110291890885
3. **Howard M. Heys and Stafford E. Tavares, Substitution-Permutation Networks Resistant to Differential and Linear Cryptanalysis.** Research relevant to SPN structure and analysis. https://doi.org/10.1007/BF02254789
4. **Claude E. Shannon, Communication Theory of Secrecy Systems (1949).** Foundational treatment of secrecy-system concepts. https://doi.org/10.1002/j.1538-7305.1949.tb00928.x
5. **NIST FIPS 202, SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions.** A primary specification for the SHA-3 family. https://doi.org/10.6028/NIST.FIPS.202
6. **NIST Cryptographic Standards and Guidelines.** https://csrc.nist.gov/projects/cryptographic-standards-and-guidelines

## 11. Change policy

This comparison is a research note, not an approval record. Any future selection must be recorded separately with its rationale, assumptions, security goals, references, review status, and limitations. A study topic must not silently become an adopted CVX-1 design.
