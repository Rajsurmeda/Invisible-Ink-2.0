"""Train, evaluate and save the Random Forest steganalysis model.

Command line:  python -m ai.train_random_forest
"""
from __future__ import annotations

import argparse
import itertools
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

import config
from ai import dataset as ds
from ai.errors import DatasetError
from ai.evaluation import compute_metrics, majority_baseline, save_metrics, sha256_file
from ai.feature_extraction import FEATURE_NAMES, extract_features
from ai.preprocessing import load_rgb_array

MODEL_FILE = "model.joblib"
ProgressCallback = Callable[[float, str], None]


def _features_for(df, dataset_dir: Path, progress: ProgressCallback | None, offset: int, total: int):
    rows = []
    for i, (_, row) in enumerate(df.iterrows()):
        rows.append(extract_features(load_rgb_array(dataset_dir / row["file_name"])))
        if progress:
            progress((offset + i + 1) / total * 0.8, f"Extracting features {offset + i + 1}/{total}")
    return np.vstack(rows) if rows else np.empty((0, len(FEATURE_NAMES)), dtype=np.float32)


def train_random_forest(
    dataset_dir: Path = config.DATASET_DIR,
    out_dir: Path = config.RF_DIR,
    seed: int = config.RANDOM_SEED,
    progress: ProgressCallback | None = None,
) -> dict:
    """Train on the grouped train split, tune on validation, report on the test split."""
    started = time.time()
    df = ds.load_metadata(dataset_dir)
    report = ds.validate_dataset(df, dataset_dir)
    if not report["ok"]:
        raise DatasetError(" ".join(report["errors"]))
    df = ds.assign_splits(df, seed)
    parts = {s: df[df["split"] == s].reset_index(drop=True) for s in ("train", "val", "test")}
    total = sum(len(p) for p in parts.values())

    offset, X, y = 0, {}, {}
    for name, part in parts.items():
        X[name] = _features_for(part, dataset_dir, progress, offset, total)
        y[name] = part["label"].to_numpy()
        offset += len(part)

    # Hyper-parameters are chosen on the validation split only.
    grid = list(itertools.product([100, 300], [None, 16]))
    best, best_f1, tried = None, -1.0, []
    for step, (n_estimators, max_depth) in enumerate(grid):
        if progress:
            progress(0.8 + 0.15 * step / len(grid), f"Tuning Random Forest ({step + 1}/{len(grid)})")
        model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth,
                                       random_state=seed, n_jobs=-1)
        model.fit(X["train"], y["train"])
        val_metrics = compute_metrics(y["val"], model.predict(X["val"]))
        tried.append({"n_estimators": n_estimators, "max_depth": max_depth, "val_f1": val_metrics["f1"]})
        if val_metrics["f1"] > best_f1:
            best, best_f1 = model, val_metrics["f1"]
            best_params = {"n_estimators": n_estimators, "max_depth": max_depth}

    test_metrics = compute_metrics(y["test"], best.predict(X["test"]))
    val_metrics = compute_metrics(y["val"], best.predict(X["val"]))
    baseline = majority_baseline(y["train"], y["test"])

    out_dir.mkdir(parents=True, exist_ok=True)
    model_path = out_dir / MODEL_FILE
    joblib.dump({"model": best, "feature_names": FEATURE_NAMES}, model_path)
    importances = sorted(zip(FEATURE_NAMES, best.feature_importances_), key=lambda t: -t[1])[:15]
    metrics = {
        "model": "Random Forest",
        "trained_at": datetime.now().isoformat(timespec="seconds"),
        "seed": seed,
        "training_seconds": round(time.time() - started, 2),
        "hyperparameters": best_params,
        "tuning_results": tried,
        "dataset": {**{k: report[k] for k in ("covers", "stegos", "groups")}, "split_images": ds.split_summary(df),
                    "warnings": report["warnings"]},
        "validation": val_metrics,
        "test": test_metrics,
        "baseline_test": baseline,
        "feature_importances": [{"feature": n, "importance": float(v)} for n, v in importances],
        "model_file": MODEL_FILE,
        "model_sha256": sha256_file(model_path),
    }
    save_metrics(out_dir, metrics)
    if progress:
        progress(1.0, "Random Forest training finished")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the Random Forest detector.")
    parser.add_argument("--seed", type=int, default=config.RANDOM_SEED)
    args = parser.parse_args()
    result = train_random_forest(seed=args.seed, progress=lambda f, m: print(f"[{f:5.0%}] {m}"))
    print(result["test"]["report"])
    print(f"Test F1: {result['test']['f1']:.3f}  (training time {result['training_seconds']} s)")
