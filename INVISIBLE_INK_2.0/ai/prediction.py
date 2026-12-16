"""Load saved models and predict Cover vs Stego for images or arrays.

Models are only ever loaded from this project's own ``models/`` folder, and the
file's SHA-256 is checked against ``metrics.json`` before loading, so a
tampered model file is refused.
"""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np

import config
from ai.errors import AIModuleError, ModelNotTrainedError
from ai.evaluation import load_metrics, sha256_file
from ai.feature_extraction import extract_features
from ai.preprocessing import cnn_input

RF_NAME = "Random Forest"
CNN_NAME = "CNN"
_cache: dict[str, object] = {}


def _verified_model_path(directory: Path, model_name: str) -> Path:
    metrics = load_metrics(directory)
    if metrics is None:
        raise ModelNotTrainedError(f"The {model_name} model has not been trained yet. Open 'Model Training' to train it.")
    path = directory / metrics["model_file"]
    if not path.exists():
        raise ModelNotTrainedError(f"The {model_name} model file is missing. Please train it again.")
    if sha256_file(path) != metrics.get("model_sha256"):
        raise AIModuleError(f"The {model_name} model file does not match its recorded checksum. Please retrain it.")
    return path


def is_trained(model_name: str, models_dir: Path | None = None) -> bool:
    directory = _dir_for(model_name, models_dir)
    metrics = load_metrics(directory)
    return bool(metrics) and (directory / metrics["model_file"]).exists()


def _dir_for(model_name: str, models_dir: Path | None) -> Path:
    base = Path(models_dir) if models_dir else config.MODELS_DIR
    return base / ("random_forest" if model_name == RF_NAME else "cnn")


def clear_model_cache() -> None:
    _cache.clear()


def _load_rf(models_dir: Path | None):
    directory = _dir_for(RF_NAME, models_dir)
    key = f"rf:{directory}"
    path = _verified_model_path(directory, RF_NAME)
    stamp = f"{key}:{path.stat().st_mtime_ns}"
    if stamp not in _cache:
        _cache[stamp] = joblib.load(path)["model"]
    return _cache[stamp]


def _load_cnn(models_dir: Path | None):
    from ai.train_cnn import import_tensorflow

    tf = import_tensorflow()
    directory = _dir_for(CNN_NAME, models_dir)
    path = _verified_model_path(directory, CNN_NAME)
    stamp = f"cnn:{directory}:{path.stat().st_mtime_ns}"
    if stamp not in _cache:
        try:
            _cache[stamp] = tf.keras.models.load_model(path, compile=False, safe_mode=True)
        except TypeError:  # very old Keras without safe_mode
            _cache[stamp] = tf.keras.models.load_model(path, compile=False)
    return _cache[stamp]


def stego_scores(model_name: str, arrays: list[np.ndarray], models_dir: Path | None = None) -> np.ndarray:
    """Model score for the 'Stego' class (0..1) for each RGB array."""
    if not arrays:
        return np.empty(0)
    if model_name == RF_NAME:
        model = _load_rf(models_dir)
        features = np.vstack([extract_features(a) for a in arrays])
        return model.predict_proba(features)[:, list(model.classes_).index(1)]
    if model_name == CNN_NAME:
        model = _load_cnn(models_dir)
        batch = np.stack([cnn_input(a) for a in arrays])
        return model.predict(batch, verbose=0).reshape(-1)
    raise AIModuleError(f"Unknown model: {model_name}")


def predict_array(model_name: str, arr: np.ndarray, models_dir: Path | None = None) -> dict:
    """Predict one image. 'score' is the model's raw output, not a calibrated probability."""
    stego = float(stego_scores(model_name, [arr], models_dir)[0])
    label = 1 if stego >= 0.5 else 0
    return {
        "model": model_name,
        "label": label,
        "class_name": config.CLASS_NAMES[label],
        "scores": {config.CLASS_NAMES[0]: 1.0 - stego, config.CLASS_NAMES[1]: stego},
        "score_meaning": "fraction of trees voting Stego" if model_name == RF_NAME else "sigmoid output of the network",
    }
