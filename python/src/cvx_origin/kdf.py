"""Fixed-profile Argon2id adapter for CVX research prototypes.

Password mode is not enabled by this module. Callers must complete the
envelope, AEAD, UI, and cross-language activation gates before exposing it.
"""

from __future__ import annotations

import threading

from cryptography.exceptions import UnsupportedAlgorithm

ARGON2_VERSION = 0x13
MEMORY_COST_KIB = 65_536
ITERATIONS = 3
LANES = 4
SALT_SIZE = 16
OUTPUT_SIZE = 32
MAX_PASSWORD_BYTES = 1_024

_KDF_LOCK = threading.Lock()


class PasswordInputError(ValueError):
    """Password input violates the fixed CVX password representation policy."""


class Argon2idUnavailableError(RuntimeError):
    """The installed cryptographic backend cannot provide Argon2id."""


class KDFBusyError(RuntimeError):
    """A derivation is already running; concurrent KDF work is refused."""


def password_to_bytes(password: str) -> bytes:
    """Convert a password to strict UTF-8 bytes under ADR-013 input rules."""
    if not isinstance(password, str):
        raise PasswordInputError("Password must be text.")
    try:
        encoded = password.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        raise PasswordInputError("Password contains invalid Unicode.") from None

    if not encoded:
        raise PasswordInputError("Password must not be empty.")
    if len(encoded) > MAX_PASSWORD_BYTES:
        raise PasswordInputError("Password exceeds the configured byte limit.")
    return encoded


def _load_argon2id():
    """Load the cryptography Argon2id implementation lazily."""
    try:
        from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
    except (ImportError, ModuleNotFoundError):
        raise Argon2idUnavailableError(
            "Argon2id is unavailable in this Python environment."
        ) from None
    return Argon2id


def check_argon2id_available() -> None:
    """Check API/backend capability without performing a memory-hard derivation."""
    argon2id = _load_argon2id()
    try:
        argon2id(
            salt=bytes(SALT_SIZE),
            length=OUTPUT_SIZE,
            iterations=ITERATIONS,
            lanes=LANES,
            memory_cost=MEMORY_COST_KIB,
        )
    except UnsupportedAlgorithm:
        raise Argon2idUnavailableError(
            "The installed cryptographic backend does not support Argon2id."
        ) from None
    except (TypeError, ValueError):
        raise Argon2idUnavailableError(
            "The installed cryptographic backend cannot initialize the CVX Argon2id profile."
        ) from None


def derive_password_key(password: str, salt: bytes) -> bytes:
    """Derive a 32-byte key using the single fixed ADR-013 Argon2id profile.

    This function deliberately refuses concurrent derivations in this process.
    It does not choose parameters from envelope data and never falls back to
    another KDF.
    """
    password_bytes = password_to_bytes(password)
    if not isinstance(salt, bytes) or len(salt) != SALT_SIZE:
        raise PasswordInputError("Salt must be exactly 16 bytes.")

    argon2id = _load_argon2id()
    if not _KDF_LOCK.acquire(blocking=False):
        raise KDFBusyError("Password derivation is busy; try again later.")

    try:
        try:
            kdf = argon2id(
                salt=salt,
                length=OUTPUT_SIZE,
                iterations=ITERATIONS,
                lanes=LANES,
                memory_cost=MEMORY_COST_KIB,
            )
            derived = kdf.derive(password_bytes)
        except UnsupportedAlgorithm:
            raise Argon2idUnavailableError(
                "The installed cryptographic backend does not support Argon2id."
            ) from None
        except MemoryError:
            raise Argon2idUnavailableError(
                "Argon2id could not complete within available memory."
            ) from None

        if not isinstance(derived, bytes) or len(derived) != OUTPUT_SIZE:
            raise Argon2idUnavailableError(
                "Argon2id returned an unexpected output length."
            )
        return derived
    finally:
        _KDF_LOCK.release()
