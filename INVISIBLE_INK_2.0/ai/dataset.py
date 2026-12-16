"""Dataset preparation, validation and leak-free splitting.

Folder layout::

    dataset/
        cover/            original images (lossless PNG)
        stego/            LSB-modified versions of the cover images
        metadata.csv      one row per image (see METADATA_COLUMNS)
        cover_register.csv  source / licence record for each cover image
"""
from __future__ import annotations

import hashlib
import random
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
from PIL import Image, UnidentifiedImageError

import config
from ai.errors import DatasetError
from security.steganography import embed_random_payload_array

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}
METADATA_COLUMNS = [
    "image_id", "source_image_id", "file_name", "label", "width", "height",
    "channels", "payload_ratio", "embedding_method", "source_licence",
]
REGISTER_COLUMNS = ["file_name", "original_name", "source_licence"]
ProgressCallback = Callable[[int, int, str], None]


def _report(progress: ProgressCallback | None, current: int, total: int, message: str) -> None:
    if progress is not None:
        progress(current, total, message)


# ------------------------------------------------------------ covers
def prepare_cover_images(
    source_dir: Path,
    cover_dir: Path = config.COVER_DIR,
    register_csv: Path = config.COVER_REGISTER_CSV,
    source_note: str = "",
    min_side: int = config.MIN_COVER_SIDE,
    max_side: int = config.DEFAULT_MAX_COVER_SIDE,
    limit: int | None = None,
    progress: ProgressCallback | None = None,
) -> dict:
    """Convert a folder of team-owned / licensed images into lossless PNG covers.

    Skips unreadable, too-small and duplicate images and records the reason.
    ``source_note`` must describe where the images come from and their licence.
    """
    source_dir = Path(source_dir)
    if not source_dir.is_dir():
        raise DatasetError(f"Source folder not found: {source_dir}")
    if not source_note.strip():
        raise DatasetError("Please describe the source/licence of the images (e.g. 'Photos taken by team members').")

    cover_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in source_dir.rglob("*") if p.suffix.lower() in IMAGE_EXTENSIONS)
    existing = sorted(cover_dir.glob("cover_*.png"))
    next_number = 1 + max((int(p.stem.split("_")[1]) for p in existing), default=0)
    seen_hashes = {hashlib.sha256(np.array(Image.open(p).convert("RGB")).tobytes()).hexdigest() for p in existing}

    register = pd.read_csv(register_csv) if register_csv.exists() else pd.DataFrame(columns=REGISTER_COLUMNS)
    new_rows, skipped, added = [], [], 0
    for index, path in enumerate(files):
        if limit is not None and added >= limit:
            break
        _report(progress, index, len(files), f"Processing {path.name}")
        try:
            with Image.open(path) as image:
                image.load()
                rgb = image.convert("RGB")
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
            skipped.append((path.name, "unreadable image"))
            continue
        if min(rgb.size) < min_side:
            skipped.append((path.name, f"smaller than {min_side}px"))
            continue
        if max(rgb.size) > max_side:
            rgb.thumbnail((max_side, max_side), Image.LANCZOS)
        digest = hashlib.sha256(np.array(rgb).tobytes()).hexdigest()
        if digest in seen_hashes:
            skipped.append((path.name, "duplicate image"))
            continue
        seen_hashes.add(digest)
        name = f"cover_{next_number:05d}.png"
        rgb.save(cover_dir / name, format="PNG")
        new_rows.append({"file_name": f"cover/{name}", "original_name": path.name, "source_licence": source_note.strip()})
        next_number += 1
        added += 1

    if new_rows:
        register = pd.concat([register, pd.DataFrame(new_rows)], ignore_index=True)
        register.to_csv(register_csv, index=False)
    _report(progress, len(files), len(files), "Cover preparation finished")
    return {"added": added, "skipped": skipped, "total_covers": len(list(cover_dir.glob("cover_*.png")))}


