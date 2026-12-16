"""Dataset preparation and Model Training page."""
from __future__ import annotations

from pathlib import Path

import streamlit as st

import config
from ai import dataset as ds
from ai import prediction
from ai.evaluation import load_metrics
from interface import theme
from interface.common import friendly_errors


def _progress_callbacks(label: str):
    bar = st.progress(0.0, text=label)

    def fraction(value: float, message: str) -> None:
        bar.progress(min(max(value, 0.0), 1.0), text=message)

    def counted(current: int, total: int, message: str) -> None:
        bar.progress(min(current / max(total, 1), 1.0), text=message)

    return fraction, counted


def _dataset_section() -> dict | None:
    status = ds.dataset_status()
    report = None
    with st.container(border=True):
        theme.step_head(1, "Dataset", "Cover images and matching stego images, split without leakage (70 / 15 / 15).")
        c1, c2, c3 = st.columns(3, gap="medium")
        c1.markdown(theme.tile("Cover images", f"{status['covers']:,}", "originals", "ember"), unsafe_allow_html=True)
        c2.markdown(theme.tile("Stego images", f"{status['stegos']:,}", "with hidden data"), unsafe_allow_html=True)
        c3.markdown(theme.tile("metadata.csv", "found" if status["metadata"] else "missing", "labels and sources",
                               "mint" if status["metadata"] else "amber"), unsafe_allow_html=True)
        st.write("")
        if status["metadata"]:
            with friendly_errors():
                report = ds.validate_dataset(ds.load_metadata())
                for message in report["errors"]:
                    st.error(message)
                for message in report["warnings"]:
                    st.warning(message)
                if report["ok"] and not report["warnings"]:
                    st.success("Dataset validation passed.")
        else:
            theme.note("No dataset yet. Add your own or properly licensed images below, then generate the stego images.")

        with st.expander("Prepare the dataset from my images", expanded=not status["metadata"]):
            st.caption("Use photos taken by the team, or images whose licence allows this educational use. "
                       "Images are converted to lossless PNG and downscaled (longest side 512 px by default).")
            folder = st.text_input("Folder containing your images", placeholder=r"C:\Users\you\Pictures\project_photos")
            note = st.text_input("Source and licence note", placeholder="Photos taken by team members")
            a, b = st.columns(2)
            limit = a.number_input("Maximum covers to add", 1, 5000, 1000)
            max_side = b.number_input("Maximum image side (px)", 128, 2048, config.DEFAULT_MAX_COVER_SIDE, step=64)
            if st.button("Add cover images", key="prep_covers", icon=":material/add_photo_alternate:"):
                with friendly_errors():
                    _, counted = _progress_callbacks("Preparing covers...")
                    result = ds.prepare_cover_images(Path(folder), source_note=note, limit=int(limit), max_side=int(max_side), progress=counted)
                    st.success(f"Added {result['added']} cover images. Total covers: {result['total_covers']}.")
                    if result["skipped"]:
                        st.caption(f"Skipped {len(result['skipped'])} file(s): " + "; ".join(f"{n} ({r})" for n, r in result["skipped"][:8]))
            st.divider()
            ratios = st.multiselect("Payload ratios for the stego images", [0.05, 0.10, 0.25, 0.50, 0.75, 1.00],
                                    default=list(config.PAYLOAD_RATIOS), format_func=lambda r: f"{r:.0%}")
            seed = st.number_input("Random seed", 0, 10_000_000, config.RANDOM_SEED)
            if st.button("Generate stego images and metadata.csv", key="gen_stego", icon=":material/auto_fix_high:"):
                with friendly_errors():
                    if not ratios:
                        st.error("Select at least one payload ratio.")
                    else:
                        _, counted = _progress_callbacks("Generating stego images...")
                        df = ds.generate_stego_dataset(ratios=tuple(ratios), seed=int(seed), progress=counted)
                        st.success(f"Created {int((df['label'] == 1).sum())} stego images.")
                        st.rerun()
    return report


def _model_cards(report: dict | None) -> None:
    ready = bool(report and report["ok"])
    seed = config.RANDOM_SEED
    st.write("")
    theme.step_head(2, "Train the models", "Training uses the train split. The test split is only used for the final evaluation.")
    if not ready:
        theme.note("Training unlocks when the dataset validates without errors.")
    left, right = st.columns(2, gap="large")
    with left:
        with st.container(border=True, key="model_rf"):
            metrics = load_metrics(config.RF_DIR)
            st.markdown(f"### Random Forest  \n" + (theme.chip(f"Trained {metrics['trained_at'][:10]}", "mint") if metrics else theme.chip("Not trained")),
                        unsafe_allow_html=True)
            st.caption("About 100 statistical features. Seconds to a few minutes.")
            with st.expander("What it measures"):
                st.markdown("Intensity histograms, least-significant-bit statistics, pairs-of-values counts, neighbouring-pixel differences and high-pass residuals for each colour channel.")
            if metrics:
                st.markdown(theme.tile("Test F1", f"{metrics['test']['f1']:.2f}", f"trained in {metrics['training_seconds']} s", theme.score_tone(metrics['test']['f1'])), unsafe_allow_html=True)
            st.write("")
            if st.button("Train Random Forest", type="primary", disabled=not ready, key="train_rf", icon=":material/forest:"):
                with friendly_errors():
                    from ai.train_random_forest import train_random_forest
                    fraction, _ = _progress_callbacks("Starting...")
                    result = train_random_forest(seed=seed, progress=fraction)
                    prediction.clear_model_cache()
                    st.success(f"Trained in {result['training_seconds']} s. Test F1 = {result['test']['f1']:.3f}. See AI Analytics.")
    with right:
        with st.container(border=True, key="model_cnn"):
            metrics = load_metrics(config.CNN_DIR)
            st.markdown(f"### CNN  \n" + (theme.chip(f"Trained {metrics['trained_at'][:10]}", "mint") if metrics else theme.chip("Not trained")),
                        unsafe_allow_html=True)
            st.caption("A 128 px window as 9 channels. Minutes to an hour on a CPU.")
            with st.expander("Training settings"):
                epochs = st.slider("Epochs (maximum)", 1, 50, config.CNN_EPOCHS)
                batch = st.select_slider("Batch size", [8, 16, 32, 64], value=config.CNN_BATCH_SIZE)
            if metrics:
                st.markdown(theme.tile("Test F1", f"{metrics['test']['f1']:.2f}", f"trained in {metrics['training_seconds']} s", theme.score_tone(metrics['test']['f1'])), unsafe_allow_html=True)
            st.write("")
            if st.button("Train CNN", type="primary", disabled=not ready, key="train_cnn", icon=":material/neurology:"):
                with friendly_errors():
                    from ai.train_cnn import train_cnn
                    fraction, _ = _progress_callbacks("Starting...")
                    result = train_cnn(seed=seed, epochs=int(epochs), batch_size=int(batch), progress=fraction)
                    prediction.clear_model_cache()
                    st.success(f"Trained in {result['training_seconds']} s. Test F1 = {result['test']['f1']:.3f}. See AI Analytics.")


def render() -> None:
    theme.page_header("Model training", "Prepare the dataset, then train the Random Forest and the CNN. Everything runs on this computer.",
                      [("Grouped split, no leakage", "mint"), (f"Seed {config.RANDOM_SEED}", "")])
    report = _dataset_section()
    _model_cards(report)
