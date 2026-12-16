"""Invisible Ink 2.0 - Streamlit entry point.  Run with:  streamlit run app.py"""
import streamlit as st

import config

st.set_page_config(page_title=config.APP_NAME, page_icon=":material/lock:", layout="wide", initial_sidebar_state="expanded")

from interface import about, analytics, dashboard, detection, experiments, hide, reveal, theme, training  # noqa: E402
from interface.common import inject_css, set_page  # noqa: E402

PAGES = {
    "Dashboard": dashboard.render,
    "Hide Message": hide.render_message,
    "Hide Files": hide.render_files,
    "Reveal Hidden Data": reveal.render,
    "AI Steganography Detection": detection.render,
    "Model Training": training.render,
    "AI Analytics": analytics.render,
    "Payload Experiments": experiments.render,
    "About Project": about.render,
}

# (group title, [(page, material icon), ...]) - the group title is empty for the first block
NAV = [
    ("", [("Dashboard", "space_dashboard")]),
    ("Secure messaging", [("Hide Message", "lock"), ("Hide Files", "folder_zip"), ("Reveal Hidden Data", "lock_open")]),
    ("AI detection", [("AI Steganography Detection", "radar"), ("Model Training", "model_training"),
                      ("AI Analytics", "insights"), ("Payload Experiments", "science")]),
    ("Project", [("About Project", "info")]),
]


def sidebar() -> None:
    current = st.session_state["nav"]
    with st.sidebar:
        st.markdown(theme.brand(config.APP_NAME, "Hide it. Lock it. Detect it."), unsafe_allow_html=True)
        for group, items in NAV:
            if group:
                st.markdown(f'<div class="ii-nav-group">{group}</div>', unsafe_allow_html=True)
            for page, icon in items:
                st.button(page, key=f"nav_{page}", icon=f":material/{icon}:", on_click=set_page, args=(page,),
                          type="primary" if page == current else "secondary")
        st.markdown('<div class="ii-side-foot"><b>Private by design.</b><br>Passwords, images and files never leave this computer.</div>',
                    unsafe_allow_html=True)


def main() -> None:
    config.ensure_directories()
    inject_css()
    if "nav" not in st.session_state:
        st.session_state["nav"] = "Dashboard"
    sidebar()
    PAGES[st.session_state["nav"]]()


main()
