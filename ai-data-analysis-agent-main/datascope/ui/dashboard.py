"""Dashboard: landing page with How It Works flow, dataset upload, and status."""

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
from datascope.ui import components, state


def _chips_html() -> str:
    chips = [
        "CSV",
        "XLSX",
        f"Up to {config.MAX_UPLOAD_MB} MB",
        f"Up to {config.MAX_ROWS:,} rows",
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


def _render_upload_panel(dataset: LoadedDataset | None, title: str = "Upload a dataset") -> tuple[LoadedDataset | None, bool]:
    version = int(st.session_state.get("uploader_version", 0))
    with st.container(border=True):
        theme.section_header(
            title,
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


def _render_quick_actions() -> None:
    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    theme.section_header(
        "Continue exploring",
        "Jump straight into the focused workspace you need.",
    )
    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        with st.container(border=True):
            st.markdown("**Dataset overview**")
            theme.small_note("Metrics, quality checks, missing values, and column preview.")
            st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
            st.button(
                "Open overview",
                key="cta_open_overview",
                width="stretch",
                on_click=state.navigate_to,
                args=("Dataset overview",),
            )
    with col2:
        with st.container(border=True):
            st.markdown("**Visualization**")
            theme.small_note("Build clean interactive charts with validated columns and groups.")
            st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
            st.button(
                "Open charts",
                key="cta_open_viz",
                width="stretch",
                on_click=state.navigate_to,
                args=("Visualization",),
            )
    with col3:
        with st.container(border=True):
            st.markdown("**AI analyst**")
            theme.small_note("Ask natural-language questions backed by read-only DuckDB SQL.")
            st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
            st.button(
                "Ask analyst",
                key="cta_open_analyst",
                type="primary",
                width="stretch",
                on_click=state.navigate_to,
                args=("AI analyst",),
            )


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
            "Summary details for your active session.",
        )
        components.dataset_details(dataset, metrics)
        theme.small_note(
            "This session uses a temporary DuckDB database. Use Clear session in "
            "the sidebar to remove the dataset and conversation."
        )


def _render_landing_page() -> tuple[LoadedDataset | None, bool]:
    theme.landing_hero()

    show_flow = bool(st.session_state.get("show_how_it_works", False))
    _, center_col, _ = st.columns([2.1, 1.8, 2.1])
    with center_col:
        flow_label = "Hide how it works" if show_flow else "How it works →"
        st.button(
            flow_label,
            key="landing_how_it_works_btn",
            type="secondary" if show_flow else "primary",
            width="stretch",
            on_click=state.toggle_how_it_works,
        )

    if show_flow:
        theme.how_it_works_flow()
    else:
        st.markdown('<div class="ds-spacer-md"></div>', unsafe_allow_html=True)

    _, upload_col, _ = st.columns([0.6, 5.8, 0.6])
    with upload_col:
        current, loaded_now = _render_upload_panel(None, title="Start with your dataset")

    st.markdown('<div class="ds-spacer-md"></div>', unsafe_allow_html=True)
    theme.feature_highlights()
    return current, loaded_now


def render_dashboard(dataset: LoadedDataset | None) -> None:
    if dataset is None:
        _, loaded_now = _render_landing_page()
        if loaded_now:
            st.rerun()
        return

    header_left, header_right = st.columns([4.2, 1.3], vertical_alignment="center")
    with header_left:
        theme.hero()
    with header_right:
        show_flow = bool(st.session_state.get("show_how_it_works", False))
        st.button(
            "Hide flow" if show_flow else "How it works",
            key="dashboard_how_it_works_btn",
            width="stretch",
            on_click=state.toggle_how_it_works,
        )

    if st.session_state.get("show_how_it_works", False):
        theme.how_it_works_flow()

    _render_dataset_card(dataset)
    _render_quick_actions()

    st.markdown('<div class="ds-spacer-md"></div>', unsafe_allow_html=True)
    with st.expander("Upload a different dataset"):
        _, loaded_now = _render_upload_panel(dataset, title="Replace current dataset")
        if loaded_now:
            st.rerun()
