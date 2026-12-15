# CVX Message Format Proposal

**Status:** Draft concept  
**Applies to:** CVX-1 research  
**Version:** 0.1.0

> [!WARNING]
> This is a proposal, not a frozen interoperable format. Do not build production systems or assume cryptographic safety from this document.

## 1. Goals

The message envelope should be:
- Versioned.
- Unambiguous.
- Portable as text.
- Parseable by Python and browser implementations.
- Explicit about algorithm and KDF identifiers.
- Strictly bounded to avoid parser and resource-exhaustion problems.

## 2. Illustrative text wrapper

```text
-----BEGIN CIPHERVAULT CVX-----

Version: 1
Algorithm: CVX-1
Encoding: Base64

<BASE64_PAYLOAD>

-----END CIPHERVAULT CVX-----
```

The wrapper is for human recognition and transport. The binary payload is intended to be authoritative; duplicated header text must either be strictly checked against the payload or removed from the final format.

## 3. Binary envelope proposal

The following fields are under consideration:

| Field | Proposed size | Notes |
|---|---:|---|
| Magic | 4 bytes | Identifies the CVX envelope |
| Format version | 1 byte | Envelope version |
| Algorithm ID | 1 byte | Must identify an explicitly supported construction |
| KDF ID | 1 byte | Identifies the password KDF |
| Flags | 1 byte | Reserved; unknown flags must be rejected |
| KDF parameters | TBD | Exact encoding is not yet defined |
| Salt | TBD | Size follows the selected KDF profile |
| Nonce | TBD | Size and semantics depend on the final construction |
| Ciphertext length | TBD | Must have a fixed, specified integer encoding |
| Ciphertext | Variable | Encrypted payload |
| Authentication data | TBD | Exact tag and authenticated bytes remain unresolved |

Earlier brainstorming mentioned a 16-byte salt, 16-byte nonce, 12-byte parameter block, 8-byte big-endian ciphertext length, and 32-byte HMAC-SHA-256 tag. These values are **not approved requirements** and must not be treated as interoperable format rules.

## 4. Encoding

Base64 is the proposed initial text transport encoding. The final specification must decide whether standard Base64 or Base64url is used, whether padding is required, how whitespace is handled, and whether multiple lines are permitted.

Base64 does not provide confidentiality, authenticity, or integrity.

## 5. Parser requirements

A future parser should:
- Validate the exact magic and supported version.
- Reject unknown algorithm IDs and unsupported flags.
- Validate all lengths before allocation.
- Reject truncated and trailing data unless explicitly allowed.
- Enforce strict maximum message and KDF parameter limits.
- Reject non-canonical encodings if canonical encoding is required.
- Avoid attempting decryption when the envelope is malformed.
- Avoid revealing whether a password guess was close to correct.

## 6. Canonicalization and authentication

The final format must define the exact byte sequence authenticated by the selected integrity mechanism. Header interpretation must not permit alternate encodings of the same logical message to bypass integrity checks.

No final authentication layout is specified in this draft.

## 7. Compatibility policy

A version or algorithm identifier must never be guessed. Implementations should fail closed on unknown values and provide a clear unsupported-version message.

Any incompatible change must receive a new version identifier and documented migration guidance.
