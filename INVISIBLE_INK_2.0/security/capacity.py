"""Image capacity calculation for LSB embedding.

One bit is stored in the least significant bit of each R, G and B value, so an
image holds ``width * height * 3`` bits (alpha is never modified).
"""
from __future__ import annotations

from dataclasses import dataclass

from security.encryption import encrypted_size
from security.payload_format import ENCRYPTION_OVERHEAD, HEADER_BITS, HEADER_SIZE

CHANNELS_USED = 3


def total_lsb_bits(width: int, height: int) -> int:
    return width * height * CHANNELS_USED


def max_body_bytes(width: int, height: int) -> int:
    """Largest encrypted body (salt+nonce+ciphertext+tag) the image can carry."""
    return max((total_lsb_bits(width, height) - HEADER_BITS) // 8, 0)


@dataclass(frozen=True)
class CapacityReport:
    width: int
    height: int
    total_bits: int
    capacity_bytes: int       # max encrypted body size
    package_bytes: int        # size of the data to hide (before encryption)
    required_bytes: int       # encrypted body size actually needed
    remaining_bytes: int      # capacity_bytes - required_bytes (negative if too big)
    usage_percent: float
    fits: bool

    @property
    def max_package_bytes(self) -> int:
        """Largest plaintext package that would still fit."""
        return max(self.capacity_bytes - ENCRYPTION_OVERHEAD, 0)

    @property
    def total_embedded_bytes(self) -> int:
        """Header + body: everything written into the pixels."""
        return self.required_bytes + HEADER_SIZE


def build_capacity_report(width: int, height: int, package_bytes: int) -> CapacityReport:
    capacity = max_body_bytes(width, height)
    required = encrypted_size(package_bytes) - HEADER_SIZE
    usage = (required / capacity * 100.0) if capacity else 100.0
    return CapacityReport(
        width=width,
        height=height,
        total_bits=total_lsb_bits(width, height),
        capacity_bytes=capacity,
        package_bytes=package_bytes,
        required_bytes=required,
        remaining_bytes=capacity - required,
        usage_percent=usage,
        fits=required <= capacity,
    )
