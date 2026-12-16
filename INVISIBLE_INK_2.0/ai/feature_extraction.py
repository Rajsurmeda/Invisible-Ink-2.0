"""Hand-crafted statistical features for LSB steganalysis (Random Forest input)."""
from __future__ import annotations

import numpy as np

import config
from ai.preprocessing import center_crop, high_pass_residual

_EPS = 1e-9
_CHANNELS = ("R", "G", "B")


def _compute(arr: np.ndarray) -> list[tuple[str, float]]:
    """Return an ordered list of (feature name, value) for an RGB uint8 array."""
    arr = center_crop(arr, config.FEATURE_CROP)
    residual = high_pass_residual(arr)
    n_pixels = arr.shape[0] * arr.shape[1]
    features: list[tuple[str, float]] = []
    lsb_planes = []

    for c, name in enumerate(_CHANNELS):
        ch = arr[..., c].astype(np.int16)
        lsb = (ch & 1).astype(np.int8)
        lsb_planes.append(lsb)
        bit1 = ((ch >> 1) & 1).astype(np.int8)

        # intensity statistics + 16-bin histogram
        features += [(f"{name}_mean", float(ch.mean())), (f"{name}_std", float(ch.std()))]
        hist = np.bincount((ch // 16).ravel(), minlength=16)[:16] / max(ch.size, 1)
        features += [(f"{name}_hist{i:02d}", float(v)) for i, v in enumerate(hist)]

        # least-significant-bit statistics
        features += [
            (f"{name}_lsb_ones", float(lsb.mean())),
            (f"{name}_lsb_hswitch", float((lsb[:, 1:] != lsb[:, :-1]).mean()) if ch.shape[1] > 1 else 0.0),
            (f"{name}_lsb_vswitch", float((lsb[1:, :] != lsb[:-1, :]).mean()) if ch.shape[0] > 1 else 0.0),
            (f"{name}_bit1_ones", float(bit1.mean())),
            (f"{name}_lsb_bit1_agree", float((lsb == bit1).mean())),
        ]

        # pairs-of-values statistics (LSB embedding equalises counts of 2k and 2k+1)
        counts = np.bincount(ch.ravel(), minlength=256).astype(np.float64)
        even, odd = counts[0::2], counts[1::2]
        total = even + odd
        features += [
            (f"{name}_pov_abs", float(np.abs(even - odd).sum() / max(ch.size, 1))),
            (f"{name}_pov_chi", float((((even - odd) ** 2) / np.maximum(total, 1)).sum() / max(ch.size, 1))),
        ]

        # neighbouring-pixel differences
        dh = np.diff(ch, axis=1) if ch.shape[1] > 1 else np.zeros((1, 1), np.int16)
        dv = np.diff(ch, axis=0) if ch.shape[0] > 1 else np.zeros((1, 1), np.int16)
        features += [
            (f"{name}_dh_abs", float(np.abs(dh).mean())),
            (f"{name}_dh_std", float(dh.std())),
            (f"{name}_dh_zero", float((dh == 0).mean())),
            (f"{name}_dh_abs1", float((np.abs(dh) == 1).mean())),
            (f"{name}_dv_abs", float(np.abs(dv).mean())),
            (f"{name}_dv_std", float(dv.std())),
        ]

        # high-pass residual statistics
        res = residual[..., c]
        features += [(f"{name}_res_abs", float(np.abs(res).mean())), (f"{name}_res_std", float(res.std()))]

    # cross-channel LSB agreement (random payload bits make channels independent)
    for (i, a), (j, b) in (((0, "R"), (1, "G")), ((1, "G"), (2, "B")), ((0, "R"), (2, "B"))):
        features.append((f"lsb_agree_{a}{b}", float((lsb_planes[i] == lsb_planes[j]).mean())))
    return features


FEATURE_NAMES: list[str] = [name for name, _ in _compute(np.zeros((8, 8, 3), dtype=np.uint8))]


def extract_features(arr: np.ndarray) -> np.ndarray:
    """Feature vector (float32) for an H x W x 3 uint8 RGB array."""
    return np.array([value for _, value in _compute(arr)], dtype=np.float32)
