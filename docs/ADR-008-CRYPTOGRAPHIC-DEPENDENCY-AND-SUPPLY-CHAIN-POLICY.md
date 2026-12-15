# ADR-008: Cryptographic Dependency and Software Supply-Chain Policy

**Status:** Accepted policy direction; tooling and enforcement pending  
**Version:** 1.0  
**Date:** 2026-12-15

## Context

CVX plans to rely on established cryptographic libraries and platform APIs for its practical encryption path. Those components are part of the trusted computing base: a vulnerability, compromised release, malicious transitive dependency, substituted browser bundle, or tampered build can undermine the security of the application even when the cryptographic algorithm itself is well designed.

CVX is also an experimental research repository. Its supply-chain controls should be proportionate to the project's current size while establishing requirements that can be enforced before implementation and distribution.

This ADR defines how dependencies are selected, recorded, updated, audited, and included in builds. It does not certify any dependency, implementation, build, or release as secure.

## Decision

### 1. Dependency admission

Every direct runtime or build dependency must have a documented purpose before it is added.

The review record must include, as applicable:

- Exact package and ecosystem identity.
- Intended use and whether it is part of the cryptographic trusted computing base.
- Maintainer and upstream source repository.
- Current supported release and maintenance activity.
- License and relevant redistribution obligations.
- Known security advisories and vulnerability history.
- Transitive dependency footprint.
- Available integrity, signature, provenance, or reproducible-build information.
- Browser, Python, operating-system, and runtime compatibility.
- Alternatives considered, including using a standard platform API instead.
- Removal or replacement plan if the dependency becomes unmaintained or unsuitable.

A package must not be added solely because it is popular, has many downloads, or appears in a tutorial. Package names and download counts are not proof of authenticity or security.

### 2. Cryptographic dependencies receive enhanced review

A dependency that handles keys, passwords, random values, KDF operations, encryption, decryption, authentication, or cryptographic serialization is security-critical.

Before such a dependency is approved, the project must:

1. Prefer a maintained, established implementation with a documented security model and supported API.
2. Prefer high-level misuse-resistant APIs over low-level primitives where practical.
3. Review the exact package identity, upstream source, release history, supported versions, license, and security advisories.
4. Identify and review relevant transitive dependencies.
5. Check whether the package has a security policy and a process for receiving vulnerability reports.
6. Confirm that the selected API and parameters match the relevant ADR and specification.
7. Add known-answer, negative, and cross-language tests as defined by ADR-007.
8. Record the approved version range or exact version and the reason for the choice.

No dependency is approved merely because it implements a recognized algorithm. The application must still use it correctly.

The current provisional practical direction remains:
- Browser AES-GCM through the standardized Web Crypto API where supported.
- Python AES-GCM through the maintained high-level API in the Python cryptography package.
- Argon2id remains the preferred KDF direction with a fixed research profile in ADR-013. hash-wasm 4.13.0 is pinned with integrity only in the isolated development/test harness (ADR-017), not approved as an application runtime dependency. Direct tarball digest recomputation, upstream artifact correspondence, embedded-source licensing/attribution, and independent review remain open.

Do not add an Argon2id package, WebAssembly module, native extension, or substitute KDF until ADR-003 is resolved and the candidate passes this review.

### 3. Minimize dependencies and prefer platform APIs

- Keep runtime dependencies to the smallest practical set.
- Prefer browser platform APIs over third-party browser cryptography libraries when they provide the required, interoperable operation.
- Do not load runtime code from third-party CDNs.
- Do not use remote scripts, mutable URLs, or dynamically downloaded executable code in the browser application.
- Bundle approved browser dependencies locally and record their exact source and version.
- Do not copy minified or generated third-party code into the repository without recording its origin, version, license, and update process.
- Avoid unnecessary native extensions and post-install scripts. Any unavoidable build or install script must be documented and reviewed.
- Do not add a package that silently downloads executable code at runtime.

A smaller dependency graph reduces review burden; it does not eliminate supply-chain risk.

### 4. Pin dependencies and preserve integrity data

All implementation and build environments must be reproducible to the extent supported by their ecosystems.

**Python**
- Use a project dependency manifest and a committed lock file for application and development environments.
- Pin resolved versions, including transitive dependencies.
- Use package hashes in the lock/install workflow where supported.
- Separate runtime dependencies from development and test dependencies.
- Do not use unbounded version ranges for release builds.
- Record the supported Python versions.

