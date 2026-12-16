"""Reveal Hidden Data page."""
from __future__ import annotations

import streamlit as st

from interface import theme
from interface.common import format_bytes, friendly_errors
from security.decryption import decrypt_payload
from security.errors import InvalidInputError
from security.file_handler import ARCHIVE_NAME, KIND_ARCHIVE, unpack_package
from security.steganography import extract_payload, load_image


def render() -> None:
    theme.page_header("Reveal hidden data", "Read the secret back out of a stego image with the right password.",
                      [("Integrity checked with SHA-256", "mint")])
    left, right = st.columns([1, 1.2], gap="large")

    with left:
        with st.container(border=True):
            theme.step_head(1, "Upload the stego image", "It must be the original PNG file, unedited.")
            upload = st.file_uploader("Stego image (PNG)", type=["png"], key="reveal_upload", label_visibility="collapsed")
            if upload is not None:
                st.caption(f"{upload.name}, {format_bytes(upload.size)}")
        with st.container(border=True):
            theme.step_head(2, "Enter the password", "The same password that was used to hide the data.")
            password = st.text_input("Password", type="password", key="reveal_pw")
            go = st.button("Extract and decrypt", type="primary", icon=":material/lock_open:", key="reveal_go")

    if go:
        st.session_state.pop("reveal_result", None)
        with friendly_errors():
            if upload is None:
                raise InvalidInputError("Please upload a stego PNG image.")
            image = load_image(upload.getvalue(), require_png=True)
            with st.spinner("Reading hidden bits and decrypting..."):
                payload = extract_payload(image)
                recovered = unpack_package(decrypt_payload(payload, password))
            st.session_state["reveal_result"] = {"data": recovered, "payload_size": len(payload)}

    with right:
        with st.container(border=True):
            theme.card_title("Recovered data")
            result = st.session_state.get("reveal_result")
            if not result:
                theme.empty_state("Nothing revealed yet", "Upload a stego image and enter its password. The message or files appear here.")
                return
            data = result["data"]
            ok_chip = theme.chip("Integrity verified", "mint") if data.integrity_ok else theme.chip("Integrity check failed", "rose")
            st.markdown(theme.chip("Decrypted", "ember") + " " + ok_chip + " " + theme.chip(f"{format_bytes(result['payload_size'])} embedded"),
                        unsafe_allow_html=True)
            st.write("")
            if data.is_text:
                st.text_area("Message", data.text, height=170, key="reveal_text_view", disabled=True)
            else:
                for index, (name, content) in enumerate(data.files):
                    c1, c2 = st.columns([3, 1], vertical_alignment="center")
                    c1.markdown(f"**{name}**  \n<span style='color:var(--muted);font-size:.8rem'>{format_bytes(len(content))}</span>", unsafe_allow_html=True)
                    c2.download_button("Download", content, file_name=name.split("/")[-1], key=f"reveal_dl_{index}", icon=":material/download:")
                if data.kind == KIND_ARCHIVE:
                    st.download_button("Download all as ZIP", data.content, file_name=ARCHIVE_NAME, mime="application/zip",
                                       key="reveal_dl_zip", icon=":material/folder_zip:")
            st.markdown(theme.hash_block("Original SHA-256 (stored before encryption)", data.stored_sha256)
                        + theme.hash_block("Recovered SHA-256 (computed now)", data.computed_sha256), unsafe_allow_html=True)
            if data.integrity_ok:
                st.success("The recovered data is identical to what was hidden.")
            else:
                st.error("Integrity check FAILED: the recovered data differs from the original.")
            st.caption("A matching hash proves the data is unchanged. Confidentiality comes from AES-GCM encryption.")
            if st.button("Clear recovered data from memory", key="reveal_clear", icon=":material/delete:"):
                st.session_state.pop("reveal_result", None)
                st.rerun()
