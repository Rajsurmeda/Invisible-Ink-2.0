"""Dashboard page."""
from __future__ import annotations

import importlib.util

import streamlit as st

import config
from ai import dataset as ds
from ai import prediction
from ai.evaluation import load_metrics
from interface import theme
from interface.common import set_page


def _meter(label: str, value: float) -> str:
    pct = max(0.0, min(1.0, value)) * 100
    return (f'<div style="margin:9px 0"><div style="display:flex;justify-content:space-between;font-size:.82rem;color:#cdbfae;margin-bottom:5px">'
            f'<span>{label}</span><span style="font-family:var(--mono)">{value:.2f}</span></div>'
            f'<div style="height:7px;border-radius:99px;background:rgba(255,232,214,.09)"><div style="width:{pct:.0f}%;height:7px;border-radius:99px;'
            f'background:linear-gradient(90deg,var(--ember),var(--ember2))"></div></div></div>')


def render() -> None:
    status = ds.dataset_status()
    rf, cnn = load_metrics(config.RF_DIR), load_metrics(config.CNN_DIR)
    rf_ready, cnn_ready = prediction.is_trained(prediction.RF_NAME), prediction.is_trained(prediction.CNN_NAME)
    tf_ready = importlib.util.find_spec("tensorflow") is not None

    # ---- hero
    with st.container(border=True, key="hero"):
        left, right = st.columns([1.1, 1], gap="medium", vertical_alignment="center")
        with left:
            st.markdown(theme.chip("Runs locally on this computer", "mint") + " " + theme.chip("AES-256-GCM", "ember"), unsafe_allow_html=True)
            st.markdown('<div class="ii-hero-title">Write secrets into the pixels.</div>'
                        '<div class="ii-hero-text">Lock a message or file with a password, hide it inside an ordinary PNG, '
                        'and let two AI models learn to spot the difference.</div>', unsafe_allow_html=True)
            b1, b2, _ = st.columns([1, 1, 0.3])
            b1.button("Hide a message", type="primary", icon=":material/lock:", key="hero_hide", on_click=set_page, args=("Hide Message",))
            b2.button("Detect an image", icon=":material/radar:", key="hero_detect", on_click=set_page, args=("AI Steganography Detection",))
        with right:
            st.markdown(theme.loupe_visual(), unsafe_allow_html=True)

    st.write("")
    # ---- journey + status
    col_a, col_b = st.columns([1.55, 1], gap="medium")
    with col_a:
        with st.container(border=True):
            theme.card_title("How a secret travels")
            st.markdown(theme.flow([
                ("Input", "Message or files", "Text or any file type, packaged with its SHA-256 fingerprint."),
                ("Lock", "AES-256-GCM", "Key from your password with Scrypt. Fresh salt and nonce every time."),
                ("Hide", "LSB embedding", "One bit per colour value, spread across the image."),
                ("Output", "Lossless PNG", "Looks unchanged. Only the password holder can read it."),
            ]), unsafe_allow_html=True)
            st.write("")
            st.caption("The AI module works the other way round: it studies the same pixel statistics to estimate "
                       "whether an image carries data hidden by this method.")
    with col_b:
        with st.container(border=True):
            theme.card_title("System status")
            if status["metadata"] and status["covers"] >= config.MIN_RECOMMENDED_COVERS:
                ds_row = theme.status_row("Dataset", f"{status['covers']} covers, {status['stegos']} stego", "ready", "mint")
            elif status["metadata"]:
                ds_row = theme.status_row("Dataset", f"{status['covers']} covers (small)", "small", "amber")
            else:
                ds_row = theme.status_row("Dataset", "Not prepared yet", "missing", "")
            st.markdown(
                ds_row
                + theme.status_row("Random Forest", f"Trained {rf['trained_at'][:10]}" if rf_ready and rf else "Needs training",
                                   "trained" if rf_ready else "not trained", "mint" if rf_ready else "")
                + theme.status_row("CNN", f"Trained {cnn['trained_at'][:10]}" if cnn_ready and cnn else "Needs training",
                                   "trained" if cnn_ready else "not trained", "mint" if cnn_ready else "")
                + theme.status_row("TensorFlow", "Required for the CNN", "installed" if tf_ready else "missing", "mint" if tf_ready else "rose"),
                unsafe_allow_html=True)

    st.write("")
    # ---- numbers
    t1, t2, t3, t4 = st.columns(4, gap="medium")
    t1.markdown(theme.tile("Cover images", f"{status['covers']:,}", "original pictures", "ember"), unsafe_allow_html=True)
    t2.markdown(theme.tile("Stego images", f"{status['stegos']:,}", "with hidden random data"), unsafe_allow_html=True)
    t3.markdown(theme.tile("Random Forest F1", f"{rf['test']['f1']:.2f}" if rf else "n/a", "measured on the test split" if rf else "train a model to see it",
                           theme.score_tone(rf["test"]["f1"]) if rf else ""), unsafe_allow_html=True)
    t4.markdown(theme.tile("CNN F1", f"{cnn['test']['f1']:.2f}" if cnn else "n/a", "measured on the test split" if cnn else "train a model to see it",
                           theme.score_tone(cnn["test"]["f1"]) if cnn else ""), unsafe_allow_html=True)

    st.write("")
    # ---- results + shortcuts
    col_c, col_d = st.columns([1.2, 1], gap="medium")
    with col_c:
        with st.container(border=True):
            theme.card_title("Latest model results")
            if rf or cnn:
                cols = st.columns(2 if (rf and cnn) else 1, gap="large")
                for column, (name, metrics) in zip(cols, [(n, m) for n, m in (("Random Forest", rf), ("CNN", cnn)) if m]):
                    with column:
                        t = metrics["test"]
                        st.markdown(f'<div style="font-weight:640;margin-bottom:4px">{name}</div>'
                                    + _meter("Accuracy", t["accuracy"]) + _meter("Precision", t["precision"])
                                    + _meter("Recall", t["recall"]) + _meter("F1-score", t["f1"]), unsafe_allow_html=True)
                st.caption("All values come from images the models never saw during training.")
            else:
                theme.empty_state("No results yet", "Prepare the dataset and train a model. Real measured results will appear here.")
                st.write("")
                st.button("Open Model Training", key="dash_train", icon=":material/model_training:", on_click=set_page, args=("Model Training",))
    with col_d:
        with st.container(border=True):
            theme.card_title("Jump to")
            shortcuts = [("Hide Files", "folder_zip"), ("Reveal Hidden Data", "lock_open"), ("AI Analytics", "insights"), ("Payload Experiments", "science")]
            for i, (page, icon) in enumerate(shortcuts):
                st.button(page, key=f"quick_{i}", icon=f":material/{icon}:", on_click=set_page, args=(page,))
            if not tf_ready:
                st.caption("TensorFlow is not installed, so the CNN is unavailable. Everything else works.")
