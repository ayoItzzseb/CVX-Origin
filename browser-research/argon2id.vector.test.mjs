import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { argon2id } from "hash-wasm";

const fixtureUrl = new URL("../../test-vectors/kdf/argon2id-adr013-cvx-independent-cross-check.json", import.meta.url);
const fixture = JSON.parse(await readFile(fixtureUrl, "utf8"));

function fromHex(value) {
  return Uint8Array.from(value.match(/.{2}/g), (pair) => Number.parseInt(pair, 16));
}

function toHex(value) {
  return Array.from(value, (byte) => byte.toString(16).padStart(2, "0")).join("");
}

test("hash-wasm matches the shared ADR-013 Argon2id vector", async () => {
  const password = fromHex(fixture.input.password_utf8_hex);
  const salt = fromHex(fixture.input.salt_hex);
  const p = fixture.input.parameters;

  const derived = await argon2id({
    password,
    salt,
    iterations: p.iterations,
    parallelism: p.lanes,
    memorySize: p.memory_cost_kib,
    hashLength: p.output_length,
    outputType: "binary",
  });

  assert.ok(derived instanceof Uint8Array);
  assert.equal(derived.byteLength, p.output_length);
  assert.equal(toHex(derived), fixture.expected.derived_key_hex);
  derived.fill(0);
  password.fill(0);
  salt.fill(0);
});
