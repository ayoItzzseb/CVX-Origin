# Contributing to CVX: Origin

Thank you for taking an interest in CVX: Origin. The project is currently in its research and specification stage, so clear reasoning and careful documentation are especially valuable.

## Ways to contribute

Useful early contributions include:
- Specification and documentation reviews.
- Threat-model questions.
- Format ambiguity reports.
- References to relevant academic papers and standards.
- Test strategy proposals.
- Python and JavaScript interoperability planning.
- Cryptographic analysis from qualified reviewers.

## Before opening an issue

1. Search existing issues and discussions for the topic.
2. Use synthetic data only.
3. State whether the proposal changes the specification, message format, implementation, or documentation.
4. Explain assumptions and limitations.
5. Avoid claiming a design is secure without a precise security argument and independent analysis.

## Pull requests

- Keep changes focused.
- Explain the problem and proposed change.
- Update relevant documentation.
- Include tests for parser, serialization, and compatibility changes.
- Do not silently change a format field or algorithm identifier.
- Do not introduce a new cryptographic primitive as a drop-in replacement without a separate design proposal and review.

## Cryptographic design proposals

A proposal should include:
- The security goal and threat model.
- The assumptions it relies on.
- The expected properties.
- Known limitations and relevant attacks.
- Why the design is needed.
- How the proposal can be tested or falsified.
- Any impact on interoperability and versioning.

Novelty alone is not a reason to adopt a construction.

## Scope and safety

Do not submit real secrets, credentials, personal information, or sensitive data. Do not present experimental code as production-ready. Keep research prototypes clearly separated from established cryptographic components.

## License

A project license has not yet been selected. Until a license is added, contributors should not assume that their contributions can be redistributed under a particular license. The project maintainer should select and publish a license before accepting external code contributions.
