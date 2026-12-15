# hash-wasm 4.13.0 third-party notice

The isolated CVX browser-research harness uses hash-wasm 4.13.0 as a development-only dependency for compatibility testing.

Upstream project: https://github.com/Daninet/hash-wasm
Package: https://www.npmjs.com/package/hash-wasm/v/4.13.0
License declared by package metadata: MIT
Package registry tarball:
https://registry.npmjs.org/hash-wasm/-/hash-wasm-4.13.0.tgz

Integrity recorded in the npm lockfile:
sha512-GrWl7wsV46fKIXQZB5ebskLZLAmKL6d9RS0fspCxDeQyjoNu1AfTJTMLPOJyfzaQm0ldFiwFN21/w+sE/kgEFQ==

The same package URL and SHA-512 integrity value were independently corroborated against multiple public lockfiles. This corroboration is not a substitute for downloading and hashing the registry tarball in a controlled environment.

The upstream LICENSE file declares the MIT License, copyright (c) 2020 Dani Biró. It also explicitly warns that embedded C implementations may carry other permissive licenses and lists upstream contributors. The full embedded-source attribution audit remains open; this notice does not claim that every embedded component has been separately cleared for redistribution.

No hash-wasm source or binary is copied into the CVX repository. npm installs the exact package into this isolated research harness only. It is not yet a production application dependency and does not enable password mode.

## Integrity corroboration

The exact tarball URL and SHA-512 value are also present in multiple independently maintained public lockfiles:

- https://github.com/requarks/wiki/blob/da7436eba3ff6fcfb9e1ef6e40d30c0b8287391d/frontend/package-lock.json
- https://github.com/altcha-org/altcha/blob/9139b1d851633ee942743789724d8b849df6fc44/package-lock.json
- https://github.com/WoltLab/WCF/blob/5992cad8aa323589c64fc0a988b260f9a180905f/package-lock.json
- https://github.com/box/box-node-sdk/blob/a1ff5cda94b14244e0152d8be42293a554003484/package-lock.json

The committed lockfile makes npm verify this digest during `npm ci`. CVX has not independently downloaded the tarball and recomputed the digest in a separate controlled audit environment. The upstream MIT license also cautions that embedded C implementations may carry other permissive licenses; a complete per-component attribution audit remains open.
