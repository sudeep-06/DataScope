"""Dashboard: landing header, dataset upload, and dataset status."""

from __future__ import annotations

import hashlib

import streamlit as st

from datascope import config, theme
from datascope.database import DatabaseError, cleanup_database, create_database
from datascope.ingestion import (
    DatasetError,
    LoadedDataset,
    list_sheets,
    read_dataset,
    validate_upload,
)
from datascope.profiling import (
    column_profile,
    compute_overview,
    quality_checks,
    schema_hint,
)
from datascope.ui import components


def _chips_html() -> str:
    chips = [
        "CSV",
        "XLSX",
        f"Max size: {config.MAX_UPLOAD_MB} MB",
        f"Max rows: {config.MAX_ROWS:,}",
        "Temporary session storage",
    ]
    return '<div class="ds-chip-row">' + "".join(
        theme.chip(item) for item in chips
    ) + "</div>"


def _process_upload(uploaded, current: LoadedDataset | None) -> tuple[LoadedDataset | None, bool]:
    """Validate and load an uploaded file into session state.

    Returns the active dataset and a flag that says whether it was loaded in
    this run.
    """
    if uploaded is None:
        return current, False

    try:
        content = uploaded.getvalue()
        filename = validate_upload(uploaded.name, content)
        content_digest = hashlib.sha256(content).hexdigest()
        sheet: str | None = None
        if filename.lower().endswith(".xlsx"):
            sheets = list_sheets(content)
            if len(sheets) > 1:
                sheet = st.selectbox(
                    "Worksheet",
                    sheets,
                    key=f"worksheet_{content_digest[:16]}",
                )
            else:
                sheet = sheets[0]
                theme.small_note(f"Worksheet: {sheet}")

        digest = f"{content_digest}:{sheet}"
        if st.session_state.get("dataset_digest") == digest:
            return current, False

        loaded = read_dataset(filename, content, sheet)
        handle = create_database(loaded.frame)
        try:
            metrics = compute_overview(loaded.frame)
            profile = column_profile(loaded.frame)
            checks = quality_checks(loaded.frame, metrics, loaded.truncated)
            hint = schema_hint(loaded.frame)
        except Exception:
            cleanup_database(handle)
            raise

        old_handle = st.session_state.get("database")
        if old_handle is not None:
            cleanup_database(old_handle)

        st.session_state["dataset"] = loaded
        st.session_state["database"] = handle
        st.session_state["dataset_digest"] = digest
        st.session_state["schema_hint"] = hint
        st.session_state["overview_metrics"] = metrics
        st.session_state["column_profile"] = profile
        st.session_state["quality_checks"] = checks
        st.session_state["history"] = []
        return loaded, True
    except DatasetError as error:
        st.error(str(error))
    except DatabaseError as error:
        st.error(str(error))
    except Exception:
        st.error("The dataset could not be loaded. Check the file and try again.")
    return current, False


def _render_upload_panel(dataset: LoadedDataset | None) -> tuple[LoadedDataset | None, bool]:
    version = int(st.session_state.get("uploader_version", 0))
    with st.container(border=True):
        theme.section_header(
            "Upload a dataset",
            "Supported formats: CSV and XLSX. Files are profiled and loaded into a temporary session database.",
        )
        st.markdown(_chips_html(), unsafe_allow_html=True)
        uploaded = st.file_uploader(
            "Choose a CSV or XLSX file",
            type=config.UPLOAD_TYPES,
            key=f"dataset_uploader_{version}",
            label_visibility="collapsed",
            help=(
                f"Upload a .csv or .xlsx file up to {config.MAX_UPLOAD_MB} MB. "
                f"Only the first {config.MAX_ROWS:,} rows are loaded."
            ),
        )
    return _process_upload(uploaded, dataset)


def _render_dataset_card(dataset: LoadedDataset) -> None:
    metrics = st.session_state.get("overview_metrics")
    if metrics is None:
        metrics = compute_overview(dataset.frame)
    components.status_banner(
        "good",
        "Dataset ready",
        f"{dataset.name} · {metrics.rows:,} rows × {metrics.columns:,} columns",
    )
    if dataset.truncated:
        st.warning(
            f"Only the first {config.MAX_ROWS:,} rows were loaded from this file."
        )
    with st.container(border=True):
        theme.section_header(
            "Current dataset",
            "Dataset details and session storage status.",
        )
        components.dataset_details(dataset, metrics)
        theme.small_note(
            "This session uses a temporary DuckDB database. Use Clear session in "
            "the sidebar to remove the dataset and conversation."
        )


def render_dashboard(dataset: LoadedDataset | None) -> None:
    theme.hero()
    current, loaded_now = _render_upload_panel(dataset)
    if loaded_now:
        # Rerun so the sidebar and all views show the new dataset state.
        st.rerun()

    if current is None:
        with st.container(border=True):
            components.empty_state(
                "No dataset loaded yet",
                "Upload a CSV or XLSX file to profile columns, build charts, and ask questions with the AI analyst.",
            )
        return

    _render_dataset_card(current)
