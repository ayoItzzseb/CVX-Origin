"""Tests for the fixed ADR-013 Argon2id Python adapter."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python" / "src"))

from cryptography.exceptions import UnsupportedAlgorithm  # noqa: E402

from cvx_origin import kdf  # noqa: E402


VECTOR_ROOT = ROOT / "test-vectors" / "kdf"


def load_vectors() -> list[dict]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(VECTOR_ROOT.glob("*.json"))
    ]


class PasswordInputTests(unittest.TestCase):
    def test_ascii_and_multibyte_utf8(self) -> None:
        self.assertEqual(kdf.password_to_bytes("cvx-test"), b"cvx-test")
        self.assertEqual(kdf.password_to_bytes("π🔐"), "π🔐".encode("utf-8"))

    def test_empty_password_rejected(self) -> None:
        with self.assertRaises(kdf.PasswordInputError):
            kdf.password_to_bytes("")

    def test_invalid_surrogate_rejected(self) -> None:
        with self.assertRaises(kdf.PasswordInputError):
            kdf.password_to_bytes("\ud800")

    def test_exact_byte_limit_accepted(self) -> None:
        self.assertEqual(len(kdf.password_to_bytes("a" * 1024)), 1024)

    def test_over_byte_limit_rejected(self) -> None:
        with self.assertRaises(kdf.PasswordInputError):
            kdf.password_to_bytes("a" * 1025)

    def test_multibyte_limit_is_measured_in_bytes(self) -> None:
        self.assertEqual(len(kdf.password_to_bytes("é" * 512)), 1024)
        with self.assertRaises(kdf.PasswordInputError):
            kdf.password_to_bytes("é" * 513)

    def test_salt_must_be_exactly_sixteen_bytes(self) -> None:
        with self.assertRaises(kdf.PasswordInputError):
            kdf.derive_password_key("password", b"short")


class Argon2idVectorTests(unittest.TestCase):
    def test_fixed_profile_known_answer_vectors(self) -> None:
        vectors = load_vectors()
        self.assertTrue(vectors, "Argon2id vector corpus must not be empty")
        for vector in vectors:
            with self.subTest(vector=vector["id"]):
                params = vector["input"]["parameters"]
                self.assertEqual(params["version"], kdf.ARGON2_VERSION)
                self.assertEqual(params["memory_cost_kib"], kdf.MEMORY_COST_KIB)
                self.assertEqual(params["iterations"], kdf.ITERATIONS)
                self.assertEqual(params["lanes"], kdf.LANES)
                password = bytes.fromhex(vector["input"]["password_utf8_hex"]).decode("utf-8")
                salt = bytes.fromhex(vector["input"]["salt_hex"])
                actual = kdf.derive_password_key(password, salt)
                self.assertEqual(actual.hex(), vector["expected"]["derived_key_hex"])

    def test_unavailable_backend_fails_closed(self) -> None:
        class UnsupportedArgon2id:
            def __init__(self, **kwargs):
                raise UnsupportedAlgorithm("not supported")

        with mock.patch.object(kdf, "_load_argon2id", return_value=UnsupportedArgon2id):
            with self.assertRaises(kdf.Argon2idUnavailableError):
                kdf.derive_password_key("password", bytes(range(16)))

    def test_no_concurrent_derivation_is_started(self) -> None:
        self.assertTrue(kdf._KDF_LOCK.acquire(blocking=False))
        try:
            with self.assertRaises(kdf.KDFBusyError):
                kdf.derive_password_key("password", bytes(range(16)))
        finally:
            kdf._KDF_LOCK.release()

    def test_capability_check_does_not_run_derivation(self) -> None:
        class ConstructorOnly:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

            def derive(self, password):
                raise AssertionError("capability check must not derive")

        with mock.patch.object(kdf, "_load_argon2id", return_value=ConstructorOnly):
            kdf.check_argon2id_available()


if __name__ == "__main__":
    unittest.main()
