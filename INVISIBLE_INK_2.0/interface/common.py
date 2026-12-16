"""Shared UI helpers: theme CSS, error display, formatting."""
from __future__ import annotations

import logging
from contextlib import contextmanager

import streamlit as st

from ai.errors import AIModuleError
from security.errors import SecurityModuleError

logger = logging.getLogger("invisible_ink")

from interface.theme import inject_css  # noqa: E402,F401  (re-exported for app.py)


def format_bytes(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if abs(value) < 1024 or unit == "GB":
            return f"{value:,.0f} {unit}" if unit == "B" else f"{value:,.2f} {unit}"
        value /= 1024
    return f"{size} B"


def set_page(name: str) -> None:
    """Callback used by quick-navigation buttons."""
    st.session_state["nav"] = name


@contextmanager
def friendly_errors():
    """Show user-friendly messages instead of Python tracebacks."""
    try:
        yield
    except (SecurityModuleError, AIModuleError) as exc:
        st.error(str(exc))
    except Exception:  # unexpected: log details, show a generic message
        logger.exception("Unexpected error")
        st.error("Something unexpected went wrong. Please check your input and try again. "
                 "Details were written to the terminal window.")


def limitations_note() -> None:
    st.info(
        "**Important:** AI predictions are statistical estimates, not guarantees. The detectors are trained only on "
        "images modified with this project's LSB method (random payloads in PNG images). They can miss other "
        "hiding methods, small payloads, or images that were resized or re-compressed, and they can raise false alarms."
    )
