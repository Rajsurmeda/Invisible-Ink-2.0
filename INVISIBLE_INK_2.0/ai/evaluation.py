"""Metrics, metrics storage and Matplotlib charts for model evaluation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

import config  # noqa: E402

METRICS_FILE = "metrics.json"
_PALETTE = {"Random Forest": "#ff6a2b", "CNN": "#5fe3a1", "Majority baseline": "#6f6358",
            "Training accuracy": "#ff6a2b", "Validation accuracy": "#5fe3a1"}


def compute_metrics(y_true, y_pred) -> dict[str, Any]:
    """Accuracy, precision, recall, F1 (Stego = positive class), confusion matrix, report."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", pos_label=1, zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist(),
        "report": classification_report(
            y_true, y_pred, labels=[0, 1], target_names=list(config.CLASS_NAMES), zero_division=0
        ),
        "samples": int(len(y_true)),
    }


def majority_baseline(y_train, y_test) -> dict[str, Any]:
    """Metrics of a classifier that always predicts the most common training class."""
    values, counts = np.unique(np.asarray(y_train), return_counts=True)
    majority = int(values[np.argmax(counts)])
    return compute_metrics(y_test, np.full(len(y_test), majority))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save_metrics(directory: Path, metrics: dict[str, Any]) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / METRICS_FILE).write_text(json.dumps(metrics, indent=2), encoding="utf-8")


def load_metrics(directory: Path) -> dict[str, Any] | None:
    path = directory / METRICS_FILE
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


# ----------------------------------------------------------------- charts
def _style(ax) -> None:
    ax.set_facecolor("none")
    ax.figure.set_facecolor("none")
    for spine in ax.spines.values():
        spine.set_color("#3a2f27")
    ax.tick_params(colors="#a99b8c")
    ax.xaxis.label.set_color("#a99b8c")
    ax.yaxis.label.set_color("#a99b8c")
    ax.title.set_color("#f6efe7")


def confusion_matrix_figure(matrix, title: str):
    fig, ax = plt.subplots(figsize=(4, 3.4))
    _style(ax)
    ax.imshow(np.array(matrix), cmap="Oranges")
    ax.set_xticks([0, 1], ["Cover", "Stego"])
    ax.set_yticks([0, 1], ["Cover", "Stego"])
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(title)
    peak = max(np.array(matrix).max(), 1)
    for i in range(2):
        for j in range(2):
            value = matrix[i][j]
            ax.text(j, i, str(value), ha="center", va="center",
                    color="white" if value > peak / 2 else "#2a1a10", fontsize=14, fontweight="bold")
    fig.tight_layout()
    return fig


def comparison_figure(results: dict[str, dict[str, Any]]):
    """Grouped bar chart of test metrics for several models."""
    metric_names = ["accuracy", "precision", "recall", "f1"]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    _style(ax)
    width = 0.8 / max(len(results), 1)
    for k, (model, metrics) in enumerate(results.items()):
        values = [metrics[m] for m in metric_names]
        positions = np.arange(len(metric_names)) + k * width
        ax.bar(positions, values, width, label=model, color=_PALETTE.get(model, "#a78bfa"))
        for x, v in zip(positions, values):
            ax.text(x, v + 0.01, f"{v:.2f}", ha="center", color="#f6efe7", fontsize=8)
    ax.set_xticks(np.arange(len(metric_names)) + width * (len(results) - 1) / 2,
                  ["Accuracy", "Precision", "Recall", "F1-score"])
    ax.set_ylim(0, 1.12)
    ax.set_title("Test-set comparison")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False, labelcolor="#f6efe7")
    fig.tight_layout()
    return fig


def line_figure(x_values, series: dict[str, list[float]], title: str, xlabel: str, ylabel: str):
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    _style(ax)
    for name, values in series.items():
        ax.plot(x_values[: len(values)], values, marker="o", label=name, color=_PALETTE.get(name, "#a78bfa"))
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, 1.05)
    ax.grid(alpha=0.15, color="#a99b8c")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False, labelcolor="#f6efe7")
    fig.tight_layout()
    return fig


def importance_figure(names: list[str], values: list[float], title: str = "Top feature importances"):
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    _style(ax)
    order = np.argsort(values)
    ax.barh(np.array(names)[order], np.array(values)[order], color="#ff6a2b")
    ax.set_title(title)
    fig.tight_layout()
    return fig
