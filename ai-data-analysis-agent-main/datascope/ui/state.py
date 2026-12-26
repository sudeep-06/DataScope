"""Session state helpers for DataScope (multi-dataset, prep, dark mode, workspaces)."""

from __future__ import annotations

from typing import Any

import streamlit as st

from datascope.database import cleanup_database, create_multi_database, sanitize_table_name
from datascope.ingestion import LoadedDataset
from datascope.preprocessing import PrepPipeline
from datascope.profiling import (
    column_profile,
    compute_overview,
    multi_schema_hint,
    quality_checks,
)

_DATASET_KEYS = (
    "dataset",
    "datasets",
    "active_dataset_tag",
    "database",
    "dataset_digest",
    "schema_hint",
    "overview_metrics",
    "column_profile",
    "quality_checks",
    "prep_pipeline",
    "prep_log",
)


def init_state() -> None:
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("uploader_version", 0)
    st.session_state.setdefault("active_view", "Dashboard")
    st.session_state.setdefault("show_how_it_works", False)
    st.session_state.setdefault("entered_workspace", False)
    st.session_state.setdefault("dark_mode", False)
    st.session_state.setdefault("datasets", {})
    st.session_state.setdefault("active_dataset_tag", None)
    st.session_state.setdefault("show_sql_inspector", True)
    st.session_state.setdefault("viz_prefs", {})
    st.session_state.setdefault("llm_provider_id", "openrouter")
    st.session_state.setdefault("llm_model_id", "openrouter/free")
    st.session_state.setdefault("llm_base_url", "")
    st.session_state.setdefault("llm_max_tokens", 1200)
    st.session_state.setdefault("_session_api_keys", {})
    st.session_state.setdefault("prep_pipeline", PrepPipeline())
    st.session_state.setdefault("prep_log", [])


def navigate_to(view: str) -> None:
    """Callback: switch active workspace view and enter workspace mode."""
    st.session_state["entered_workspace"] = True
    st.session_state["active_view"] = view


def enter_workspace() -> None:
    """Callback: transition smoothly from the landing page to the main workspace."""
    st.session_state["entered_workspace"] = True
    st.session_state["active_view"] = "Dashboard"


def back_to_landing() -> None:
    """Callback: return to the standalone landing page."""
    st.session_state["entered_workspace"] = False
    st.session_state["active_view"] = "Dashboard"


def toggle_how_it_works() -> None:
    """Callback: toggle the interactive How It Works flow section."""
    st.session_state["show_how_it_works"] = not bool(
        st.session_state.get("show_how_it_works", False)
    )


def toggle_dark_mode() -> None:
    """Callback: toggle electric green light / dark mode."""
    st.session_state["dark_mode"] = not bool(st.session_state.get("dark_mode", False))


def register_dataset(
    loaded: LoadedDataset,
    tag: str | None = None,
    replace_all: bool = False,
    digest: str = "",
) -> str:
    """Add or replace a dataset in the multi-dataset workspace and rebuild DuckDB."""
    existing_map: dict[str, LoadedDataset] = (
        {} if replace_all else dict(st.session_state.get("datasets", {}))
    )
    table_tag = tag or sanitize_table_name(loaded.name, set(existing_map.keys()))
    existing_map[table_tag] = loaded

    frames_map = {t: ds.frame for t, ds in existing_map.items()}
    new_handle = create_multi_database(frames_map, primary_table=table_tag)

    old_handle = st.session_state.get("database")
    if old_handle is not None:
        cleanup_database(old_handle)

    metrics = compute_overview(loaded.frame)
    profile = column_profile(loaded.frame)
    checks = quality_checks(loaded.frame, metrics, loaded.truncated)
    hint = multi_schema_hint(frames_map, primary_table=table_tag)

    st.session_state["datasets"] = existing_map
    st.session_state["active_dataset_tag"] = table_tag
    st.session_state["dataset"] = loaded
    st.session_state["database"] = new_handle
    if digest:
        st.session_state["dataset_digest"] = digest
    st.session_state["schema_hint"] = hint
    st.session_state["overview_metrics"] = metrics
    st.session_state["column_profile"] = profile
    st.session_state["quality_checks"] = checks
    st.session_state["prep_pipeline"] = PrepPipeline()
    st.session_state["prep_log"] = []
    if replace_all:
        st.session_state["history"] = []
    return table_tag


def switch_active_dataset(tag: str) -> None:
    """Switch the primary active dataset among loaded tables."""
    datasets: dict[str, LoadedDataset] = dict(st.session_state.get("datasets", {}))
    if tag not in datasets:
        return
    loaded = datasets[tag]
    frames_map = {t: ds.frame for t, ds in datasets.items()}
    new_handle = create_multi_database(frames_map, primary_table=tag)
    old_handle = st.session_state.get("database")
    if old_handle is not None:
        cleanup_database(old_handle)

    metrics = compute_overview(loaded.frame)
    st.session_state["active_dataset_tag"] = tag
    st.session_state["dataset"] = loaded
    st.session_state["database"] = new_handle
    st.session_state["schema_hint"] = multi_schema_hint(frames_map, primary_table=tag)
    st.session_state["overview_metrics"] = metrics
    st.session_state["column_profile"] = column_profile(loaded.frame)
    st.session_state["quality_checks"] = quality_checks(loaded.frame, metrics, loaded.truncated)


def remove_dataset(tag: str) -> None:
    """Remove a single dataset from the multi-dataset workspace."""
    datasets: dict[str, LoadedDataset] = dict(st.session_state.get("datasets", {}))
    if tag not in datasets:
        return
    datasets.pop(tag)
    if not datasets:
        clear_dataset_state()
        return
    next_tag = next(iter(datasets))
    st.session_state["datasets"] = datasets
    switch_active_dataset(next_tag)


def clear_dataset_state() -> None:
    handle = st.session_state.get("database")
    if handle is not None:
        cleanup_database(handle)
    for key in _DATASET_KEYS:
        st.session_state.pop(key, None)
    st.session_state["datasets"] = {}
    st.session_state["active_dataset_tag"] = None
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
