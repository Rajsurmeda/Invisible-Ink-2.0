"""Password-based AES-256-GCM decryption."""
from __future__ import annotations

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

import config
from security.encryption import derive_key
from security.errors import CorruptedPayloadError, InvalidInputError, WrongPasswordError
from security.payload_format import HEADER_SIZE, parse_header


def decrypt_payload(payload: bytes, password: str) -> bytes:
    """Decrypt a complete payload (header + body) and return the plaintext package."""
    if not password:
        raise InvalidInputError("Please enter the password.")
    header = parse_header(payload[:HEADER_SIZE])
    body = payload[HEADER_SIZE:]
    if len(body) != header.body_length:
        raise CorruptedPayloadError("The hidden payload is incomplete or damaged.")

    salt = body[: config.SALT_SIZE]
    nonce = body[config.SALT_SIZE : config.SALT_SIZE + config.NONCE_SIZE]
    ciphertext = body[config.SALT_SIZE + config.NONCE_SIZE :]
    key = derive_key(password, salt)
    try:
        return AESGCM(key).decrypt(nonce, ciphertext, payload[:HEADER_SIZE])
    except InvalidTag:
        raise WrongPasswordError(
            "Decryption failed. The password is incorrect, or the image/hidden data "
            "was modified after hiding (authentication check failed)."
        ) from None
