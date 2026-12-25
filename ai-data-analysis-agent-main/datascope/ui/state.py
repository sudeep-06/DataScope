"""Session state helpers for DataScope."""

from __future__ import annotations

import streamlit as st

from datascope.database import cleanup_database

_DATASET_KEYS = (
    "dataset",
    "database",
    "dataset_digest",
    "schema_hint",
    "overview_metrics",
    "column_profile",
    "quality_checks",
)


def init_state() -> None:
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("uploader_version", 0)
    st.session_state.setdefault("active_view", "Dashboard")
    st.session_state.setdefault("show_how_it_works", False)


def navigate_to(view: str) -> None:
    """Callback: switch active workspace view."""
    st.session_state["active_view"] = view


def toggle_how_it_works() -> None:
    """Callback: toggle the interactive How It Works flow section."""
    st.session_state["show_how_it_works"] = not bool(
        st.session_state.get("show_how_it_works", False)
    )


def clear_dataset_state() -> None:
    handle = st.session_state.get("database")
    if handle is not None:
        cleanup_database(handle)
    for key in _DATASET_KEYS:
        st.session_state.pop(key, None)
    st.session_state["history"] = []
    st.session_state["active_view"] = "Dashboard"


def clear_session() -> None:
    """Callback: remove the current dataset, temporary database, and chat."""
    clear_dataset_state()
    st.session_state["uploader_version"] = (
        int(st.session_state.get("uploader_version", 0)) + 1
    )


def clear_conversation() -> None:
    """Callback: remove the AI analyst conversation history."""
    st.session_state["history"] = []
