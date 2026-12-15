# CVX-1 Cryptographic Research Foundation

**Project:** CVX: Origin  
**Document version:** 0.1.0  
**Status:** Educational research notes and design criteria  
**Last updated:** 2026-12-15

> [!WARNING]
> This document is not a cipher design or a security endorsement. CVX-1 has no finalized construction and no established security level. The concepts below are a study framework for evaluating future proposals. Do not use experimental CVX code or designs to protect sensitive information.

## 1. Why this document exists

The purpose of this document is to establish a shared mathematical vocabulary and a disciplined research process before any CVX-1 construction is proposed.

The project intends to support both text and files, password-derived and randomly generated keys, mandatory integrity protection, and interoperable Python and browser implementations. These are system goals, not evidence that a custom primitive is necessary.

The first research question is deliberately open:

**Does CVX need a new cryptographic primitive at all, or can the project's goals be met more responsibly with established primitives and an original, carefully specified protocol or message format?**

A custom primitive carries a very high evidence burden. Novelty, complexity, obscurity, and successful round-trip tests are not security arguments.

## 2. Core mathematical vocabulary

### 2.1 Bits, bytes, and state

A cryptographic construction operates on precisely defined values. A specification must say whether a value is a bit string, byte string, word, vector, matrix, or element of a finite field.

For every operation, a future design must state:
- The input and output sizes.
- The exact representation and byte order.
- The arithmetic domain.
- Whether operations wrap, truncate, or reject overflow.
- How values are serialized across Python and JavaScript.

Ambiguous arithmetic or implicit language conversions are interoperability and correctness risks.

### 2.2 Finite fields and modular arithmetic

Many symmetric-key designs use arithmetic over finite sets, including bitwise operations and finite fields. These operations are not interchangeable with ordinary integer arithmetic.

Research notes must define the algebraic structure being used, its identity elements, and the exact meaning of every operation. Implementations must not rely on language-specific behavior that is absent from the specification.

### 2.3 Nonlinearity and substitution

A nonlinear transformation prevents the overall construction from collapsing into a simple linear relationship. Substitution boxes (S-boxes) are one familiar way to introduce nonlinearity in some block-cipher architectures.

A substitution component cannot be judged by visual randomness or by whether its table looks irregular. A serious evaluation considers its mathematical properties and how it behaves when composed with the rest of the construction.

A candidate proposal must explain:
- Why the transformation is nonlinear in the relevant mathematical model.
- Whether it is bijective when invertibility is required.
- What measurable properties are being evaluated.
- How the analysis accounts for interactions across multiple rounds.

A nonlinear component alone does not make a secure cipher.

### 2.4 Diffusion and mixing

Diffusion describes how input differences and information spread through a construction. Linear mixing layers are used in many designs to spread the influence of one part of a state across other parts.

The design must be evaluated as a complete multi-round system. A strong-looking single layer is not enough if repeated composition leaves weak patterns or poorly connected parts of the state.

### 2.5 Confusion and key dependence

Confusion is a classical design objective: the relationship between key material and observable ciphertext behavior should be complex. Modern analysis does not treat the phrase as a measurable security proof by itself.

The key schedule or key-injection method must be specified and analyzed as part of the complete construction. Repeated, related, or weakly separated round-key material can create structural weaknesses.

### 2.6 Rounds and constants

A round is a repeated transformation in a construction. The number of rounds is not a security argument by itself.

A future proposal must justify its round structure through analysis. Constants, initialization, and domain separation must be fully specified and reproducible. Arbitrary constants or unexplained extra rounds must not be presented as evidence of strength.

## 3. Familiar construction families to study

This section introduces families for comparison. It does not select one for CVX-1.

### 3.1 Substitution-permutation networks (SPNs)

SPNs commonly combine nonlinear substitution, linear mixing, and key addition in repeated layers. AES is a standardized example of an SPN design.

Research questions:
- How does the nonlinear layer behave mathematically?
- How quickly does the mixing layer spread differences?
- What bounds or evidence exist for differential and linear trail behavior?
- How are round keys derived and injected?
- What happens when rounds or components are removed?

SPN is a useful study model, not a template that automatically makes a new design secure.

### 3.2 Feistel networks

Feistel constructions split a state into parts and repeatedly combine one part with a round function before exchanging roles. They are an important alternative architecture and can permit an invertible overall transformation even when the round function itself is not invertible.

Research questions:
- What security properties are expected from the round function?
- How do round count and key schedule affect analysis?
- What structural weaknesses arise from repeated or related round functions?
- What implementation and performance trade-offs follow?

### 3.3 Other permutation and sponge-based designs

Cryptographic permutations and sponge constructions are another major family worth understanding, especially to learn how a state transformation, domain separation, and output extraction are specified.

CVX should study their design rationale and limitations without assuming that a hash construction can simply be repurposed as an encryption algorithm.

## 4. Important analysis concepts

### 4.1 Differential cryptanalysis

Differential analysis studies how differences between inputs relate to differences between outputs under a transformation. For a block cipher, researchers consider how such relationships may propagate through multiple rounds.

For CVX research, the lesson is that local component quality and whole-cipher behavior must both be studied. A nonlinear component with attractive isolated measurements may still participate in undesirable multi-round patterns.

### 4.2 Linear cryptanalysis

Linear analysis studies statistical relationships between selected combinations of input, output, and key bits. It is another reason that a cipher must be evaluated as a complete composition rather than by inspecting its parts independently.

### 4.3 Algebraic and structural analysis

A construction can sometimes be represented as a system of equations. Researchers examine whether its structure exposes unusually simple relationships or exploitable regularities.

