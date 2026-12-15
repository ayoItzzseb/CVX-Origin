/** Dedicated worker for the CVX ADR-013 Argon2id research profile.
 *
 * The dependency is resolved from the exact npm-installed package in the
 * isolated research harness. It is not loaded from a CDN.
 */
import { argon2id } from "./node_modules/hash-wasm/dist/index.esm.js";

const PROFILE = Object.freeze({
  iterations: 3,
  parallelism: 4,
  memorySize: 65_536,
  hashLength: 32,
  outputType: "binary",
});

let active = false;

self.addEventListener("message", async (event) => {
  const request = event.data;
  if (!request || request.type !== "derive") return;

  if (active) {
    self.postMessage({ type: "error", code: "BUSY" });
    return;
  }
  active = true;

  let password;
  let salt;
  let output;
  try {
    if (!(request.password instanceof ArrayBuffer) ||
        !(request.salt instanceof ArrayBuffer)) {
      throw new TypeError("Invalid transferred input.");
    }

    password = new Uint8Array(request.password);
    salt = new Uint8Array(request.salt);

    if (password.byteLength < 1 || password.byteLength > 1024 ||
        salt.byteLength !== 16) {
      throw new TypeError("Input outside the fixed CVX profile.");
    }

    output = await argon2id({
      password,
      salt,
      ...PROFILE,
    });

    if (!(output instanceof Uint8Array) || output.byteLength !== 32) {
      throw new Error("Unexpected KDF output.");
    }

    // Copy to an exactly-sized transferable buffer before relinquishing it.
    const result = output.slice();
    output.fill(0);
    output = null;
    self.postMessage({ type: "result", key: result.buffer }, [result.buffer]);
  } catch {
    self.postMessage({ type: "error", code: "DERIVATION_FAILED" });
  } finally {
    if (password) password.fill(0);
    if (salt) salt.fill(0);
    if (output instanceof Uint8Array) output.fill(0);
    active = false;
  }
});
