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
