"""Image loading and preprocessing shared by Random Forest and CNN.

Images are never resized before analysis: resizing would destroy the
least-significant-bit patterns the detectors look for.
"""
from __future__ import annotations

import io
from pathlib import Path
from typing import BinaryIO

import numpy as np
from PIL import Image, UnidentifiedImageError

import config
from ai.errors import AIModuleError

ImageSource = bytes | str | Path | BinaryIO


def load_rgb_array(source: ImageSource) -> np.ndarray:
    """Load any supported image as an H x W x 3 uint8 RGB array (alpha dropped)."""
    try:
        if isinstance(source, (bytes, bytearray)):
            source = io.BytesIO(source)
        with Image.open(source) as image:
            image.load()
            return np.array(image.convert("RGB"), dtype=np.uint8)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise AIModuleError("The file is not a valid, readable image.") from None


def center_crop(arr: np.ndarray, size: int, pad: bool = False) -> np.ndarray:
    """Centre-crop to at most ``size`` x ``size``; optionally edge-pad smaller images."""
    height, width = arr.shape[:2]
    if pad and (height < size or width < size):
        arr = np.pad(
            arr,
            ((0, max(size - height, 0)), (0, max(size - width, 0)), (0, 0)),
            mode="edge",
        )
        height, width = arr.shape[:2]
    top = max((height - size) // 2, 0)
    left = max((width - size) // 2, 0)
    return arr[top : top + size, left : left + size]


def high_pass_residual(arr: np.ndarray) -> np.ndarray:
    """Pixel minus the mean of its four neighbours (float32, H x W x C)."""
    data = arr.astype(np.float32)
    padded = np.pad(data, ((1, 1), (1, 1), (0, 0)), mode="edge")
    neighbours = (
        padded[:-2, 1:-1] + padded[2:, 1:-1] + padded[1:-1, :-2] + padded[1:-1, 2:]
    ) / 4.0
    return data - neighbours


def cnn_input(arr: np.ndarray, size: int = config.CNN_INPUT_SIZE) -> np.ndarray:
    """Build the 9-channel CNN input (size x size x 9, float32) from an RGB array.

    Channels: normalised pixels (3), scaled high-pass residual (3), LSB planes (3).
    """
    crop = center_crop(arr, size, pad=True)
    pixels = crop.astype(np.float32) / 255.0
    residual = np.clip(high_pass_residual(crop) / 32.0, -4.0, 4.0)
    lsb = (crop & 1).astype(np.float32)
    return np.concatenate([pixels, residual, lsb], axis=-1)
