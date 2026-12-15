/** Browser-side fixed-profile Argon2id adapter prototype.
 *
 * Research-only. Password mode is not enabled. The worker dependency has not
 * been admitted to the application or lockfile.
 */

export const MAX_PASSWORD_BYTES = 1024;
export const SALT_BYTES = 16;
export const DERIVED_KEY_BYTES = 32;

let derivationActive = false;

export class PasswordInputError extends TypeError {}
export class Argon2idUnavailableError extends Error {}
export class KDFBusyError extends Error {}

function hasUnpairedSurrogate(value) {
  for (let i = 0; i < value.length; i += 1) {
    const code = value.charCodeAt(i);
    if (code >= 0xd800 && code <= 0xdbff) {
      const next = value.charCodeAt(i + 1);
      if (!(next >= 0xdc00 && next <= 0xdfff)) return true;
      i += 1;
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      return true;
    }
  }
  return false;
}

export function passwordToUtf8Bytes(password) {
  if (typeof password !== "string") {
    throw new PasswordInputError("Password must be text.");
  }
  if (password.length === 0) {
    throw new PasswordInputError("Password must not be empty.");
  }
  if (hasUnpairedSurrogate(password)) {
    throw new PasswordInputError("Password contains invalid Unicode.");
  }

  const bytes = new TextEncoder().encode(password);
  if (bytes.length > MAX_PASSWORD_BYTES) {
    bytes.fill(0);
    throw new PasswordInputError("Password exceeds the configured byte limit.");
  }
  if (bytes.length === 0) {
    throw new PasswordInputError("Password must not be empty.");
  }
  return bytes;
}

export function copyAndValidateSalt(salt) {
  if (!(salt instanceof Uint8Array) || salt.byteLength !== SALT_BYTES) {
    throw new PasswordInputError("Salt must be exactly 16 bytes.");
  }
  return salt.slice();
}

/**
 * Derive a 32-byte key in a one-shot module Worker.
 * This prototype is not wired to the CVX envelope or encryption UI.
 */
export function derivePasswordKey(password, salt, options = {}) {
  if (derivationActive) {
    return Promise.reject(new KDFBusyError("A password derivation is already active."));
  }

  let passwordBytes;
  let saltCopy;
  try {
    passwordBytes = passwordToUtf8Bytes(password);
    saltCopy = copyAndValidateSalt(salt);
  } catch (error) {
    return Promise.reject(error);
  }

  const signal = options?.signal;
  if (signal && signal.aborted) {
    passwordBytes.fill(0);
    saltCopy.fill(0);
    return Promise.reject(new DOMException("The operation was aborted.", "AbortError"));
  }

  if (typeof Worker === "undefined") {
    passwordBytes.fill(0);
    saltCopy.fill(0);
    return Promise.reject(
      new Argon2idUnavailableError("Web Workers are unavailable in this environment."),
    );
  }

  derivationActive = true;
  let worker;
  try {
    worker = new Worker(new URL("./argon2id.worker.mjs", import.meta.url), {
      type: "module",
      name: "cvx-argon2id-research",
    });
  } catch {
    derivationActive = false;
    passwordBytes.fill(0);
    saltCopy.fill(0);
    return Promise.reject(
      new Argon2idUnavailableError("The Argon2id worker could not be created."),
    );
  }

  return new Promise((resolve, reject) => {
    let settled = false;

    const cleanup = () => {
      if (signal) signal.removeEventListener("abort", onAbort);
      worker.terminate();
      derivationActive = false;
    };

    const finish = (callback, value) => {
      if (settled) return;
      settled = true;
      cleanup();
      callback(value);
    };

    const onAbort = () => {
      finish(
        reject,
        new DOMException("The operation was aborted.", "AbortError"),
      );
    };

    worker.addEventListener("message", (event) => {
      const data = event.data;
      if (!data || data.type !== "result" || !(data.key instanceof ArrayBuffer)) {
        if (data?.type === "error") {
          finish(
            reject,
            new Argon2idUnavailableError("Argon2id derivation failed."),
          );
        } else {
          finish(
            reject,
            new Argon2idUnavailableError("The Argon2id worker returned an invalid response."),
          );
        }
        return;
      }

      const key = new Uint8Array(data.key);
      if (key.byteLength !== DERIVED_KEY_BYTES) {
        key.fill(0);
        finish(
          reject,
          new Argon2idUnavailableError("Argon2id returned an unexpected output length."),
        );
        return;
      }
      finish(resolve, key);
    });

    worker.addEventListener("error", () => {
      finish(
        reject,
        new Argon2idUnavailableError("The Argon2id worker failed."),
      );
    });

    worker.addEventListener("messageerror", () => {
      finish(
        reject,
        new Argon2idUnavailableError("The Argon2id worker message could not be decoded."),
      );
    });

    if (signal) {
      signal.addEventListener("abort", onAbort, { once: true });
      // Close the race between the initial aborted check and listener setup.
      if (signal.aborted) {
        onAbort();
        return;
      }
    }

    try {
      worker.postMessage(
        {
          type: "derive",
          password: passwordBytes.buffer,
          salt: saltCopy.buffer,
        },
        [passwordBytes.buffer, saltCopy.buffer],
      );
    } catch {
      // If postMessage failed before transfer, these buffers remain attached.
      // If transfer already occurred, the views are detached and fill may throw.
      try { passwordBytes.fill(0); } catch {}
      try { saltCopy.fill(0); } catch {}
      finish(
        reject,
        new Argon2idUnavailableError("The Argon2id request could not be sent."),
      );
    }
  });
}
