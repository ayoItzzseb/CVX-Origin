# ADR-011: Automated Test Infrastructure

**Status:** Accepted initial Python validation and CI baseline; first GitHub Actions run passed; browser testing pending  
**Version:** 1.0  
**Date:** 2026-12-15

## Context

ADR-007 defines layered primitive, envelope, interoperability, and application tests. ADR-010 defines a language-neutral JSON Schema record format and publishes initial AES-256-GCM fixtures. The repository now needs executable checks that run consistently and block changes when published fixtures stop matching their expected behavior.

There is not yet a production or prototype CVX implementation. This ADR therefore establishes infrastructure for the testable foundation without pretending that envelope, password-mode, or browser interoperability tests already exist.

## Decision

### 1. Initial automated pipeline

The first automated pipeline will:
1. Validate the JSON Schema itself against Draft 2020-12.
2. Strictly load every vector record, rejecting duplicate JSON object keys.
3. Validate each record against the committed schema with format checking enabled.
4. Check record IDs for uniqueness across the corpus.
5. Check hexadecimal fields and basic outcome constraints.
6. Run the published AES-256-GCM primitive fixtures through Python's high-level AESGCM API.
7. Run on pushes, pull requests, and manual dispatch through GitHub Actions.

### 2. Python tooling

The initial development/test dependencies are pinned by direct version in `requirements-dev.txt`:
- `cryptography==51.0.1` for the established AES-GCM primitive API.
- `jsonschema==4.26.0` for Draft 2020-12 schema validation.

These are test/development dependencies, not a declaration that the final CVX application dependency set is approved. A complete transitive lock with hashes, dependency review, and SBOM remains future work under ADR-008.

### 3. Test behavior

The valid Wycheproof fixture must decrypt to the exact expected plaintext.

The modified-tag fixture must raise the library's authentication failure exception. The test must not return plaintext on failure.

The test runner must not print keys, plaintext, ciphertext, or other vector contents in failure summaries. Test identifiers and failure categories are sufficient.

### 4. GitHub Actions security

The workflow will:
- Use read-only repository permissions.
- Run for ordinary push and pull-request events, not `pull_request_target`.
- Pin third-party actions to full commit SHAs.
- Use a fixed Python minor version.
- Set a job timeout.
- Avoid secrets and avoid publishing artifacts.
- Run the same local scripts developers can execute.

### 5. Browser tests are a separate milestone

The current repository has no browser implementation or browser test harness. This ADR does not add a placeholder browser test that could pass without testing real code. A browser runner will be added when the browser crypto adapter and module boundaries exist. It must consume the same language-neutral fixtures.

### 6. Failure policy

Any schema error, duplicate ID, malformed record, failed primitive known-answer test, unexpected successful decryption of an invalid-tag fixture, or unexpected authentication failure in the valid fixture must fail the CI job.

The initial GitHub Actions run (#7) passed the schema/corpus validator and both AES-GCM primitive tests. The expanded suite subsequently passed in [run #48](https://github.com/ayoItzzseb/CVX-Origin/actions/runs/49473901756), including the strict Python envelope parser, serializer, and canonical transport tests. CI success is conformance evidence for these specific tests only. It is not proof of cryptographic security, formal validation, or production readiness.

## Initial repository files

- `scripts/validate_test_vectors.py`: strict corpus and schema validator.
- `tests/test_primitive_vectors.py`: AES-256-GCM known-answer and negative tests.
- `tests/test_envelope_vectors.py`: shared binary envelope, serializer, and canonical transport tests.
- `python/src/cvx_origin/envelope.py`: initial strict structural codec (see ADR-012).
- `requirements-dev.txt`: pinned direct test dependencies.
- `.github/workflows/crypto-tests.yml`: automated validation workflow.

## Consequences

### Positive
- The current published fixtures become executable checks.
- Every pull request can be checked automatically.
- The same commands run locally and in CI.
- Browser and CVX envelope tests can be added without changing the vector contract.

### Limitations
- The current AES-GCM primitive subset and the initial project-authored random-key envelope/transport structural fixtures are exercised.
- Python is the only executable test target at this stage.
- Direct dependency versions are pinned, but transitive dependency hashes and a complete lockfile remain pending.
- The initial envelope codec is structural only; it does not implement application encryption/decryption, KDF, file handling, or browser behavior.

## Required work

- [x] Add strict shared-vector validator.
- [x] Add Python AES-GCM valid and invalid fixture tests.
- [x] Pin direct test dependencies.
- [x] Add GitHub Actions workflow with read-only permissions and full-SHA action pins.
- [x] Execute the first GitHub Actions run and inspect its result (run #7 passed).
- [x] Expand CI to run the ADR-012 envelope, serializer, and transport suite (run #48 passed).
- [ ] Add a fully hashed transitive dependency lock and review its provenance.
- [ ] Add full upstream primitive-vector coverage.
- [ ] Add browser test runner when browser implementation exists.
- [x] Add initial Python structural envelope/parser, serializer, and transport tests using project-authored fixtures (ADR-012).
- [ ] Obtain independent format review and browser/cross-language parity before treating the envelope as frozen.
- [ ] Add cross-language interoperability tests.
- [ ] Add file handling and resource-limit tests.

## References

- [ADR-007: Cross-Language Compatibility and Test Vector Strategy](ADR-007-CROSS-LANGUAGE-COMPATIBILITY-AND-TEST-VECTORS.md).
- [ADR-008: Cryptographic Dependency and Software Supply-Chain Policy](ADR-008-CRYPTOGRAPHIC-DEPENDENCY-AND-SUPPLY-CHAIN-POLICY.md).
- [ADR-009: Implementation Architecture and Repository Structure](ADR-009-IMPLEMENTATION-ARCHITECTURE-AND-REPOSITORY-STRUCTURE.md).
- [ADR-010: Test Vector Schema and Validation Framework](ADR-010-TEST-VECTOR-SCHEMA-AND-VALIDATION-FRAMEWORK.md).
- [Python jsonschema documentation](https://python-jsonschema.readthedocs.io/en/stable/).
- [Python cryptography AEAD documentation](https://cryptography.io/en/stable/hazmat/primitives/aead/).
- [GitHub Actions: Building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python).

This ADR records the initial automation baseline. It does not claim that a GitHub Actions run has passed until an actual workflow run reports success.
