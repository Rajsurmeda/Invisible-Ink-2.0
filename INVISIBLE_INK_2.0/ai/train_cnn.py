"""Build, train, evaluate and save the CNN steganalysis model (TensorFlow/Keras).

Images are streamed from disk batch by batch, so the dataset is never loaded
into memory all at once. Runs on CPU; a GPU is optional.

Command line:  python -m ai.train_cnn --epochs 15
"""
from __future__ import annotations

import argparse
import math
import os
import random
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

import numpy as np

import config
from ai import dataset as ds
from ai.errors import DatasetError, TensorFlowUnavailableError
from ai.evaluation import compute_metrics, majority_baseline, save_metrics, sha256_file
from ai.preprocessing import cnn_input, load_rgb_array

MODEL_FILE = "model.keras"
N_CHANNELS = 9
ProgressCallback = Callable[[float, str], None]


def import_tensorflow():
    """Import TensorFlow lazily so the rest of the app works without it."""
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    try:
        import tensorflow as tf
    except Exception as exc:  # ImportError or DLL problems on Windows
        raise TensorFlowUnavailableError(
            "TensorFlow could not be imported. Install it with 'pip install \"tensorflow>=2.16,<2.19\"' "
            f"(Python 3.10-3.12 required). Details: {exc}"
        ) from None
    return tf


def build_cnn(input_size: int = config.CNN_INPUT_SIZE, channels: int = N_CHANNELS):
    """Small CNN for steganalysis: no early pooling so fine pixel noise is preserved."""
    tf = import_tensorflow()
    layers = tf.keras.layers
    model = tf.keras.Sequential([
        layers.Input(shape=(input_size, input_size, channels)),
        layers.Conv2D(16, 5, padding="same", use_bias=False),
        layers.BatchNormalization(), layers.ReLU(),
        layers.Conv2D(16, 3, padding="same", use_bias=False),
        layers.BatchNormalization(), layers.ReLU(),
        layers.AveragePooling2D(2),
        layers.Conv2D(32, 3, padding="same", use_bias=False),
        layers.BatchNormalization(), layers.ReLU(),
        layers.AveragePooling2D(2),
        layers.Conv2D(64, 3, padding="same", use_bias=False),
        layers.BatchNormalization(), layers.ReLU(),
        layers.GlobalAveragePooling2D(),
        layers.Dense(32, activation="relu"),
        layers.Dropout(0.3),
        layers.Dense(1, activation="sigmoid"),
    ], name="invisible_ink_cnn")
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss="binary_crossentropy", metrics=["accuracy"])
    return model


def make_tf_dataset(tf, paths: list[Path], labels: list[int], batch_size: int, shuffle: bool, seed: int):
    """tf.data pipeline that reads and preprocesses images lazily from disk."""
    n = len(paths)

    def generator():
        order = list(range(n))
        if shuffle:
            random.Random(seed + int(time.time() * 1000) % 100000).shuffle(order)
        for i in order:
            yield cnn_input(load_rgb_array(paths[i])), np.float32(labels[i])

    signature = (
        tf.TensorSpec((config.CNN_INPUT_SIZE, config.CNN_INPUT_SIZE, N_CHANNELS), tf.float32),
        tf.TensorSpec((), tf.float32),
    )
    batches = math.ceil(n / batch_size)
    data = tf.data.Dataset.from_generator(generator, output_signature=signature).batch(batch_size)
    return data.apply(tf.data.experimental.assert_cardinality(batches)).prefetch(2), batches


def predict_probabilities(tf, model, paths: list[Path], batch_size: int) -> np.ndarray:
    data, steps = make_tf_dataset(tf, paths, [0] * len(paths), batch_size, False, 0)
    return model.predict(data.map(lambda x, _y: x), steps=steps, verbose=0).reshape(-1)


