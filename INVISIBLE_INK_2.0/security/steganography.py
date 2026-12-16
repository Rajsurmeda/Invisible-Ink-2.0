"""LSB image steganography engine.

* One payload bit is written into the least significant bit of an R, G or B value.
* The 17-byte header occupies the first 136 colour values (sequential).
* Body bits are spread over the rest of the image using a deterministic
  low-discrepancy sequence derived from the header's random seed, so the
  extractor can find exactly the same positions.
* Output is always lossless PNG; the alpha channel (if any) is never modified.
"""
from __future__ import annotations

import io
import math

import numpy as np
from PIL import Image, UnidentifiedImageError

import config
from security.capacity import max_body_bytes
from security.errors import (
    CapacityError,
    CorruptedPayloadError,
    InvalidImageError,
    NoHiddenDataError,
)
from security.payload_format import (
    ENCRYPTION_OVERHEAD,
    HEADER_BITS,
    HEADER_SIZE,
    SEED_SIZE,
    build_header,
    parse_header,
)

Image.MAX_IMAGE_PIXELS = config.MAX_IMAGE_PIXELS * 2  # Pillow warns above this limit


# ------------------------------------------------------------------ images
def load_image(data: bytes, require_png: bool = False) -> Image.Image:
    """Validate and open an uploaded image from raw bytes."""
    if not data:
        raise InvalidImageError("The uploaded image file is empty.")
    if len(data) > config.MAX_IMAGE_FILE_MB * 1024 * 1024:
        raise InvalidImageError(f"The image is larger than {config.MAX_IMAGE_FILE_MB} MB.")
    try:
        probe = Image.open(io.BytesIO(data))
        image_format = probe.format
        probe.verify()  # detects truncated / damaged files
        image = Image.open(io.BytesIO(data))
        if image.width * image.height > config.MAX_IMAGE_PIXELS:
            raise InvalidImageError(
                f"The image is too large ({image.width}x{image.height}). "
                f"The limit is {config.MAX_IMAGE_PIXELS:,} pixels."
            )
        image.load()
    except InvalidImageError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise InvalidImageError("This file is not a valid, readable image.") from None
    if require_png and image_format != "PNG":
        raise InvalidImageError(
            "Only PNG images can carry hidden data reliably. JPEG and other lossy "
            "formats destroy hidden bits."
        )
    has_alpha = image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info
    return image.convert("RGBA" if has_alpha else "RGB")


def image_to_array(image: Image.Image) -> np.ndarray:
    arr = np.array(image, dtype=np.uint8)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise InvalidImageError("Unsupported image colour mode.")
    return arr


def image_to_png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


# --------------------------------------------------------------- positions
def _body_positions(seed: bytes, total_bits: int, count: int) -> np.ndarray:
    """Positions (indices into the flat RGB array) for ``count`` body bits.

    Uses ``pos_i = (a*i + b) mod m`` with ``gcd(a, m) == 1``: a permutation of
    the m available slots that is fully deterministic (independent of library
    versions) and spreads bits evenly across the image.
    """
    m = total_bits - HEADER_BITS
    if count > m:
        raise CapacityError("The payload does not fit in this image.")
    if count == 0:
        return np.empty(0, dtype=np.int64)
    seed_int = int.from_bytes(seed, "big")
    a = m // 4 + (seed_int % max(m // 2, 1))
    a = max(a, 1)
    while math.gcd(a, m) != 1:
        a += 1
    b = (seed_int >> 17) % m
    index = np.arange(count, dtype=np.int64)
    return (a * index + b) % m + HEADER_BITS


def _flat_rgb(arr: np.ndarray) -> np.ndarray:
    return np.ascontiguousarray(arr[..., :3]).reshape(-1)


def _write_payload(arr: np.ndarray, payload: bytes, seed: bytes) -> np.ndarray:
    """Return a copy of ``arr`` with the payload bits written into the LSBs."""
    height, width = arr.shape[:2]
    total_bits = width * height * 3
    body_bits_needed = (len(payload) - HEADER_SIZE) * 8
    if body_bits_needed > total_bits - HEADER_BITS:
        raise CapacityError("The payload is larger than the capacity of this image.")

    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    arr = arr.copy()  # never modify the caller's array in place
    flat = _flat_rgb(arr)
    clear = np.uint8(0xFE)
    flat[:HEADER_BITS] = (flat[:HEADER_BITS] & clear) | bits[:HEADER_BITS]
    positions = _body_positions(seed, total_bits, body_bits_needed)
    flat[positions] = (flat[positions] & clear) | bits[HEADER_BITS:]

    arr[..., :3] = flat.reshape(height, width, 3)
    return arr


# ------------------------------------------------------------ public API
def embed_payload(image: Image.Image, payload: bytes) -> Image.Image:
    """Hide a complete payload (header + body) in ``image`` and return a new image."""
    header = parse_header(payload[:HEADER_SIZE])
    if len(payload) - HEADER_SIZE != header.body_length:
        raise CorruptedPayloadError("Internal error: payload length does not match its header.")
    arr = image_to_array(image)
    stego = _write_payload(arr, payload, header.seed)
    return Image.fromarray(stego, mode="RGBA" if stego.shape[2] == 4 else "RGB")


def extract_payload(image: Image.Image) -> bytes:
    """Read the hidden payload (header + body) from an image.

    Raises ``NoHiddenDataError`` / ``CorruptedPayloadError`` if nothing valid is found.
    Never reads beyond the pixel data.
    """
    arr = image_to_array(image)
    height, width = arr.shape[:2]
    total_bits = width * height * 3
    if total_bits < HEADER_BITS:
        raise NoHiddenDataError("The image is too small to contain hidden data.")
    flat = _flat_rgb(arr)
    header_bytes = np.packbits(flat[:HEADER_BITS] & 1).tobytes()
    header = parse_header(header_bytes)

    body_bits = header.body_length * 8
    if body_bits > total_bits - HEADER_BITS:
        raise CorruptedPayloadError(
            "The hidden payload header claims more data than this image can hold. "
            "The image may have been modified."
        )
    positions = _body_positions(header.seed, total_bits, body_bits)
    body = np.packbits(flat[positions] & 1).tobytes()
    return header_bytes + body


def count_changed_values(original: Image.Image, modified: Image.Image) -> tuple[int, int]:
    """Return (changed RGB values, total RGB values) between two same-size images."""
    a = image_to_array(original)[..., :3]
    b = image_to_array(modified)[..., :3]
    return int(np.count_nonzero(a != b)), int(a.size)


# ------------------------------------- helper used by the dataset generator
def embed_random_payload_array(arr: np.ndarray, ratio: float, rng: np.random.Generator) -> np.ndarray:
    """Embed random bytes (simulating an encrypted payload) filling ``ratio`` of the
    image's LSB capacity. Used to build the AI training dataset and experiments.

    ``arr`` is an H x W x 3 (or 4) uint8 array; a modified copy is returned.
    """
    if not 0.0 < ratio <= 1.0:
        raise ValueError("ratio must be in (0, 1]")
    height, width = arr.shape[:2]
    total_bits = width * height * 3
    capacity = max_body_bytes(width, height)
    if capacity < ENCRYPTION_OVERHEAD:
        raise CapacityError("Image too small for embedding.")
    body_len = int((ratio * total_bits - HEADER_BITS) // 8)
    body_len = min(max(body_len, ENCRYPTION_OVERHEAD), capacity)
    seed = rng.bytes(SEED_SIZE)
    payload = build_header(body_len, seed) + rng.bytes(body_len)
    return _write_payload(arr, payload, seed)