**Browser / JavaScript**
- Commit the package-manager lock file if a package manager is used.
- Preserve registry integrity hashes and resolved package versions.
- Pin build tools and plugins as well as runtime libraries.
- Do not use floating tags, unversioned script URLs, or mutable remote assets.
- Record the supported browser/runtime baseline.

**GitHub Actions and external build tools**
- Pin third-party GitHub Actions to full commit SHAs, not only mutable tags.
- Minimize workflow token permissions.
- Pin or otherwise verify external build tools and downloaded artifacts.
- Review workflow changes as security-sensitive code.

A lock file improves repeatability and tamper detection but is not proof that the locked package is benign.

### 5. Dependency inventory and software bill of materials

Before distributing executable builds, CVX should generate a machine-readable software bill of materials (SBOM) for each release artifact.

- Prefer a recognized format such as SPDX or CycloneDX.
- Include direct and transitive runtime dependencies.
- Include package name, version, ecosystem, and license metadata where available.
- Identify build-time dependencies separately where the tooling supports it.
- Record the tool and version used to generate the SBOM.
- Keep the SBOM associated with the exact release artifact or source revision it describes.

An SBOM is an inventory, not a vulnerability scan or a guarantee that every component has been identified.

### 6. Vulnerability monitoring and response

The repository should enable GitHub security features where available, including dependency graph visibility, Dependabot alerts, and automated dependency update pull requests.

The project should periodically review:
- Direct and transitive dependency advisories.
- Upstream security announcements.
- End-of-life and unsupported package versions.
- Maintainer or repository ownership changes.
- Unexpected package releases or provenance changes.
- Vulnerabilities in build tools and CI actions.

Every security-relevant update must be reviewed and tested. Automated update pull requests must not be merged blindly.

Triage must consider whether the affected component is present in CVX, reachable in the relevant configuration, and used in the vulnerable way. However, a potentially exploitable vulnerability in a cryptographic dependency must be treated as high priority until assessed.

When a relevant vulnerability is confirmed:
1. Record the affected versions and impact.
2. Determine whether use or distribution should be paused.
3. Upgrade, replace, disable, or remove the affected component.
4. Add regression tests where practical.
5. Document the resolution and affected releases.
6. Publish an advisory when users or downstream projects may be affected.

Do not conceal known security issues to preserve a release schedule.

### 7. Browser-specific supply-chain requirements

The browser tool is intended to process data locally. Its dependency and delivery model must preserve that expectation.

- No plaintext, passwords, derived keys, or random encryption keys may be sent to a third-party service by application code.
- No cryptographic operation may depend on a remotely hosted script at runtime.
- Browser dependencies must be locally bundled and included in the dependency inventory.
- The build must not inject analytics, telemetry, remote error reporting, or third-party tracking into sensitive workflows without a separately documented privacy decision.
- Content Security Policy should be restrictive and reviewed when the browser application is implemented.
- Dependency updates must be checked for unexpected network access, dynamic code loading, and install-time behavior.
- Browser builds must be tested offline after their required assets have been loaded.

These requirements do not protect a user from a compromised browser, operating system, extension, or device.

### 8. Build and release integrity

When executable artifacts are eventually distributed:

- Build from a reviewed, tagged source revision.
- Use a documented build workflow with least-privilege permissions.
- Keep release credentials and signing credentials out of source control and build logs.
- Do not publish artifacts from unreviewed pull-request workflows.
- Record source revision, build workflow, toolchain versions, and dependency lock state.
- Publish checksums for release artifacts.
- Evaluate signing releases and publishing verifiable build provenance.
- Verify that the published artifact corresponds to the intended source and release.

Sigstore may be evaluated for artifact signing and verification. SLSA provenance may be evaluated to record how release artifacts were produced. Neither is adopted as a mandatory tool by this ADR; the exact workflow and trust policy require a separate implementation decision.

A checksum published beside an artifact on the same compromised channel does not independently establish authenticity. Users need a trusted way to verify the checksum or signature.

### 9. License and redistribution review

Before a dependency is distributed or bundled:

- Confirm the package's declared license and upstream licensing terms.
- Check whether bundled assets, generated code, native binaries, and transitive components have separate license obligations.
- Preserve required copyright and license notices.
- Record dependencies with unclear, missing, or incompatible licensing for maintainer review.
- Do not assume that a public repository or package registry makes code unrestricted for redistribution.

