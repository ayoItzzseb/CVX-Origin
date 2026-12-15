# ADR-006: File Handling and Streaming Design

**Status:** Accepted research direction; implementation and format freeze pending validation  
**Version:** 1.0  
**Date:** 2026-12-15

## Context

CVX is intended to support both text messages and files across Python and a standalone browser implementation. The current practical prototype direction uses AES-256-GCM through Python's maintained cryptography package and the browser Web Crypto API. The version 1 envelope in ADR-005 describes one AEAD output, but does not define a large-file streaming format.

File encryption adds requirements beyond reading bytes and calling an AEAD API. Implementations must manage memory, cancellation, output files, metadata, truncation, partial writes, and the difference between authenticating an individual streaming segment and successfully authenticating the complete file.

The project must not invent a casual chunk format around AES-GCM. Segment ordering, final-segment signaling, nonce/key derivation, truncation detection, and cross-file separation are cryptographic protocol details.

## Decision

### 1. Initial file prototype: bounded, single-shot AEAD only

The first practical file prototype will use the existing single-object AES-256-GCM profile and treat the complete file as one plaintext input to one AEAD operation.

- The input is processed as raw bytes. File contents must never pass through text decoding, newline conversion, Unicode normalization, or other lossy transformations.
- The implementation must establish a conservative maximum input size before enabling file encryption.
- The maximum must be selected through browser and Python memory/performance testing, including the additional memory required for ciphertext, Base64url transport, and UI/runtime overhead.
- No numeric maximum is approved by this ADR. Implementations must reject files above their configured limit before reading the entire file or starting expensive cryptographic work.
- The same documented limit and behavior must be used by both implementations for a given profile.
- If the runtime cannot process the file within the approved bound, the operation must fail clearly rather than silently switching formats or weakening authentication.

This is a prototype scope restriction, not a claim that single-shot encryption is suitable for arbitrarily large files.

### 2. No custom chunked AES-GCM format

CVX will not define its own segmented or chunked AES-GCM file construction in this phase.

A future streaming design must use a reviewed Streaming AEAD construction and a maintained implementation whose security properties, format, lifecycle, and language/runtime support have been evaluated. The design must authenticate segment position and boundaries, distinguish the final segment, detect truncation, prevent segment reordering or cross-file substitution, and define associated-data behavior.

Google Tink documents Streaming AEAD as a construction for large files and streams, with segments bound to their position and ciphertexts not safely modifiable by simple segment replacement. Its documentation also demonstrates that support and integration must be checked per language. This is a research candidate, not an adopted CVX dependency or a claim that browser/Python interoperability is already available.

No streaming suite ID, segment size, wire format, key derivation profile, or library dependency is selected here. Such a choice requires a separate ADR and cross-language validation.

### 3. Decryption output is staged until completion

For the initial single-shot profile, the implementation must not expose or publish plaintext unless AEAD authentication succeeds.

For any future streaming profile, successful authentication of an individual segment is not by itself permission to publish an incomplete output file. The implementation must stage decrypted bytes in a temporary destination and publish the completed file only after the streaming API reports successful end-of-stream/finalization and all required integrity checks pass. Truncation, malformed finalization, authentication failure, cancellation, or I/O failure must leave no published partial plaintext.

Temporary output handling must:
- Use a newly created, application-controlled temporary file in an appropriate destination.
- Avoid overwriting an existing user file without explicit confirmation.
- Use an atomic finalization/rename operation where the platform supports it.
- Remove incomplete temporary output on failure or cancellation, while acknowledging that secure erasure cannot be guaranteed on modern storage.
- Avoid logging plaintext, passwords, keys, or sensitive file contents.

### 4. File names and metadata

File names, paths, timestamps, and other descriptive metadata are not trusted merely because they accompany a ciphertext.

- The initial format does not embed a path or instruct the receiver where to write a file.
- A suggested output name must be treated as untrusted display metadata and sanitized by the receiving application.
- Never concatenate an untrusted filename with a destination path or allow path separators, drive prefixes, traversal components, or reserved device names to control the output location.
- If future metadata is serialized into an envelope, its exact bytes and confidentiality/integrity properties must be specified. Metadata requiring integrity must be included in authenticated data or otherwise authenticated by the selected construction.
- Associated data is authenticated but not encrypted; do not put confidential filenames or private metadata there.

