import { derivePasswordKey } from "./argon2id.mjs";

const status = document.querySelector("#status");

function fromHex(value) {
  return Uint8Array.from(value.match(/.{2}/g), (pair) => Number.parseInt(pair, 16));
}

function toHex(value) {
  return Array.from(value, (byte) => byte.toString(16).padStart(2, "0")).join("");
}

try {
  const response = await fetch("/test-vectors/kdf/argon2id-adr013-cvx-independent-cross-check.json", {
    cache: "no-store",
  });
  if (!response.ok) throw new Error("Could not load the shared KDF vector.");
  const fixture = await response.json();
  const passwordBytes = fromHex(fixture.input.password_utf8_hex);
  const password = new TextDecoder("utf-8", { fatal: true }).decode(passwordBytes);
  const salt = fromHex(fixture.input.salt_hex);
  const key = await derivePasswordKey(password, salt);
  const actual = toHex(key);
  key.fill(0);
  passwordBytes.fill(0);
  salt.fill(0);

  if (actual !== fixture.expected.derived_key_hex) {
    throw new Error("Browser Worker output did not match the shared vector.");
  }

  status.dataset.status = "passed";
  status.textContent = "PASS: browser module Worker matched the shared ADR-013 Argon2id vector.";
  document.title = "CVX_BROWSER_TEST_PASS";
} catch {
  status.dataset.status = "failed";
  status.textContent = "FAIL: browser Worker test did not complete successfully.";
  document.title = "CVX_BROWSER_TEST_FAIL";
}
