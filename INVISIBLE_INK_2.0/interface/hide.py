"""Hide Message and Hide Files pages."""
from __future__ import annotations

import streamlit as st

import config
from interface import theme
from interface.common import format_bytes, friendly_errors
from security.capacity import build_capacity_report
from security.encryption import encrypt_package, validate_password
from security.errors import CapacityError, InvalidInputError
from security.file_handler import package_files, package_text
from security.steganography import count_changed_values, embed_payload, image_to_png_bytes, load_image

COVER_TYPES = ["png", "jpg", "jpeg", "bmp"]


def _capacity_panel(report) -> None:
    c1, c2 = st.columns(2)
    c1.markdown(theme.tile("Image size", f"{report.width} x {report.height}", "pixels"), unsafe_allow_html=True)
    c2.markdown(theme.tile("Capacity", format_bytes(report.capacity_bytes), "maximum encrypted data"), unsafe_allow_html=True)
    st.write("")
    c3, c4 = st.columns(2)
    c3.markdown(theme.tile("Required", format_bytes(report.required_bytes), "after encryption"), unsafe_allow_html=True)
    c4.markdown(theme.tile("Remaining", format_bytes(report.remaining_bytes) if report.fits else "none",
                           "free space" if report.fits else "too large", "mint" if report.fits else "rose"), unsafe_allow_html=True)
    st.write("")
    st.progress(min(report.usage_percent / 100, 1.0), text=f"Capacity used: {report.usage_percent:.1f}%")
    if report.fits:
        st.success("The data fits inside this image.")
    else:
        st.error(f"The data is too large for this image by {format_bytes(-report.remaining_bytes)}. "
                 f"Use a larger image or hide less data (maximum for this image: {format_bytes(report.max_package_bytes)}).")


def _hide_workflow(prefix: str, secret_ui, header: tuple[str, str]) -> None:
    """Shared layout: cover + secret on the left; capacity + password on the right."""
    theme.page_header(header[0], header[1], [("AES-256-GCM", "ember"), ("Lossless PNG output", "mint")])
    left, right = st.columns([1.1, 1], gap="large")

    with left:
        with st.container(border=True):
            theme.step_head(1, "Choose a cover image", "The picture that will carry your secret. PNG works best.")
            cover_file = st.file_uploader("Cover image", type=COVER_TYPES, key=f"{prefix}_cover", label_visibility="collapsed")
            image = None
            if cover_file is not None:
                with friendly_errors():
                    image = load_image(cover_file.getvalue())
                    if cover_file.name.lower().endswith((".jpg", ".jpeg")):
                        st.warning("JPEG cover images are converted to lossless PNG. The output will be a PNG file.")
                    st.image(image, caption=f"{cover_file.name} ({image.width} x {image.height})", width=340)
        with st.container(border=True):
            theme.step_head(2, secret_ui.title, secret_ui.hint)
            package = None
            with friendly_errors():
                package = secret_ui.render()

    with right:
        with st.container(border=True):
            theme.step_head(3, "Check the capacity", "Your data must fit inside the picture.")
            if image is not None and package is not None:
                _capacity_panel(build_capacity_report(image.width, image.height, len(package)))
            else:
                theme.empty_state("Waiting for your input", "Add a cover image and your secret to see how much space is used.")
        with st.container(border=True):
            theme.step_head(4, "Set a password", f"At least {config.MIN_PASSWORD_LENGTH} characters. It is never stored.")
            password = st.text_input("Password", type="password", key=f"{prefix}_pw")
            confirm = st.text_input("Confirm password", type="password", key=f"{prefix}_pw2")
            go = st.button("Encrypt and hide", type="primary", icon=":material/lock:", key=f"{prefix}_go")

    result_key = f"{prefix}_result"
    if go:
        st.session_state.pop(result_key, None)
        with friendly_errors():
            if image is None:
                raise InvalidInputError("Please upload a cover image.")
            if package is None:
                raise InvalidInputError("Please provide the data to hide.")
            validate_password(password)
            if password != confirm:
                raise InvalidInputError("The two passwords do not match.")
            report = build_capacity_report(image.width, image.height, len(package))
            if not report.fits:
                raise CapacityError("The data is too large for this image. See the capacity panel.")
            with st.spinner("Encrypting with AES-256-GCM and embedding..."):
                payload = encrypt_package(package, password)
                stego = embed_payload(image, payload)
                changed, total = count_changed_values(image, stego)
                st.session_state[result_key] = {
                    "png": image_to_png_bytes(stego), "name": f"stego_{cover_file.name.rsplit('.', 1)[0]}.png",
                    "embedded": len(payload), "changed": changed, "total": total,
                }

    result = st.session_state.get(result_key)
    if result:
        st.write("")
        with st.container(border=True):
            img_col, info_col = st.columns([1, 1.1], gap="large", vertical_alignment="center")
            img_col.image(result["png"], caption="Stego image. It looks like the original.", width=340)
            with info_col:
                st.markdown(theme.chip("Hidden successfully", "mint"), unsafe_allow_html=True)
                st.markdown(f"### {format_bytes(result['embedded'])} of encrypted data is now inside the pixels")
                st.caption(f"{result['changed']:,} of {result['total']:,} colour values changed "
                           f"({result['changed'] / result['total'] * 100:.2f}%). Each change is at most 1 out of 255.")
                d1, d2 = st.columns(2)
                d1.download_button("Download stego PNG", result["png"], file_name=result["name"], mime="image/png",
                                   icon=":material/download:", key=f"{prefix}_dl")
                if d2.button("Clear from memory", key=f"{prefix}_clear", icon=":material/delete:"):
                    st.session_state.pop(result_key, None)
                    st.rerun()
                st.warning("Share the PNG as a file, without editing, resizing or re-compressing it. Screenshots and "
                           "chat apps that compress images destroy the hidden data.")


class _MessageInput:
    title, hint = "Write your secret", "Any text, in any language."

    def render(self):
        text = st.text_area("Secret message", height=170, key="hide_msg_text", label_visibility="collapsed",
                            placeholder="Type the confidential message here...")
        return package_text(text) if text.strip() else None


class _FilesInput:
    title, hint = "Add your files", f"PDF, DOCX, XLSX, TXT, images, ZIP and more. Up to {config.MAX_HIDDEN_DATA_MB} MB in total."

    def render(self):
        uploads = st.file_uploader("Files to hide", accept_multiple_files=True, key="hide_files_upload", label_visibility="collapsed")
        if not uploads:
            return None
        st.caption(f"{len(uploads)} file(s), {format_bytes(sum(f.size for f in uploads))} in total. Several files are zipped before encryption.")
        return package_files([(f.name, f.getvalue()) for f in uploads])


def render_message() -> None:
    _hide_workflow("hide_msg", _MessageInput(), ("Hide a message",
                   "Encrypt a secret text and hide it inside a picture that looks completely ordinary."))


def render_files() -> None:
    _hide_workflow("hide_files", _FilesInput(), ("Hide files",
                   "Lock real files inside a PNG image. They come back byte for byte identical."))
