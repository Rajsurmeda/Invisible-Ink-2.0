"""AI Analytics page: real evaluation metrics only."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import config
from ai import evaluation as ev
from ai.prediction import CNN_NAME, RF_NAME
from interface import theme
from interface.common import set_page


def _row(name: str, m: dict) -> dict:
    t = m["test"]
    return {"Model": name, "Accuracy": round(t["accuracy"], 4), "Precision": round(t["precision"], 4), "Recall": round(t["recall"], 4),
            "F1-score": round(t["f1"], 4), "Training time (s)": m["training_seconds"], "Test images": t["samples"]}


def render() -> None:
    loaded = {RF_NAME: ev.load_metrics(config.RF_DIR), CNN_NAME: ev.load_metrics(config.CNN_DIR)}
    loaded = {k: v for k, v in loaded.items() if v}
    theme.page_header("AI analytics", "Measured results on the held-out test split. Nothing on this page is pre-filled or estimated.",
                      [("Test split only", "mint")])
    if not loaded:
        with st.container(border=True):
            theme.empty_state("No trained models yet", "Prepare the dataset and train the models. Their measured results appear here automatically.")
            st.write("")
            st.button("Open Model Training", key="analytics_train", icon=":material/model_training:", on_click=set_page, args=("Model Training",))
        return

    for warning in dict.fromkeys(w for m in loaded.values() for w in m["dataset"].get("warnings", [])):
        st.warning(warning)

    best = max(loaded.items(), key=lambda kv: kv[1]["test"]["f1"])
    cols = st.columns(len(loaded) + 1, gap="medium")
    cols[0].markdown(theme.tile("Best model by F1", best[0], f"F1 {best[1]['test']['f1']:.3f}", "ember"), unsafe_allow_html=True)
    for column, (name, m) in zip(cols[1:], loaded.items()):
        column.markdown(theme.tile(f"{name} accuracy", f"{m['test']['accuracy']:.1%}", f"{m['test']['samples']} test images",
                                   theme.score_tone(m["test"]["f1"])), unsafe_allow_html=True)
    st.write("")

    any_model = next(iter(loaded.values()))
    rows = [_row(n, m) for n, m in loaded.items()]
    rows.append({"Model": "Majority baseline", **{("F1-score" if k == "f1" else k.capitalize()): round(any_model["baseline_test"][k], 4)
                                                  for k in ("accuracy", "precision", "recall", "f1")},
                 "Training time (s)": 0.0, "Test images": any_model["baseline_test"]["samples"]})
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        with st.container(border=True):
            theme.card_title("Model comparison")
            st.dataframe(pd.DataFrame(rows), hide_index=True)
            if len(loaded) == 2:
                same = loaded[RF_NAME]["seed"] == loaded[CNN_NAME]["seed"]
                st.caption("Both models use the same grouped split, so they were tested on the same images." if same else
                           "The models were trained with different seeds, so their test sets differ. Retrain both with the same seed.")
            st.caption("The proposal target of F1 >= 0.80 is a goal, not a guarantee.")
    with right:
        with st.container(border=True):
            data = {n: m["test"] for n, m in loaded.items()}
            data["Majority baseline"] = any_model["baseline_test"]
            st.pyplot(ev.comparison_figure(data))

    for name, m in loaded.items():
        with st.container(border=True):
            d = m["dataset"]
            st.markdown(f"### {name}")
            st.caption(f"Trained {m['trained_at']}, seed {m['seed']}. Covers {d['covers']}, stego {d['stegos']}. "
                       f"Images per split: {d['split_images']}. Hyper-parameters: {m['hyperparameters']}")
            c1, c2 = st.columns([1, 1.4], gap="large")
            c1.pyplot(ev.confusion_matrix_figure(m["test"]["confusion_matrix"], f"{name} (test)"))
            c2.code(m["test"]["report"], language="text")
            st.write(f"Validation F1 **{m['validation']['f1']:.3f}**, test F1 **{m['test']['f1']:.3f}**.")
            extra, _ = st.columns([1.4, 1], gap="large")
            if name == RF_NAME and m.get("feature_importances"):
                names = [f["feature"] for f in m["feature_importances"]][:12]
                values = [f["importance"] for f in m["feature_importances"]][:12]
                extra.pyplot(ev.importance_figure(names, values))
            if name == CNN_NAME and m.get("history"):
                h = m["history"]
                extra.pyplot(ev.line_figure(list(range(1, len(h["loss"]) + 1)),
                                            {"Training accuracy": h["accuracy"], "Validation accuracy": h["val_accuracy"]},
                                            "CNN accuracy per epoch", "Epoch", "Accuracy"))
