"""Run the published AES-GCM primitive fixtures against PyCA cryptography."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parents[1]
VECTOR_DIR = ROOT / "test-vectors" / "primitive" / "aes-gcm"


def load_vector(filename: str) -> dict:
    with (VECTOR_DIR / filename).open("r", encoding="utf-8") as handle:
        return json.load(handle)


class AESGCMVectorTests(unittest.TestCase):
    def test_valid_aes256gcm_vector_decrypts_to_expected_plaintext(self) -> None:
        vector = load_vector("wycheproof-aes256-valid-091.json")
        data = vector["input"]
        combined_ciphertext_and_tag = (
            bytes.fromhex(data["ciphertext_hex"]) + bytes.fromhex(data["tag_hex"])
        )

        plaintext = AESGCM(bytes.fromhex(data["key_hex"])).decrypt(
            bytes.fromhex(data["nonce_hex"]),
            combined_ciphertext_and_tag,
            bytes.fromhex(data["aad_hex"]),
        )

        self.assertEqual(plaintext.hex(), vector["expected"]["plaintext_hex"])

    def test_modified_tag_vector_fails_authentication(self) -> None:
        vector = load_vector("wycheproof-aes256-invalid-130.json")
        data = vector["input"]
        combined_ciphertext_and_tag = (
            bytes.fromhex(data["ciphertext_hex"]) + bytes.fromhex(data["tag_hex"])
        )

        with self.assertRaises(InvalidTag):
            AESGCM(bytes.fromhex(data["key_hex"])).decrypt(
                bytes.fromhex(data["nonce_hex"]),
                combined_ciphertext_and_tag,
                bytes.fromhex(data["aad_hex"]),
            )


if __name__ == "__main__":
    unittest.main()
