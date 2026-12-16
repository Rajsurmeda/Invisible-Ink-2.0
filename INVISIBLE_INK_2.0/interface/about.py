"""About Project page."""
from __future__ import annotations

import streamlit as st

import config
from interface import theme


def _card(title: str, body: str) -> None:
    st.markdown(f'<div class="ii-card"><h4>{title}</h4><div style="color:#cdbfae;font-size:.9rem;line-height:1.65">{body}</div></div>', unsafe_allow_html=True)


def render() -> None:
    theme.page_header("About the project", f"{config.APP_NAME}, version {config.APP_VERSION}. {config.APP_SUBTITLE}.",
                      [("University project", ""), ("HITMS", "")])
    st.markdown("An educational project that joins the Information Security Lab and Artificial Intelligence Lab proposals at "
                "Hyderabad Institute for Technology and Management Sciences.")
    a, b, c = st.columns(3, gap="medium")
    with a:
        _card("Hiding", "The message or files are packaged with a SHA-256 hash, locked with <b>AES-256-GCM</b> using a key from your password "
                        "(<b>Scrypt</b>, random salt, fresh nonce), and written into the least significant bit of the red, green and blue values of a PNG. "
                        "A 17-byte header lets the reader find and validate the payload.")
    with b:
        _card("Revealing", "The header is read, its length is checked against the image size, the body bits are extracted, and AES-GCM verifies "
                           "and decrypts them. A wrong password or any modification fails authentication, so nothing is shown.")
    with c:
        _card("Detecting", "A <b>Random Forest</b> studies about 100 statistical features. A <b>CNN</b> reads a 128 x 128 window as 9 channels: "
                           "pixels, residual and LSB planes. Images are never resized, because resizing erases the pattern.")
    d, e = st.columns(2, gap="medium")
    with d:
        _card("Security notes", "Passwords are never stored. Uploaded data stays in memory and is not saved by default. Everything runs locally. "
                                "Models load only from the local <code>models/</code> folder after a checksum check. Use a strong, unique password.")
        _card("Technologies", "Python, Streamlit, Pillow, NumPy, cryptography, scikit-learn, TensorFlow and Keras, pandas, Matplotlib, joblib, pytest.")
    with e:
        _card("Limitations", "Hidden data survives only in lossless PNG. Resizing, screenshots, cropping or JPEG compression destroy it. "
                             "The AI detectors know only this project's LSB method with random payloads, give estimates, and can raise false alarms "
                             "or miss small payloads. Metrics are only as good as the team's dataset. This is a prototype and has not been security-audited.")