def train_cnn(
    dataset_dir: Path = config.DATASET_DIR,
    out_dir: Path = config.CNN_DIR,
    seed: int = config.RANDOM_SEED,
    epochs: int = config.CNN_EPOCHS,
    batch_size: int = config.CNN_BATCH_SIZE,
    progress: ProgressCallback | None = None,
) -> dict:
    tf = import_tensorflow()
    started = time.time()
    df = ds.load_metadata(dataset_dir)
    report = ds.validate_dataset(df, dataset_dir)
    if not report["ok"]:
        raise DatasetError(" ".join(report["errors"]))
    df = ds.assign_splits(df, seed)
    tf.keras.utils.set_random_seed(seed)

    parts = {s: df[df["split"] == s].reset_index(drop=True) for s in ("train", "val", "test")}
    paths = {s: [dataset_dir / f for f in p["file_name"]] for s, p in parts.items()}
    labels = {s: p["label"].astype(int).tolist() for s, p in parts.items()}

    train_data, _ = make_tf_dataset(tf, paths["train"], labels["train"], batch_size, True, seed)
    val_data, _ = make_tf_dataset(tf, paths["val"], labels["val"], batch_size, False, seed)

    class Progress(tf.keras.callbacks.Callback):
        def on_epoch_begin(self, epoch, logs=None):
            if progress:
                progress(epoch / epochs, f"Epoch {epoch + 1}/{epochs}")

        def on_epoch_end(self, epoch, logs=None):
            if progress:
                logs = logs or {}
                progress((epoch + 1) / epochs * 0.95,
                         f"Epoch {epoch + 1}/{epochs} - loss {logs.get('loss', 0):.3f}, "
                         f"val_acc {logs.get('val_accuracy', 0):.3f}")

    model = build_cnn()
    history = model.fit(
        train_data, validation_data=val_data, epochs=epochs, verbose=0, shuffle=False,
        callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=6, restore_best_weights=True),
                   Progress()],
    )

    y_test = np.array(labels["test"])
    test_pred = (predict_probabilities(tf, model, paths["test"], batch_size) >= 0.5).astype(int)
    y_val = np.array(labels["val"])
    val_pred = (predict_probabilities(tf, model, paths["val"], batch_size) >= 0.5).astype(int)

    out_dir.mkdir(parents=True, exist_ok=True)
    model_path = out_dir / MODEL_FILE
    model.save(model_path)
    metrics = {
        "model": "CNN",
        "trained_at": datetime.now().isoformat(timespec="seconds"),
        "seed": seed,
        "training_seconds": round(time.time() - started, 2),
        "hyperparameters": {"epochs_requested": epochs, "epochs_run": len(history.history["loss"]),
                            "batch_size": batch_size, "input_size": config.CNN_INPUT_SIZE},
        "dataset": {**{k: report[k] for k in ("covers", "stegos", "groups")}, "split_images": ds.split_summary(df),
                    "warnings": report["warnings"]},
        "validation": compute_metrics(y_val, val_pred),
        "test": compute_metrics(y_test, test_pred),
        "baseline_test": majority_baseline(np.array(labels["train"]), y_test),
        "history": {k: [float(v) for v in vals] for k, vals in history.history.items()},
        "model_file": MODEL_FILE,
        "model_sha256": sha256_file(model_path),
    }
    save_metrics(out_dir, metrics)
    if progress:
        progress(1.0, "CNN training finished")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the CNN detector.")
    parser.add_argument("--epochs", type=int, default=config.CNN_EPOCHS)
    parser.add_argument("--batch-size", type=int, default=config.CNN_BATCH_SIZE)
    parser.add_argument("--seed", type=int, default=config.RANDOM_SEED)
    args = parser.parse_args()
    result = train_cnn(seed=args.seed, epochs=args.epochs, batch_size=args.batch_size,
                       progress=lambda f, m: print(f"[{f:5.0%}] {m}"))
    print(result["test"]["report"])
    print(f"Test F1: {result['test']['f1']:.3f}  (training time {result['training_seconds']} s)")
