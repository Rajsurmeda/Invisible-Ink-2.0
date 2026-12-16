"""Password-based AES-256-GCM encryption."""
from __future__ import annotations

import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

import config
from security.errors import InvalidInputError
from security.payload_format import ENCRYPTION_OVERHEAD, HEADER_SIZE, build_header


def validate_password(password: str) -> None:
    if not isinstance(password, str) or len(password) < config.MIN_PASSWORD_LENGTH:
        raise InvalidInputError(
            f"The password must be at least {config.MIN_PASSWORD_LENGTH} characters long."
        )


def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 256-bit key from the password with Scrypt (never stored)."""
    kdf = Scrypt(salt=salt, length=32, n=config.SCRYPT_N, r=config.SCRYPT_R, p=config.SCRYPT_P)
    return kdf.derive(password.encode("utf-8"))


def encrypted_size(package_length: int) -> int:
    """Size in bytes of the full embedded payload for a package of this size."""
    return HEADER_SIZE + ENCRYPTION_OVERHEAD + package_length


def encrypt_package(package: bytes, password: str) -> bytes:
    """Encrypt ``package`` and return the complete payload (header + body).

    A fresh random salt and nonce are generated on every call. The header is
    authenticated as associated data.
    """
    validate_password(password)
    header = build_header(ENCRYPTION_OVERHEAD + len(package))
    salt = os.urandom(config.SALT_SIZE)
    nonce = os.urandom(config.NONCE_SIZE)
    key = derive_key(password, salt)
    ciphertext = AESGCM(key).encrypt(nonce, package, header)  # ciphertext || tag
    return header + salt + nonce + ciphertext
