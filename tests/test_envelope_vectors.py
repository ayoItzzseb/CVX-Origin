"""Shared CVX envelope and transport vector tests."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python" / "src"))

from cvx_origin.envelope import (  # noqa: E402
    EnvelopeError,
    decode_transport,
    encode_transport,
    parse_envelope,
    serialize_random_key_envelope,
)

MAX_TEST_ENVELOPE_SIZE = 4096
VECTOR_ROOT = ROOT / "test-vectors"


def load_vectors(folder: str) -> list[dict]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((VECTOR_ROOT / folder).glob("*.json"))
    ]


class EnvelopeParserVectorTests(unittest.TestCase):
    def test_binary_parser_vectors(self) -> None:
        vectors = [v for v in load_vectors("envelope") if v.get("operation") == "parse"]
        self.assertTrue(vectors, "envelope parser vector corpus must not be empty")
        for vector in vectors:
            with self.subTest(vector=vector["id"]):
                raw = bytes.fromhex(vector["input"]["raw_input_hex"])
                if vector["expected"]["outcome"] == "success":
                    parsed = parse_envelope(raw, max_envelope_size=MAX_TEST_ENVELOPE_SIZE)
                    self.assertEqual(parsed.raw.hex(), vector["expected"]["envelope_hex"])
                    self.assertEqual(parsed.aad.hex(), vector["expected"]["aad_hex"])
                else:
                    with self.assertRaises(EnvelopeError):
                        parse_envelope(raw, max_envelope_size=MAX_TEST_ENVELOPE_SIZE)

    def test_configured_size_limit_is_enforced(self) -> None:
        valid = next(
            v for v in load_vectors("envelope")
            if v.get("operation") == "parse" and v["expected"]["outcome"] == "success"
        )
        raw = bytes.fromhex(valid["input"]["raw_input_hex"])
        with self.assertRaises(EnvelopeError):
            parse_envelope(raw, max_envelope_size=len(raw) - 1)

    def test_serializer_known_answer_vector(self) -> None:
        vectors = load_vectors("envelope")
        vector = next(v for v in vectors if v.get("operation") == "serialize")
        params = vector["input"]["parameters"]
        actual = serialize_random_key_envelope(
            bytes.fromhex(params["nonce_hex"]),
            bytes.fromhex(params["aead_output_hex"]),
            max_envelope_size=MAX_TEST_ENVELOPE_SIZE,
        )
        self.assertEqual(actual.hex(), vector["expected"]["envelope_hex"])

    def test_transport_size_limit_is_enforced_before_decode(self) -> None:
        text = "cvx1:" + ("A" * 100)
        with self.assertRaises(EnvelopeError):
            decode_transport(text, max_envelope_size=47)

    def test_transport_vectors(self) -> None:
        vectors = load_vectors("transport")
        self.assertTrue(vectors, "transport vector corpus must not be empty")
        for vector in vectors:
            with self.subTest(vector=vector["id"]):
                text = vector["input"]["transport_text"]
                if vector["expected"]["outcome"] == "success":
                    decoded = decode_transport(text, max_envelope_size=MAX_TEST_ENVELOPE_SIZE)
                    self.assertEqual(decoded.hex(), vector["expected"]["envelope_hex"])
                    parse_envelope(decoded, max_envelope_size=MAX_TEST_ENVELOPE_SIZE)
                    self.assertEqual(
                        encode_transport(decoded, max_envelope_size=MAX_TEST_ENVELOPE_SIZE),
                        text,
                    )
                else:
                    with self.assertRaises(EnvelopeError):
                        decode_transport(text, max_envelope_size=MAX_TEST_ENVELOPE_SIZE)


if __name__ == "__main__":
    unittest.main()
