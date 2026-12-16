"""Binary format of the payload embedded in an image.

Layout (all integers big-endian)::

    +--------+---------+-------------+-----------+--------------------------+
    | MAGIC  | VERSION | BODY LENGTH | POSITION  | BODY                     |
    | 4 byte | 1 byte  | 4 bytes     | SEED 8 b  | salt|nonce|ciphertext|tag |
    +--------+---------+-------------+-----------+--------------------------+
    |<------------- header (17 bytes) ---------->|

The 17-byte header is written into the first 136 least-significant bits of
the image.  The body bits are written to positions spread over the rest of the
image; the 8-byte seed in the header determines those positions.  The header is
also used as AES-GCM "associated data", so any change to it is detected.
"""
from __future__ import annotations

import os
import struct
from dataclasses import dataclass

import config
from security.errors import CorruptedPayloadError, NoHiddenDataError

MAGIC = b"IINK"
VERSION = 1
SEED_SIZE = 8
_HEADER = struct.Struct(">4sBI8s")
HEADER_SIZE = _HEADER.size          # 17 bytes
HEADER_BITS = HEADER_SIZE * 8       # 136 bits
# salt + nonce + GCM tag: the smallest possible body (empty plaintext)
ENCRYPTION_OVERHEAD = config.SALT_SIZE + config.NONCE_SIZE + config.TAG_SIZE
MAX_BODY_LENGTH = (config.MAX_HIDDEN_DATA_MB * 1024 * 1024) + 1024 * 1024


@dataclass(frozen=True)
class PayloadHeader:
    version: int
    body_length: int
    seed: bytes


def build_header(body_length: int, seed: bytes | None = None) -> bytes:
    """Create a header for a body of ``body_length`` bytes."""
    if seed is None:
        seed = os.urandom(SEED_SIZE)
    if len(seed) != SEED_SIZE:
        raise ValueError("seed must be 8 bytes")
    return _HEADER.pack(MAGIC, VERSION, body_length, seed)


def parse_header(raw: bytes) -> PayloadHeader:
    """Validate and decode a header read from an image."""
    if len(raw) < HEADER_SIZE:
        raise NoHiddenDataError("The image is too small to contain hidden data.")
    magic, version, body_length, seed = _HEADER.unpack(raw[:HEADER_SIZE])
    if magic != MAGIC:
        raise NoHiddenDataError(
            "No Invisible Ink data was found in this image. It may not contain a hidden "
            "payload, or the image was edited, resized or re-compressed after hiding."
        )
    if version != VERSION:
        raise CorruptedPayloadError(
            f"Unsupported payload version ({version}). This application reads version {VERSION}."
        )
    if body_length < ENCRYPTION_OVERHEAD or body_length > MAX_BODY_LENGTH:
        raise CorruptedPayloadError("The hidden payload header is damaged (invalid length).")
    return PayloadHeader(version=version, body_length=body_length, seed=seed)
