# AES-GCM primitive fixtures

The initial records in this directory are adapted without changing cryptographic inputs or expected outputs from Project Wycheproof's AES-GCM corpus.

## Upstream source

- Project: [C2SP Project Wycheproof](https://github.com/C2SP/wycheproof)
- File: [testvectors_v1/aes_gcm_test.json](https://github.com/C2SP/wycheproof/blob/cb2308fa39a7451e03405ef4796d62dc9924d82d/testvectors_v1/aes_gcm_test.json)
- Immutable upstream commit: `cb2308fa39a7451e03405ef4796d62dc9924d82d`
- Upstream file blob SHA: `223f53cad33d78013ed635d94889836c036e1d58`
- Upstream corpus format: `aead_test_schema_v1.json`
- Upstream source metadata in selected groups: `google-wycheproof`, version `0.9rc5`
- License: Apache License 2.0 (see upstream repository LICENSE).

## Included cases

- `wycheproof-aes256-valid-091.json`: valid AES-GCM test, 256-bit key, 96-bit IV, 128-bit tag, upstream test case 91.
- `wycheproof-aes256-invalid-130.json`: invalid AES-GCM test with a modified authentication tag, 256-bit key, 96-bit IV, 128-bit tag, upstream test case 130.

The records are normalized into the CVX schema. The original key, IV, AAD, plaintext, ciphertext, tag, and validity classification are preserved. The original upstream file and immutable commit remain the authoritative source.

These are primitive-level tests only. They do not test the CVX envelope, password KDF, nonce lifecycle policy, or full application.