### 5. Resource and error handling

Implementations must:
- Check file size and configured limits before allocation or expensive work.
- Use bounded reads and writes wherever the chosen API permits.
- Handle short reads, short writes, I/O errors, disk-full conditions, cancellation, and user-selected input/output collisions.
- Avoid unbounded allocation based on attacker-controlled envelope lengths.
- Reject malformed or oversized envelopes before cryptographic processing.
- Use a consistent, non-secret-revealing user-facing failure result for authentication errors.
- Never treat a partially written ciphertext or plaintext file as a successful result.
- Keep temporary files and output destinations separate from the source file unless an explicit safe workflow is designed.

## Consequences

### Positive

- The first file implementation stays aligned with the already proposed one-shot AES-256-GCM envelope.
- The project avoids inventing a security-critical chunk protocol.
- Memory limits become explicit and testable rather than assumed.
- Output staging reduces the risk of leaving users with incomplete plaintext after failed decryption.
- Python and browser implementations can share a simpler initial behavior while streaming research continues separately.

### Trade-offs

- Large files may be rejected by the initial prototype.
- Single-shot APIs may require substantial memory for input and output buffers.
- Browser and Python limits may be lower than users expect.
- Atomic file replacement and temporary-file behavior vary by operating system and browser capabilities.
- A future streaming format may require a new format version and distinct suite identifier rather than extending version 1 informally.

## Required work before implementation freeze

- Benchmark peak memory and processing time in supported browser and Python environments.
- Select and document a conservative maximum file size based on measurements.
- Verify that file bytes are preserved exactly, including empty files and binary data.
- Test malformed and oversized envelopes, truncation, trailing data, and authentication failures.
- Verify no plaintext output is published after failed authentication.
- Test cancellation, short I/O, disk-full behavior, temporary-file cleanup, and output-name collisions.
- Review filename sanitization and path handling on each supported platform.
- Publish cross-language test vectors for file payloads.
- If streaming becomes necessary, compare maintained Streaming AEAD implementations for both target environments and obtain specialist review before selecting a format or dependency.

## Rejected alternatives

### Custom chunked AES-GCM

Rejected for now because a correct streaming authenticated-encryption protocol requires careful key/nonce derivation, segment binding, finalization, truncation handling, and misuse analysis. Ad hoc chunking would add a large security-critical protocol surface.

### Unbounded single-shot file encryption

Rejected because browser and desktop runtimes have finite memory, and envelope lengths are untrusted input. The implementation must have an explicit, measured bound.

### Immediate adoption of a streaming library

Deferred because this project has not yet established a maintained implementation with the required browser and Python support, dependency provenance, compatible formats, and review evidence.

## References

- Google Tink, [Encrypt large files or data streams](https://developers.google.com/tink/encrypt-large-files-or-data-streams): Streaming AEAD use cases, segment binding, and implementation examples.
- Google Tink, [Streaming AEAD](https://developers.google.com/tink/streaming-aead): construction properties, associated-data considerations, and key-type discussion.
- Google Tink, [Wire format](https://developers.google.com/tink/wire-format): format details for supported primitives.
- [ADR-002: Practical AEAD and Implementation Baseline](ADR-002-AEAD-IMPLEMENTATION-BASELINE.md).
- [ADR-003: Password Derivation and Key Management](ADR-003-PASSWORD-KDF-AND-KEY-MANAGEMENT.md).
- [ADR-004: Nonce Lifecycle and Per-Key Usage](ADR-004-NONCE-LIFECYCLE.md).
- [ADR-005: CVX Message Envelope Format](ADR-005-MESSAGE-ENVELOPE-FORMAT.md).
- [CVX-1 Threat Model](THREAT-MODEL.md).

This ADR records a conservative research direction. It does not certify CVX, approve a production implementation, or establish that any prototype is safe for sensitive data.
