# Security Policy

## Threat model

The project's initial threat model is documented in [THREAT-MODEL.md](THREAT-MODEL.md). It defines research objectives and exclusions; it does not establish that CVX-1 meets them.

## Current security status

CVX: Origin is an experimental cryptography research project. CVX-1 is not a completed cipher and has no established security level.

**Do not use CVX prototypes to protect sensitive information.** Do not use them for passwords, authentication tokens, private keys, financial information, confidential files, or private communications.

The project does not claim that CVX is secure, unbreakable, military-grade, or suitable for production.

## Supported versions

There are currently no production-supported CVX releases.

| Version | Status |
|---|---|
| 0.1.x | Research documentation only |
| Future prototypes | Experimental; not for sensitive data |
| 1.0.0 | Not released; subject to review and release criteria |

## Reporting a potential issue

Please do not publish secrets, personal data, passwords, private keys, or sensitive proof-of-concept material in a public issue.

For a suspected vulnerability in a future implementation, use GitHub's private vulnerability reporting feature if it is enabled for this repository. If private reporting is unavailable, contact the repository maintainer through a verified GitHub contact channel and request a private reporting route before sharing technical details.

Public issues are appropriate for non-sensitive documentation corrections, general design questions, and non-exploitable research discussion.

## What to include in a report

Where safe to share privately, include:
- Affected commit, version, or file.
- A concise description of the suspected issue.
- Preconditions and impact.
- Reproduction steps using synthetic test data only.
- Any proposed mitigation.
- Whether the issue affects the specification, format, Python implementation, or browser implementation.

## Security review policy

The project will:
- Treat cryptographic claims as hypotheses until supported by analysis.
- Document known limitations.
- Publish design changes and relevant review findings.
- Avoid hiding weaknesses behind proprietary or secret design details.
- Keep established, reviewed cryptography available for real security use.
- Avoid releasing a stable version solely because tests pass.

## Safe use of established cryptography

For real confidentiality needs, use established, independently reviewed cryptographic implementations and authenticated-encryption constructions with appropriate key management. Do not substitute an experimental CVX prototype.