The project must not confuse a complicated-looking formula with a hard mathematical problem. Complexity of notation is not evidence of computational hardness.

### 4.4 Related-key and key-schedule analysis

A key schedule maps secret key material into the values used throughout a construction. Research must consider whether relationships between different keys create relationships between their derived round keys, and whether the schedule introduces symmetry or repetition.

### 4.5 Side-channel and implementation analysis

Even a mathematically sound design can be undermined by an implementation that leaks information through timing, memory access patterns, error behavior, logs, or platform-specific behavior.

The browser and Python implementations require separate implementation reviews. A mathematical design cannot by itself guarantee safe handling of passwords and keys on a compromised device.

## 5. What common measurements can and cannot tell us

### 5.1 Avalanche behavior

An avalanche test checks whether changing a small part of an input tends to change many output bits. It is useful as a diagnostic for obvious design mistakes.

It is not a proof of pseudorandomness, resistance to cryptanalysis, or security. A weak construction can pass basic avalanche tests.

### 5.2 Statistical testing

Statistical tests can identify some patterns in output samples. Passing a statistical test suite does not establish that a construction is secure. Cryptographic security is about an attacker's capabilities and computational advantage, not merely whether output samples look random.

### 5.3 Round-trip testing

A successful encrypt-then-decrypt test shows that two operations are consistent for tested cases. It does not show that an attacker cannot recover the plaintext or distinguish ciphertexts.

### 5.4 Performance benchmarks

Benchmarks help evaluate compatibility and usability. Speed is not a security property. A faster design is not preferable if it weakens required security goals or has not been analyzed.

## 6. Research principles for any candidate

Every candidate proposal must include:

1. **Purpose:** What precise problem does the construction solve?
2. **Security model:** Which attacker capabilities and security notions are considered?
3. **Mathematical definition:** Every operation, state, constant, key input, and output is unambiguous.
4. **Rationale:** Why were the components selected, and what evidence supports the choices?
5. **Known attacks:** Which relevant analyses apply, and what are their limitations?
6. **Falsifiability:** What result would show that the candidate is weak or unsuitable?
7. **Independent implementation:** Can a separate implementation reproduce the specification without guessing?
8. **Review:** Has qualified independent expertise examined the design and its implementation?

No candidate should be selected because it is easy to code or because it has an unusual name.

## 7. Research workflow

The project will proceed in the following order:

### Stage A — Learn and summarize

- Study SPN, Feistel, and permutation-based design families.
- Read introductory material on differential and linear cryptanalysis.
- Review AES as a published example of a heavily studied design.
- Summarize the difference between a design property, a test result, and a security argument.

### Stage B — Compare design directions

- Compare the construction families against the CVX-1 threat model.
- Record implementation, compatibility, and performance constraints.
- Identify what evidence would be required for each direction.
- Decide whether a new primitive is justified.

### Stage C — Write a candidate proposal

Only after Stages A and B should the project consider a concrete candidate. The proposal must be a separate document, clearly marked experimental, with a precise definition and explicit open questions.

### Stage D — Independent critique

Seek review from people with relevant cryptographic expertise before treating a candidate as a serious design. Publish meaningful feedback and changes transparently.

## 8. Current CVX-1 research position

| Topic | Current position |
|---|---|
| Target use | Text and files |
| Key modes | Password-derived and random-key |
| Integrity | Required |
| Construction family | Not selected |
| Nonlinear layer | Not designed |
| Diffusion layer | Not designed |
| Key schedule | Not designed |
| Round structure | Not designed |
| Security level | None established |
| Production use | Not approved |

## 9. Immediate research tasks

- [ ] Read the AES standard at a conceptual level and summarize its major transformations.
- [ ] Read an introductory SPN tutorial and summarize the architecture.
- [ ] Learn the basic goals and limitations of differential and linear analysis.
- [ ] Compare SPN and Feistel families in a short design note.
- [ ] Document why avalanche and statistical tests are insufficient as security evidence.
- [ ] Revisit whether CVX needs an original primitive at all.
- [ ] Ask for independent feedback before selecting a candidate direction.

## 10. References and further reading

These references are starting points for learning and review. They do not endorse CVX-1.

1. **NIST FIPS 197, Advanced Encryption Standard (AES), updated 2023.** A primary specification for a widely studied SPN block cipher.  
   https://doi.org/10.6028/NIST.FIPS.197-upd1

2. **Howard M. Heys, A Tutorial on Linear and Differential Cryptanalysis.** An educational introduction using a simplified SPN example.  
   https://doi.org/10.1080/0161-110291890885

3. **Howard M. Heys and Stafford E. Tavares, Substitution-Permutation Networks Resistant to Differential and Linear Cryptanalysis.** Research on how SPN structure, nonlinear substitutions, and diffusion relate to these analysis methods.  
   https://doi.org/10.1007/BF02254789

4. **Claude E. Shannon, Communication Theory of Secrecy Systems (1949).** A foundational paper introducing the classical concepts of confusion and diffusion.  
   https://doi.org/10.1002/j.1538-7305.1949.tb00928.x

5. **NIST Cryptographic Standards and Guidelines.** Primary standards and guidance for established cryptographic algorithms and their use.  
   https://csrc.nist.gov/projects/cryptographic-standards-and-guidelines

## 11. Change policy

This document is educational and will evolve as the research progresses. A candidate design must not be silently inserted into these notes and treated as approved. Significant changes should be recorded with rationale, references, review status, and a link to the corresponding proposal.

The research foundation is complete only when the project can explain not just what a candidate does, but why its design choices are defensible and what evidence could prove them wrong.
