"""Shared fixtures. All images here are synthetic and only used for software tests."""
import io

import numpy as np
import pytest
from PIL import Image


def synthetic_image_array(seed: int, size: int = 128) -> np.ndarray:
    """Smooth gradient + mild noise: a crude stand-in for a photograph."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size]
    base = np.stack([
        128 + 100 * np.sin(x / (9 + seed % 7) + seed),
        128 + 100 * np.cos(y / (11 + seed % 5)),
        128 + 90 * np.sin((x + y) / (13 + seed % 3)),
    ], axis=-1)
    noisy = base + rng.normal(0, 2.0, base.shape)
    return np.clip(noisy, 0, 255).astype(np.uint8)


@pytest.fixture
def png_bytes():
    def make(width=120, height=100, mode="RGB", seed=1) -> bytes:
        rng = np.random.default_rng(seed)
        channels = 4 if mode == "RGBA" else 3
        arr = rng.integers(0, 256, (height, width, channels), dtype=np.uint8)
        buf = io.BytesIO()
        Image.fromarray(arr, mode=mode).save(buf, format="PNG")
        return buf.getvalue()
    return make