No dependency with unresolved licensing obligations may be bundled into a release.

### 10. Repository and CI security

When CI is introduced, it should:

- Run tests and applicable dependency checks on proposed changes.
- Use least-privilege permissions and read-only defaults.
- Pin third-party actions to full commit SHAs.
- Avoid exposing secrets to untrusted pull-request code.
- Avoid executing downloaded artifacts before integrity and provenance checks.
- Separate test workflows from release and signing workflows.
- Protect release workflows and credentials from untrusted changes.
- Record tool versions and make failures visible.

OpenSSF Scorecard may be used as a periodic security-practice assessment. Its score is a signal for review, not a security certification or substitute for manual assessment.

### 11. Exceptions

An exception must be explicit and temporary. It must state:
- The dependency or control affected.
- Why the exception is necessary.
- The risk and affected functionality.
- Compensating controls.
- An owner and review date.
- The condition for removing the exception.

No exception may silently authorize an unreviewed cryptographic primitive or an unknown runtime code source.

## Consequences

### Positive

- Dependency decisions become explainable and auditable.
- Cryptographic components receive stronger scrutiny than ordinary utilities.
- Lock files and hashes improve repeatability and package integrity checks.
- Browser runtime code is kept local and easier to inspect.
- Vulnerability response and release provenance become planned responsibilities.
- Future release artifacts can be tied to source revisions and dependency inventories.

### Trade-offs

- Dependency review and lock-file maintenance add work.
- Hash pinning requires deliberate updates when packages change.
- Browser cryptographic dependencies may be difficult to support across environments.
- SBOM generation, signing, and provenance add release engineering complexity.
- No checklist can prove that a dependency is free of vulnerabilities or malicious behavior.

## Required work before implementation and release

- [ ] Create Python project metadata and a reproducible lock workflow when implementation begins.
- [ ] Select and document the supported Python versions.
- [ ] Select a browser build system only when its dependency and output model are reviewed.
- [ ] Commit and enforce the relevant JavaScript lock file if packages are introduced.
- [ ] Complete the enhanced review of the Python cryptography package and its supported versions.
- [ ] Resolve ADR-003 before selecting any Argon2id implementation.
- [ ] Review all transitive dependencies and install/build scripts.
- [ ] Enable GitHub dependency graph, Dependabot alerts, and update pull requests where available.
- [ ] Add dependency and license checks to CI.
- [x] Pin the initial third-party GitHub Actions workflow dependencies to full commit SHAs.
- [ ] Add a fully hashed transitive Python dependency lock and review its provenance.
- [ ] Add a restrictive browser Content Security Policy and verify offline operation.
- [ ] Generate an SPDX or CycloneDX SBOM for release artifacts.
- [ ] Define vulnerability triage and security-advisory response expectations.
- [ ] Evaluate release checksums, artifact signing, and SLSA-compatible provenance.
- [ ] Document and review any dependency-policy exceptions.

## References

- NIST, [SP 800-218: Secure Software Development Framework (SSDF) Version 1.1](https://csrc.nist.gov/pubs/sp/800/218/final): secure development practices and supply-chain risk reduction.
- OpenSSF, [Scorecard](https://scorecard.dev/): automated checks for open-source project security practices, including dependency pinning, update tooling, and workflow permissions.
- OpenSSF Scorecard, [Pinned Dependencies FAQ](https://github.com/ossf/scorecard/blob/main/docs/faq.md): rationale for hash pinning and automated dependency updates.
- SLSA, [Build Track](https://slsa.dev/spec/v1.2/tracks): build provenance and increasing supply-chain integrity guarantees.
- SLSA, [Build Provenance](https://slsa.dev/spec/v1.2/build-provenance): verifiable information about how an artifact was produced.
- Sigstore, [Documentation](https://docs.sigstore.dev/): signing and verification of software artifacts and associated transparency information.
- [ADR-002: Practical AEAD and Implementation Baseline](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md).
- [ADR-003: Password Derivation and Key Management](ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md).
- [ADR-007: Cross-Language Compatibility and Test Vector Strategy](ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md).

This ADR defines project policy and future requirements. It does not claim that CVX currently enforces these controls or that any current dependency, build, or artifact has been independently audited.