# ------------------------------------------------------------ stego + metadata
def generate_stego_dataset(
    dataset_dir: Path = config.DATASET_DIR,
    ratios: tuple[float, ...] = config.PAYLOAD_RATIOS,
    seed: int = config.RANDOM_SEED,
    progress: ProgressCallback | None = None,
) -> pd.DataFrame:
    """Create one Stego image per Cover image and write ``metadata.csv``.

    Each cover receives a random payload (simulating an encrypted message) using
    the project's own LSB engine. Payload ratios are assigned in a shuffled,
    balanced rotation so every ratio is used about equally often.
    """
    cover_dir, stego_dir = dataset_dir / "cover", dataset_dir / "stego"
    covers = sorted(cover_dir.glob("cover_*.png"))
    if not covers:
        raise DatasetError("No cover images found. Run the cover preparation step first (see README).")
    stego_dir.mkdir(parents=True, exist_ok=True)
    for old in stego_dir.glob("stego_*.png"):
        old.unlink()

    register_path = dataset_dir / "cover_register.csv"
    licences = {}
    if register_path.exists():
        reg = pd.read_csv(register_path)
        licences = dict(zip(reg["file_name"], reg["source_licence"]))

    order = list(range(len(covers)))
    random.Random(seed).shuffle(order)
    ratio_for = {idx: ratios[pos % len(ratios)] for pos, idx in enumerate(order)}

    rows = []
    for i, path in enumerate(covers):
        _report(progress, i, len(covers), f"Generating stego for {path.name}")
        arr = np.array(Image.open(path).convert("RGB"), dtype=np.uint8)
        height, width = arr.shape[:2]
        ratio = ratio_for[i]
        rng = np.random.default_rng([seed, i])
        stego = embed_random_payload_array(arr, ratio, rng)
        number = path.stem.split("_")[1]
        stego_name = f"stego_{number}.png"
        Image.fromarray(stego).save(stego_dir / stego_name, format="PNG")
        licence = licences.get(f"cover/{path.name}", "not recorded")
        common = {"width": width, "height": height, "channels": 3, "source_image_id": path.stem, "source_licence": licence}
        rows.append({"image_id": path.stem, "file_name": f"cover/{path.name}", "label": 0,
                     "payload_ratio": 0.0, "embedding_method": "none", **common})
        rows.append({"image_id": f"stego_{number}", "file_name": f"stego/{stego_name}", "label": 1,
                     "payload_ratio": ratio, "embedding_method": "LSB", **common})
    df = pd.DataFrame(rows)[METADATA_COLUMNS]
    df.to_csv(dataset_dir / "metadata.csv", index=False)
    _report(progress, len(covers), len(covers), "Stego generation finished")
    return df


# ------------------------------------------------------------ loading / validation
def load_metadata(dataset_dir: Path = config.DATASET_DIR) -> pd.DataFrame:
    path = dataset_dir / "metadata.csv"
    if not path.exists():
        raise DatasetError("dataset/metadata.csv not found. Prepare the dataset first (see README).")
    try:
        df = pd.read_csv(path)
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError):
        raise DatasetError("dataset/metadata.csv could not be read.") from None
    missing = [c for c in METADATA_COLUMNS if c not in df.columns]
    if missing:
        raise DatasetError(f"metadata.csv is missing columns: {', '.join(missing)}")
    return df


