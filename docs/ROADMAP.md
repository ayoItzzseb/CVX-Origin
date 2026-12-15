# CVX: Origin Roadmap

This roadmap is deliberately evidence-driven. Completing an implementation milestone does not automatically justify moving to a security or release milestone.

## Phase 1 — Foundation

**Status: In progress**

- [x] Create the public repository.
- [x] Publish project overview and research status.
- [x] Draft CVX-1 specification.
- [x] Draft message format proposal.
- [x] Establish contribution and security guidance.
- [x] Draft the initial threat model.
- [x] Select Apache License 2.0.
- [x] Publish ADR-001 recording the recommended cryptographic direction.
- [x] Publish ADR-002 recording the provisional AEAD/API prototype baseline.
- [x] Publish ADR-003 recording the preferred password-KDF direction and random-key custody requirements.
- [x] Publish ADR-004 recording the conservative nonce-generation and per-key usage direction.
- [x] Publish ADR-005 recording the version 1 binary envelope and canonical text transport proposal.
- [x] Publish ADR-006 recording bounded single-shot file handling and deferring custom chunking/streaming.
- [x] Publish ADR-007 recording layered cross-language testing and test-vector strategy.
- [x] Publish ADR-008 recording dependency admission, integrity, vulnerability response, and build provenance policy.
- [x] Publish ADR-009 recording the Python/browser implementation architecture and target repository layout.
- [x] Publish ADR-010 defining the shared test-vector schema, provenance requirements, and validation strategy.
- [x] Create the shared test-vector directory structure and JSON Schema Draft 2020-12 record schema.
- [x] Import one valid and one invalid AES-256-GCM primitive fixture from an immutable Project Wycheproof revision.
- [x] Publish ADR-011 for automated test infrastructure.
- [x] Add a strict JSON Schema and shared corpus validator.
- [x] Add Python tests for valid and invalid AES-256-GCM fixtures.
- [x] Add GitHub Actions CI with read-only permissions and full-SHA action pins.
- [x] Run the initial CI workflow successfully: dependency installation, vector validation, and AES-GCM primitive tests.
- [x] Run the expanded ADR-012 parser, serializer, and transport suite successfully in [GitHub Actions run #48](https://github.com/ayoItzzseb/CVX-Origin/actions/runs/49473901756).
- [x] Publish ADR-012 and implement the initial Python random-key envelope parser, serializer, and canonical transport codec.
- [x] Add project-authored valid/negative envelope and transport fixtures and Python tests.

**Exit criteria:** Scope, terminology, threat model, and research questions are reviewed and stable enough for candidate research.

## Phase 2 — Cryptographic research

**Status: In progress**

- [x] Publish the initial cryptographic research foundation.
- [x] Publish the initial SPN, Feistel, and permutation/sponge comparison.
- [ ] Review established cryptographic design principles in depth.
- [x] Publish the standards-based authenticated-encryption vs custom-primitive evaluation.
- [x] Record established AEAD as the recommended practical direction; keep custom primitive research separate.
- [x] Compare AES-GCM and ChaCha20-Poly1305 for the browser/Python target.
- [x] Record AES-256-GCM as the provisional first-prototype baseline.
- [x] Record dependency admission and supply-chain requirements in ADR-008.
- [ ] Select and review exact supported Python dependency and runtime versions.
- [x] Evaluate password KDF options, browser support, dependency provenance, and resource-bound requirements at the decision level.
- [x] Publish ADR-013 defining the fixed Argon2id research profile and password input policy.
- [x] Publish ADR-014 documenting the Python Argon2id adapter implementation and its remaining activation gates.
- [x] Publish ADR-015 evaluating browser Argon2id candidates and selecting hash-wasm for a controlled prototype only.
- [x] Publish ADR-016 and add an isolated browser Argon2id Worker prototype.
- [x] Publish ADR-017 with an exact hash-wasm 4.13.0 development-only pin, integrity-bearing lockfile, and JavaScript shared-vector test.
- [x] Evaluate browser Argon2id candidates and select hash-wasm for a controlled prototype only (ADR-015).
- [x] Add hash-wasm 4.13.0 to the isolated research harness with an integrity-bearing lockfile (not an application runtime dependency).
- [ ] Complete direct tarball digest recomputation and full embedded-source license/provenance review before any application dependency admission.
- [ ] Complete enhanced review of the Python cryptography package and all relevant transitive dependencies.
- [ ] Review and approve hash-wasm and its embedded source/license/provenance before adding it.
- [ ] Benchmark the fixed ADR-013 profile on supported browsers and Python runtimes.
- [ ] Implement and independently test Python/browser Argon2id adapters before enabling password mode; browser adapter source exists as an isolated, unexecuted prototype.
- [x] Add an isolated dedicated browser Worker adapter prototype and validation-only tests (ADR-016).
- [x] Execute the shared KDF vector using hash-wasm in the isolated JavaScript test harness.
- [x] Add a local static-serving and headless Chromium test for the actual module Worker and shared KDF vector.
- [ ] Confirm the Chromium Worker test passes in GitHub Actions and review supported-browser coverage.
- [ ] Test Worker cancellation, concurrency, and memory behavior in supported browsers.
- [x] Define the fixed research KDF parameters and password input limit in ADR-013.
- [ ] Benchmark the fixed profile and confirm its suitability on supported devices; revise only through a new ADR if evidence requires it.
- [x] Record a conservative nonce-generation and one-encryption-per-key prototype direction in ADR-004.
- [ ] Recheck current GCM guidance and approve exact per-key usage limits before implementation freeze.
- [x] Record CSPRNG-generated random-key requirements and user-managed custody as the initial direction.
- [ ] Design and review random-key export, backup, and transfer workflows; recovery is not promised.
- [x] Evaluate file handling and record a bounded single-shot prototype direction in ADR-006.
- [ ] Benchmark browser/Python memory and processing time, then select a conservative maximum file size.
- [ ] Evaluate maintained Streaming AEAD implementations for both target environments if larger-file support is required.
- [ ] Do not design a custom chunked AES-GCM construction.
- [x] Record a draft canonical binary envelope and exact AAD byte range in ADR-005.
- [x] Record the cross-language compatibility and test-vector strategy in ADR-007.
- [x] Define and publish a JSON schema for CVX test vectors.
- [x] Integrate an initial valid and invalid AES-256-GCM Wycheproof subset with immutable provenance.
- [ ] Evaluate and import applicable NIST CAVP GCM vectors with provenance tracking.
- [ ] Expand upstream AES-GCM coverage and independently verify imported primitive vectors.
- [ ] Create independently verified CVX envelope known-answer and parser-negative vectors.
- [x] Implement the initial Python test-vector schema and corpus validation runner.
- [ ] Implement the browser test-vector schema and corpus validation runner when the browser implementation exists.
- [ ] Implement Python/browser cross-decryption, parser-negative, and canonical Base64url tests.
- [ ] Independently review the envelope and validate it with cross-language test vectors.
- [ ] Define maximum encoded and decoded sizes before implementation.
- [x] Record fresh-key-per-object direction for the initial random-key prototype.
- [ ] Define and test the complete random-key lifecycle and user-facing custody workflow.
- [ ] Refine the intended security model against the threat model.
- [ ] Study relevant known attacks and failure modes.
- [ ] Document candidate design hypotheses only after comparative research.
- [ ] Obtain feedback from people with cryptography expertise.
- [ ] Record why a custom primitive is justified, or revise the scope if it is not.

**Exit criteria:** A practical cryptographic profile has explicit assumptions and a written rationale. No security claim is implied.

## Phase 3 — Candidate evaluation

**Status: Planned**

- [ ] Compare candidate directions against the threat model using the evaluation document.
- [ ] Decide whether a new primitive is necessary before drafting a concrete candidate.
- [ ] Identify likely attack surfaces.
- [ ] Define what evidence would falsify each candidate.
- [ ] Document performance and implementation constraints.
- [ ] Decide whether to continue with a custom primitive or use established primitives in a novel, clearly specified protocol.

**Exit criteria:** A candidate is selected for non-production experimentation with limitations documented.

## Phase 4 — Python research harness

**Status: In progress**

- [x] Create the initial Python package structure for the format codec.
- [ ] Complete Python package metadata and broader development tooling.
- [ ] Create the target browser application structure and development tooling.
- [ ] Define shared module boundaries for validation, envelope codec, key management, AEAD adapters, file handling, and error handling.
- [ ] Keep experimental primitive research isolated from the practical encryption path.
- [x] Implement the initial strict random-key structural parser and serializer with shared-fixture tests.
- [ ] Integrate AES-256-GCM through the selected maintained high-level library after dependency review.
- [x] Implement the Python Argon2id research adapter with strict input validation, capability checks, fixed parameters, and single-operation concurrency control (ADR-014).
- [x] Verify the adapter against the pinned cryptography dependency in [GitHub Actions run #83](https://github.com/ayoItzzseb/CVX-Origin/actions/runs/49475402087).
- [ ] Complete dependency lock and supply-chain review.
- [ ] Add a separate experimental-core interface only if research justifies it.
- [x] Add initial Python test-vector tooling and automated primitive-vector checks.
- [x] Add initial malformed-header, length, identifier, canonical-transport, and caller-supplied size-limit tests.
- [ ] Expand malformed-input/property-based fuzzing and measured application resource-limit coverage.
- [x] Add the initial Python envelope parser, serializer, and transport test suite.
- [ ] Add AEAD-integrated envelope tests after the practical encryption service is implemented.
- [ ] Implement bounded single-shot file I/O with raw-byte preservation and staged decryption output after limits are measured.

**Exit criteria:** Reproducible, reviewable research harness. It is not a production cipher.

## Phase 5 — Browser research implementation

**Status: Planned**

- [ ] Build a standalone local-first browser interface.
- [ ] Implement browser modules according to ADR-009 boundaries; keep UI code separate from cryptographic and envelope logic.
- [ ] Implement strict format parsing.
- [ ] Integrate AES-256-GCM through the Web Crypto API.
- [ ] Implement compatible byte handling and the fixed ADR-013 KDF profile after browser dependency admission.
- [ ] Add clear unsupported-version and malformed-input errors.
- [ ] Verify Python/browser agreement using independent test vectors.
- [ ] Confirm no plaintext or password is transmitted to a server.
- [ ] Add the browser primitive and envelope test suites defined by ADR-007.
- [ ] Implement the same measured file-size limit and staged output behavior as the Python prototype.
- [ ] Bundle browser dependencies locally and verify offline operation; do not load runtime code from CDNs.

**Exit criteria:** Both implementations agree on all published test vectors and reject invalid cases consistently.

## Phase 6 — Security review

**Status: Planned**

- [ ] Write a complete security argument and threat model.
- [ ] Commission independent cryptographic analysis.
- [ ] Review implementation quality and side-channel exposure.
- [ ] Publish findings and limitations.
- [ ] Generate a release SBOM and evaluate artifact signing and verifiable build provenance.
- [ ] Resolve or explicitly document discovered weaknesses.
- [ ] Repeat review after substantive design changes.

**Exit criteria:** Independent reviewers provide evidence sufficient to make an informed release decision. A review is not a guarantee of security.

## Phase 7 — CipherVault integration

**Status: Planned**

- [ ] Keep experimental functionality visibly separated.
- [ ] Add an explicit experimental warning.
- [ ] Add CVX export/import only when the format is stable enough for testing.
- [ ] Publish a standalone browser tool.
- [ ] Retain established encryption for real confidentiality needs.

**Exit criteria:** Users can exchange test messages across implementations without confusing experimental research with production security.

## Phase 8 — Release decision

**Status: Not scheduled**

A stable release is optional, not guaranteed. It requires:
- A frozen and unambiguous specification.
- A defensible security model and analysis.
- Independent cryptographic review.
- Complete cross-language test vectors.
- Robust parser and implementation testing.
- Clear documentation and migration policy.
- A documented decision about remaining risks.

## Version milestones

| Version | Intended milestone |
|---|---|
| 0.1.x | Research foundation and draft specification |
| 0.2.x | Candidate design research |
| 0.3.x | Non-production Python prototype |
| 0.4.x | Browser compatibility and test vectors |
| 0.5.x | Independent review and remediation |
| 1.0.0 | Considered only if release criteria are met |

Dates are intentionally omitted until the scope and research workload are better understood.
