"""Payload-size experiments: detection performance versus embedding ratio.

For every image in the held-out TEST split (never used for training or tuning),
stego versions are generated at each payload ratio in memory and classified by
each trained model. Only real, measured results are stored.
"""
from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

import numpy as np

import config
from ai import dataset as ds
from ai import prediction
from ai.errors import DatasetError, ModelNotTrainedError
from ai.evaluation import compute_metrics
from ai.preprocessing import load_rgb_array
from security.steganography import embed_random_payload_array

ProgressCallback = Callable[[float, str], None]


def run_payload_experiments(
    ratios: tuple[float, ...] = config.PAYLOAD_RATIOS,
    max_images: int = 150,
    dataset_dir: Path = config.DATASET_DIR,
    models_dir: Path | None = None,
    seed: int = config.RANDOM_SEED,
    results_path: Path = config.EXPERIMENT_RESULTS_JSON,
    progress: ProgressCallback | None = None,
) -> dict:
    models = [m for m in (prediction.RF_NAME, prediction.CNN_NAME) if prediction.is_trained(m, models_dir)]
    if not models:
        raise ModelNotTrainedError("Train at least one model before running payload experiments.")
    df = ds.assign_splits(ds.load_metadata(dataset_dir), seed)
    covers = df[(df["split"] == "test") & (df["label"] == 0)].sort_values("image_id")
    if covers.empty:
        raise DatasetError("The test split contains no cover images.")
    covers = covers.head(max_images)

    arrays = [load_rgb_array(dataset_dir / f) for f in covers["file_name"]]
    started = time.time()
    steps = len(models) * (len(ratios) + 1)
    done = 0

    cover_scores = {}
    for model in models:
        if progress:
            progress(done / steps, f"{model}: scoring cover images")
        cover_scores[model] = prediction.stego_scores(model, arrays, models_dir)
        done += 1

    results = {m: {} for m in models}
    for ratio in ratios:
        stego_arrays = [
            embed_random_payload_array(a, ratio, np.random.default_rng([seed, int(ratio * 1000), i]))
            for i, a in enumerate(arrays)
        ]
        for model in models:
            if progress:
                progress(done / steps, f"{model}: payload {ratio:.0%}")
            stego = prediction.stego_scores(model, stego_arrays, models_dir)
            y_true = np.r_[np.zeros(len(arrays), int), np.ones(len(arrays), int)]
            y_pred = (np.r_[cover_scores[model], stego] >= 0.5).astype(int)
            metrics = compute_metrics(y_true, y_pred)
            results[model][f"{ratio:.2f}"] = {k: metrics[k] for k in
                                             ("accuracy", "precision", "recall", "f1", "confusion_matrix", "samples")}
            done += 1

    output = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "seed": seed,
        "ratios": [float(r) for r in ratios],
        "test_cover_images": len(arrays),
        "seconds": round(time.time() - started, 1),
        "results": results,
    }
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    if progress:
        progress(1.0, "Experiments finished")
    return output


def load_experiment_results(results_path: Path = config.EXPERIMENT_RESULTS_JSON) -> dict | None:
    if not results_path.exists():
        return None
    try:
        return json.loads(results_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