def validate_dataset(df: pd.DataFrame, dataset_dir: Path = config.DATASET_DIR) -> dict:
    """Check files, labels, duplicates, balance and size. Returns a report dict.

    ``errors`` block training; ``warnings`` are shown to the user.
    """
    errors: list[str] = []
    warnings: list[str] = []
    covers = int((df["label"] == 0).sum())
    stegos = int((df["label"] == 1).sum())

    missing, unreadable = [], []
    hashes: dict[str, str] = {}
    duplicates = []
    for _, row in df.iterrows():
        path = dataset_dir / str(row["file_name"])
        if not path.exists():
            missing.append(str(row["file_name"]))
            continue
        try:
            with Image.open(path) as image:
                image.verify()
        except Exception:
            unreadable.append(str(row["file_name"]))
            continue
        if row["label"] == 0:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in hashes:
                duplicates.append(str(row["file_name"]))
            hashes[digest] = str(row["file_name"])

    if missing:
        errors.append(f"{len(missing)} image file(s) listed in metadata.csv are missing.")
    if unreadable:
        errors.append(f"{len(unreadable)} image file(s) cannot be read.")
    if duplicates:
        warnings.append(f"{len(duplicates)} duplicate cover image(s) detected (identical files).")
    bad_labels = df[((df["label"] == 1) & ((df["embedding_method"] != "LSB") | (df["payload_ratio"] <= 0)))
                    | ((df["label"] == 0) & (df["payload_ratio"] != 0))]
    if len(bad_labels):
        errors.append(f"{len(bad_labels)} row(s) have labels inconsistent with the generation log.")
    if covers < config.MIN_REQUIRED_COVERS:
        errors.append(f"Only {covers} cover images found. At least {config.MIN_REQUIRED_COVERS} are required to train.")
    elif covers < config.MIN_RECOMMENDED_COVERS:
        warnings.append(
            f"The dataset is small ({covers} cover images). Results will not be statistically reliable; "
            f"the project target is about 1,000 covers (recommended minimum {config.MIN_RECOMMENDED_COVERS})."
        )
    if covers and stegos and abs(covers - stegos) / max(covers, stegos) > 0.1:
        warnings.append("Classes are imbalanced (more than 10% difference).")
    if covers == 0 or stegos == 0:
        errors.append("Both Cover and Stego classes are required.")

    return {
        "covers": covers, "stegos": stegos, "total": int(len(df)),
        "groups": int(df["source_image_id"].nunique()),
        "missing": missing, "unreadable": unreadable, "duplicates": duplicates,
        "errors": errors, "warnings": warnings, "ok": not errors,
    }


def dataset_status(dataset_dir: Path = config.DATASET_DIR) -> dict:
    """Lightweight status for the dashboard (does not hash every file)."""
    covers = len(list((dataset_dir / "cover").glob("cover_*.png")))
    stegos = len(list((dataset_dir / "stego").glob("stego_*.png")))
    return {"covers": covers, "stegos": stegos, "metadata": (dataset_dir / "metadata.csv").exists()}


# ------------------------------------------------------------ leak-free split
def assign_splits(
    df: pd.DataFrame,
    seed: int = config.RANDOM_SEED,
    ratios: tuple[float, float, float] = config.SPLIT_RATIOS,
) -> pd.DataFrame:
    """Add a ``split`` column (train/val/test) grouped by ``source_image_id``.

    A cover image and every stego version made from it always land in the same
    split, which prevents data leakage. Deterministic for a given seed.
    """
    groups = sorted(df["source_image_id"].unique())
    if len(groups) < 3:
        raise DatasetError("At least 3 distinct source images are needed to create train/val/test splits.")
    random.Random(seed).shuffle(groups)
    n = len(groups)
    n_val = max(1, round(n * ratios[1]))
    n_test = max(1, round(n * ratios[2]))
    n_train = n - n_val - n_test
    if n_train < 1:
        raise DatasetError("Not enough source images for a train/val/test split.")
    assignment = {}
    for i, group in enumerate(groups):
        assignment[group] = "train" if i < n_train else ("val" if i < n_train + n_val else "test")
    out = df.copy()
    out["split"] = out["source_image_id"].map(assignment)
    return out


def split_summary(df: pd.DataFrame) -> dict:
    """Image counts per split (requires the ``split`` column)."""
    return {s: int((df["split"] == s).sum()) for s in ("train", "val", "test")}
