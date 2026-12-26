"""Sidebar navigation, multi-dataset selector, dark mode, and neutral status panel."""

from __future__ import annotations

from collections.abc import Callable

import streamlit as st

from datascope import config, theme
from datascope.ingestion import LoadedDataset
from datascope.openrouter import ProviderStatus
from datascope.ui import state


def _dataset_status_html(dataset: LoadedDataset | None, table_count: int) -> str:
    if dataset is None:
        return (
            '<div class="ds-status-card">'
            '<div class="ds-status-row">'
            '<span class="ds-status-title">No dataset loaded</span>'
            "</div>"
            '<div class="ds-meta">Upload CSV/XLSX or load the demo workspace.</div>'
            "</div>"
        )
    metrics = st.session_state.get("overview_metrics")
    rows = metrics.rows if metrics is not None else len(dataset.frame)
    columns = metrics.columns if metrics is not None else len(dataset.frame.columns)
    meta = f"{rows:,} rows · {columns:,} cols"
    if dataset.sheet:
        meta += f" · {dataset.sheet}"
    if table_count > 1:
        meta += f" · {table_count} tables"
    return (
        '<div class="ds-status-card">'
        '<div class="ds-status-row">'
        f'<span class="ds-status-title">{theme.escape(dataset.name)}</span>'
        f'{theme.badge("Loaded", "good")}'
        "</div>"
        f'<div class="ds-meta">{theme.escape(meta)}</div>'
        "</div>"
    )


def _provider_status_html(status: ProviderStatus) -> str:
    # Strictly neutral outside Settings/About: never instruct user to enter/insert API keys here.
    status_badge = (
        theme.badge("Ready", "good")
        if status.key_configured
        else theme.badge("Setup in Settings", "warning")
    )
    return (
        '<div class="ds-status-card">'
        '<div class="ds-status-row">'
        f'<span class="ds-status-title">{theme.escape(status.provider)}</span>'
        f"{status_badge}"
        "</div>"
        f'<div class="ds-meta">Model: <span class="ds-mono">{theme.escape(status.router)}</span></div>'
        f'<div class="ds-meta">Max {status.max_tokens:,} output tokens</div>'
        "</div>"
    )


def render_sidebar(
    dataset: LoadedDataset | None,
    status: ProviderStatus,
    on_back_to_landing: Callable[[], None] | None = None,
) -> str:
    with st.sidebar:
        theme.brand()

        dark_mode = bool(st.session_state.get("dark_mode", False))
        st.toggle(
            "Dark mode",
            value=dark_mode,
            key="sidebar_dark_mode_toggle",
            on_change=state.toggle_dark_mode,
        )

        st.markdown(
            '<div class="ds-sidebar-label">Workspace</div>',
            unsafe_allow_html=True,
        )
        view = st.radio(
            "Workspace navigation",
            config.NAV_ITEMS,
            key="active_view",
            label_visibility="collapsed",
        )
        theme.divider()

        datasets_map: dict[str, LoadedDataset] = st.session_state.get("datasets", {})
        if not isinstance(datasets_map, dict):
            datasets_map = {}

        st.markdown(
            '<div class="ds-sidebar-label">Datasets</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            _dataset_status_html(dataset, len(datasets_map)),
            unsafe_allow_html=True,
        )

        if len(datasets_map) > 1:
            tags = list(datasets_map.keys())
            current_tag = st.session_state.get("active_dataset_tag", tags[0])
            idx = tags.index(current_tag) if current_tag in tags else 0
            selected_tag = st.selectbox(
                "Active table",
                tags,
                index=idx,
                key="sidebar_active_table_select",
            )
            if selected_tag != current_tag:
                state.switch_active_dataset(selected_tag)
                st.toast(f"Switched active table to `{selected_tag}`", icon="🔄")
                st.rerun()

        st.markdown(
            '<div class="ds-sidebar-label">AI engine</div>',
            unsafe_allow_html=True,
        )
        st.markdown(_provider_status_html(status), unsafe_allow_html=True)

        col_a, col_b = st.columns(2, gap="small")
        with col_a:
            if on_back_to_landing is not None:
                if st.button(
                    "← Landing",
                    key="sidebar_landing_btn",
                    width="stretch",
                ):
                    on_back_to_landing()
            else:
                st.button(
                    "← Landing",
                    key="sidebar_landing_btn",
                    width="stretch",
                    on_click=state.back_to_landing,
                )
        with col_b:
            st.button(
                "Clear",
                key="clear_session_button",
                width="stretch",
                on_click=state.clear_session,
            )

        st.markdown(
            '<p class="ds-note">Datasets stay inside a temporary per-session DuckDB database and are removed when you clear the session.</p>',
            unsafe_allow_html=True,
        )
    return str(view)
