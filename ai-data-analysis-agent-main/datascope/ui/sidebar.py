"""Sidebar navigation and status panel."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme
from datascope.ingestion import LoadedDataset
from datascope.openrouter import ProviderStatus
from datascope.ui import state


def _dataset_status_html(dataset: LoadedDataset | None) -> str:
    if dataset is None:
        return (
            '<div class="ds-status-card">'
            '<div class="ds-status-row">'
            '<span class="ds-status-title">No dataset loaded</span>'
            "</div>"
            '<div class="ds-meta">Upload a CSV or XLSX file to start.</div>'
            "</div>"
        )
    metrics = st.session_state.get("overview_metrics")
    rows = metrics.rows if metrics is not None else len(dataset.frame)
    columns = metrics.columns if metrics is not None else len(dataset.frame.columns)
    meta = f"{rows:,} rows · {columns:,} columns"
    if dataset.sheet:
        meta += f" · {dataset.sheet}"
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
    key_text = (
        f"Configured via {status.key_source}"
        if status.key_configured and status.key_source
        else ("Configured" if status.key_configured else "Not configured")
    )
    key_badge = (
        theme.badge("Key ready", "good")
        if status.key_configured
        else theme.badge("Key missing", "warning")
    )
    return (
        '<div class="ds-status-card">'
        '<div class="ds-status-row">'
        '<span class="ds-status-title">OpenRouter</span>'
        f'{theme.badge("Free routing", "accent")}'
        "</div>"
        f'<div class="ds-meta">Model: <span class="ds-mono">{theme.escape(status.router)}</span></div>'
        f'<div class="ds-meta">Free models only · max {status.max_tokens:,} output tokens</div>'
        f'<div class="ds-status-row" style="margin-top:0.35rem;">'
        f'<span class="ds-meta">{theme.escape(key_text)}</span>{key_badge}'
        "</div>"
        "</div>"
    )


def render_sidebar(
    dataset: LoadedDataset | None,
    status: ProviderStatus,
) -> str:
    with st.sidebar:
        theme.brand()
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
        st.markdown(
            '<div class="ds-sidebar-label">Dataset</div>',
            unsafe_allow_html=True,
        )
        st.markdown(_dataset_status_html(dataset), unsafe_allow_html=True)
        st.markdown(
            '<div class="ds-sidebar-label">AI provider</div>',
            unsafe_allow_html=True,
        )
        st.markdown(_provider_status_html(status), unsafe_allow_html=True)
        st.button(
            "Clear session",
            key="clear_session_button",
            width="stretch",
            on_click=state.clear_session,
        )
        st.markdown(
            '<p class="ds-note">Uploaded files are kept in a temporary per-session '
            "DuckDB database. Data is removed when you clear the session.</p>",
            unsafe_allow_html=True,
        )
    return str(view)
