import test from "node:test";
import assert from "node:assert/strict";

import {
  copyAndValidateSalt,
  PasswordInputError,
  passwordToUtf8Bytes,
} from "./argon2id.mjs";

test("encodes ASCII and multibyte text as strict UTF-8", () => {
  assert.deepEqual(passwordToUtf8Bytes("cvx-test"), new TextEncoder().encode("cvx-test"));
  assert.deepEqual(passwordToUtf8Bytes("π🔐"), new TextEncoder().encode("π🔐"));
});

test("rejects an empty password", () => {
  assert.throws(() => passwordToUtf8Bytes(""), PasswordInputError);
});

test("rejects unpaired high and low surrogates before TextEncoder replacement", () => {
  assert.throws(() => passwordToUtf8Bytes("\ud800"), PasswordInputError);
  assert.throws(() => passwordToUtf8Bytes("\udc00"), PasswordInputError);
});

test("accepts exactly 1,024 UTF-8 bytes", () => {
  assert.equal(passwordToUtf8Bytes("a".repeat(1024)).byteLength, 1024);
  assert.equal(passwordToUtf8Bytes("é".repeat(512)).byteLength, 1024);
});

test("rejects passwords above the UTF-8 byte limit", () => {
  assert.throws(() => passwordToUtf8Bytes("a".repeat(1025)), PasswordInputError);
  assert.throws(() => passwordToUtf8Bytes("é".repeat(513)), PasswordInputError);
});

test("requires an exact 16-byte Uint8Array salt and returns a copy", () => {
  const original = Uint8Array.from({ length: 16 }, (_, index) => index);
  const copy = copyAndValidateSalt(original);
  assert.deepEqual(copy, original);
  assert.notEqual(copy, original);
  assert.throws(() => copyAndValidateSalt(new Uint8Array(15)), PasswordInputError);
  assert.throws(() => copyAndValidateSalt(new Uint8Array(17)), PasswordInputError);
  assert.throws(() => copyAndValidateSalt(new ArrayBuffer(16)), PasswordInputError);
});
