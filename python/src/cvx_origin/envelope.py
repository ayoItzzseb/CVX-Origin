"""Strict structural codec for the draft CVX version 1 random-key envelope.

This module does not perform encryption, decryption, key generation, or KDF work.
"""

from __future__ import annotations

import base64
import binascii
import re
from dataclasses import dataclass

MAGIC = b"CVX\x00"
FORMAT_VERSION = 0x01
SUITE_AES_256_GCM = 0x01
KEY_MODE_PASSWORD = 0x01
KEY_MODE_RANDOM = 0x02
KDF_NONE = 0x00
KDF_ARGON2ID_RESERVED = 0x01
FIXED_HEADER_SIZE = 19
NONCE_SIZE = 12
TAG_SIZE = 16
TRANSPORT_PREFIX = "cvx1:"
_BASE64URL_RE = re.compile(r"^[A-Za-z0-9_-]+$")


class EnvelopeError(ValueError):
    """Safe public error for malformed or unsupported CVX envelope input."""


@dataclass(frozen=True)
class Envelope:
    """Parsed random-key envelope; all byte fields are preserved exactly."""

    raw: bytes
    nonce: bytes
    aead_output: bytes
    aad: bytes
    declared_output_length: int


def _check_max_size(max_envelope_size: int) -> None:
    if type(max_envelope_size) is not int or max_envelope_size < FIXED_HEADER_SIZE:
        raise EnvelopeError("Invalid configured envelope size limit.")


def parse_envelope(data: bytes, *, max_envelope_size: int) -> Envelope:
    """Parse a version 1 random-key envelope without performing cryptography."""
    _check_max_size(max_envelope_size)
    if not isinstance(data, bytes):
        raise EnvelopeError("Envelope input must be bytes.")
    if len(data) > max_envelope_size:
        raise EnvelopeError("Envelope exceeds the configured size limit.")
    if len(data) < FIXED_HEADER_SIZE:
        raise EnvelopeError("Envelope is shorter than the fixed header.")

    header = data[:FIXED_HEADER_SIZE]
    if header[0:4] != MAGIC:
        raise EnvelopeError("Unsupported envelope magic.")
    if header[4] != FORMAT_VERSION:
        raise EnvelopeError("Unsupported envelope version.")
    if header[5] != SUITE_AES_256_GCM:
        raise EnvelopeError("Unsupported AEAD suite.")
    if header[6] != KEY_MODE_RANDOM:
        if header[6] == KEY_MODE_PASSWORD:
            raise EnvelopeError("Password mode is unavailable.")
        raise EnvelopeError("Unsupported key mode.")
    if header[7] != KDF_NONE:
        if header[7] == KDF_ARGON2ID_RESERVED:
            raise EnvelopeError("Password KDF profile is reserved and unavailable.")
        raise EnvelopeError("Unsupported KDF profile.")
    if header[8] != 0:
        raise EnvelopeError("Unsupported envelope flags.")
    if header[9] != 0:
        raise EnvelopeError("Invalid salt length for random-key mode.")
    if header[10] != NONCE_SIZE:
        raise EnvelopeError("Invalid nonce length.")

    declared_output_length = int.from_bytes(header[11:19], "big", signed=False)
    if declared_output_length < TAG_SIZE:
        raise EnvelopeError("AEAD output is shorter than the authentication tag.")

    expected_length = FIXED_HEADER_SIZE + NONCE_SIZE + declared_output_length
    if expected_length > max_envelope_size:
        raise EnvelopeError("Envelope exceeds the configured size limit.")
    if len(data) != expected_length:
        raise EnvelopeError("Envelope length does not match its header.")

    nonce_start = FIXED_HEADER_SIZE
    nonce_end = nonce_start + NONCE_SIZE
    nonce = data[nonce_start:nonce_end]
    aead_output = data[nonce_end:]

    return Envelope(
        raw=data,
        nonce=nonce,
        aead_output=aead_output,
        aad=data[:nonce_end],
        declared_output_length=declared_output_length,
    )


def serialize_random_key_envelope(
    nonce: bytes,
    aead_output: bytes,
    *,
    max_envelope_size: int,
) -> bytes:
    """Serialize a random-key version 1 envelope; does not encrypt data."""
    _check_max_size(max_envelope_size)
    if not isinstance(nonce, bytes) or len(nonce) != NONCE_SIZE:
        raise EnvelopeError("Nonce must be exactly 12 bytes.")
    if not isinstance(aead_output, bytes) or len(aead_output) < TAG_SIZE:
        raise EnvelopeError("AEAD output must contain at least a 16-byte tag.")

    header = (
        MAGIC
        + bytes((FORMAT_VERSION, SUITE_AES_256_GCM, KEY_MODE_RANDOM, KDF_NONE, 0, 0, NONCE_SIZE))
        + len(aead_output).to_bytes(8, "big", signed=False)
    )
    result = header + nonce + aead_output
    parse_envelope(result, max_envelope_size=max_envelope_size)
    return result


def encode_transport(envelope_bytes: bytes, *, max_envelope_size: int) -> str:
    """Validate and encode a binary envelope using canonical unpadded Base64url."""
    parse_envelope(envelope_bytes, max_envelope_size=max_envelope_size)
    payload = base64.urlsafe_b64encode(envelope_bytes).decode("ascii").rstrip("=")
    return TRANSPORT_PREFIX + payload


def decode_transport(text: str, *, max_envelope_size: int) -> bytes:
    """Decode canonical cvx1: Base64url; binary structure is validated separately."""
    _check_max_size(max_envelope_size)
    if not isinstance(text, str):
        raise EnvelopeError("Transport input must be text.")
    if not text.startswith(TRANSPORT_PREFIX):
        raise EnvelopeError("Invalid transport prefix.")
    payload = text[len(TRANSPORT_PREFIX):]
    max_encoded_length = (max_envelope_size * 4 + 2) // 3
    if len(payload) > max_encoded_length:
        raise EnvelopeError("Encoded envelope exceeds the configured size limit.")
    if not payload or _BASE64URL_RE.fullmatch(payload) is None:
        raise EnvelopeError("Invalid Base64url payload.")

    # Reject impossible unpadded Base64 lengths before decoding.
    if len(payload) % 4 == 1:
        raise EnvelopeError("Invalid Base64url payload length.")

    padded = payload + ("=" * ((4 - len(payload) % 4) % 4))
    try:
        decoded = base64.b64decode(
            padded.encode("ascii"),
            altchars=b"-_",
            validate=True,
        )
    except (binascii.Error, ValueError):
        raise EnvelopeError("Invalid Base64url payload.") from None

    if len(decoded) > max_envelope_size:
        raise EnvelopeError("Decoded envelope exceeds the configured size limit.")

    canonical = base64.urlsafe_b64encode(decoded).decode("ascii").rstrip("=")
    if canonical != payload:
        raise EnvelopeError("Non-canonical Base64url encoding.")
    return decoded
