"""SHA-256 helpers used for file-integrity verification.

A matching hash proves the recovered data is identical to the original. It is an
integrity check only; confidentiality comes from AES-GCM encryption.
"""
from __future__ import annotations

import hashlib
import hmac


def sha256_bytes(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hashes_match(first: bytes, second: bytes) -> bool:
    """Constant-time comparison of two raw digests."""
    return hmac.compare_digest(first, second)
