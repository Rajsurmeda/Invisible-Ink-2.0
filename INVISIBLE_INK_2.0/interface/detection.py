"""AI Steganography Detection page."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

import config
from ai import prediction
from ai.preprocessing import load_rgb_array
from interface import theme
from interface.common import format_bytes, friendly_errors, set_page


def _image_statistics(arr: np.ndarray) -> pd.DataFrame:
    rows = []
    for index, name in enumerate(("Red", "Green", "Blue")):
        channel = arr[..., index]
        rows.append({"Channel": name, "Mean": round(float(channel.mean()), 2), "Std dev": round(float(channel.std()), 2),
                     "Min": int(channel.min()), "Max": int(channel.max()), "LSB ones (%)": round(float((channel & 1).mean() * 100), 2)})
    return pd.DataFrame(rows)


def render() -> None:
    available = [m for m in (prediction.RF_NAME, prediction.CNN_NAME) if prediction.is_trained(m)]
    theme.page_header("AI steganography detection",
                      "Estimate whether an image looks original or carries data hidden by this project's LSB method.",
                      [("Estimates, not guarantees", "amber"), (f"{len(available)} of 2 models trained", "mint" if available else "")])
    left, right = st.columns([1, 1.2], gap="large")

    with left:
        with st.container(border=True):
            theme.step_head(1, "Upload an image", "PNG gives the most meaningful result.")
            upload = st.file_uploader("Image to analyse", type=["png", "jpg", "jpeg", "bmp", "tif", "tiff", "webp"],
                                      key="detect_upload", label_visibility="collapsed")
            choices = available + (["Both models"] if len(available) == 2 else [])
            model_choice = st.selectbox("Model", choices, disabled=not available, key="detect_model") if available else None
            if not available:
                st.warning("No model is trained yet.")
                st.button("Open Model Training", key="detect_to_train", icon=":material/model_training:", on_click=set_page, args=("Model Training",))
        arr = raw = fmt = mode = None
        if upload is not None:
            with friendly_errors():
                raw = upload.getvalue()
                arr = load_rgb_array(raw)
                with Image.open(io.BytesIO(raw)) as meta:
                    fmt, mode = meta.format, meta.mode
                with st.container(border=True):
                    theme.card_title("Image details")
                    st.image(raw, width=320)
                    t1, t2 = st.columns(2)
                    t1.markdown(theme.tile("Dimensions", f"{arr.shape[1]} x {arr.shape[0]}", "pixels"), unsafe_allow_html=True)
                    t2.markdown(theme.tile("Format", f"{fmt}", f"{mode}, {format_bytes(len(raw))}"), unsafe_allow_html=True)
                    if fmt in ("JPEG", "WEBP"):
                        st.warning("Lossy format. Compression rewrites the least significant bits, so LSB analysis is not meaningful. Use the original PNG.")
                    if min(arr.shape[:2]) < config.CNN_INPUT_SIZE:
                        st.caption("The image is smaller than the 128 px CNN window and will be edge-padded.")

    with right:
        with st.container(border=True):
            theme.card_title("Prediction")
            if arr is None:
                theme.empty_state("No image yet", "Upload an image on the left. Each trained model gives its estimate here.")
            elif not available:
                theme.empty_state("No trained model", "Train the Random Forest or the CNN first. Then predictions are available.")
            else:
                with friendly_errors():
                    models = available if model_choice == "Both models" else [model_choice]
                    columns = st.columns(len(models), gap="medium")
                    for column, model in zip(columns, models):
                        with column:
                            with st.spinner(f"Running {model}..."):
                                result = prediction.predict_array(model, arr)
                            stego = result["scores"][config.CLASS_NAMES[1]]
                            tone = "rose" if result["label"] == 1 else "mint"
                            st.markdown(f'<div class="ii-model">{model}</div>' + theme.ring(stego * 100, "stego score", tone)
                                        + f'<div class="ii-verdict {tone}">Likely {result["class_name"].lower()}</div>', unsafe_allow_html=True)
                            st.caption(f"Score: {result['score_meaning']}. An uncalibrated model output, not a guaranteed probability.")
                st.write("")
                theme.note("A <b>Cover</b> result does not prove an image is clean. Small payloads, other hiding methods and edited images can go undetected.")
        if arr is not None:
            with st.container(border=True):
                theme.card_title("Pixel statistics")
                st.dataframe(_image_statistics(arr), hide_index=True)
                st.caption("LSB ones close to 50% is typical for both random payload bits and noisy photographs, so this alone does not decide anything.")

    with st.expander("How to read a result"):
        st.markdown(
            "- The models study statistical patterns in the pixel bits: LSB statistics, neighbouring-pixel differences and high-pass residuals.\n"
            "- A *Stego* estimate means the image resembles the stego samples used in training. It is not proof that a secret exists.\n"
            "- Measured accuracy of each model is on **AI Analytics** and comes from the held-out test set only.")
