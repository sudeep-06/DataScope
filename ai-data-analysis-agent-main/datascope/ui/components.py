"""Reusable HTML snippets for the DataScope UI."""

from __future__ import annotations

import streamlit as st

from datascope.ingestion import LoadedDataset
from datascope.profiling import OverviewMetrics, QualityCheck, format_bytes
from datascope.theme import badge, escape


def dataset_strip(dataset: LoadedDataset) -> None:
    rows = len(dataset.frame)
    columns = len(dataset.frame.columns)
    parts = [f"{rows:,} rows", f"{columns:,} columns", format_bytes(dataset.size_bytes)]
    if dataset.sheet:
        parts.insert(0, f"Worksheet: {dataset.sheet}")
    meta = " · ".join(parts)
    row_badge = badge("Row limit applied", "warning") if dataset.truncated else ""
    st.markdown(
        f"""
        <div class="ds-dataset-strip">
            {badge("Dataset", "accent")}
            <span class="ds-dataset-name">{escape(dataset.name)}</span>
            <span class="ds-dataset-meta">{escape(meta)}</span>
            {row_badge}
        </div>
        """,
        unsafe_allow_html=True,
    )


def dataset_details(dataset: LoadedDataset, metrics: OverviewMetrics) -> None:
    items = [
        ("File", dataset.name),
        ("Worksheet", dataset.sheet or "—"),
        ("Rows loaded", f"{metrics.rows:,}"),
        ("Columns", f"{metrics.columns:,}"),
        ("File size", format_bytes(dataset.size_bytes)),
        ("Memory usage", format_bytes(metrics.memory_bytes)),
    ]
    cells = "".join(
        f'<div><div class="ds-detail-label">{escape(label)}</div>'
        f'<div class="ds-detail-value">{escape(value)}</div></div>'
        for label, value in items
    )
    st.markdown(f'<div class="ds-detail-grid">{cells}</div>', unsafe_allow_html=True)


def status_banner(tone: str, title: str, detail: str | None = None) -> None:
    allowed = {"good", "warning", "issue"}
    safe_tone = tone if tone in allowed else "good"
    detail_html = (
        f'<div class="ds-banner-detail">{escape(detail)}</div>' if detail else ""
    )
    st.markdown(
        f'<div class="ds-banner ds-banner--{safe_tone}" role="status">'
        f'<div class="ds-banner-title">{escape(title)}</div>{detail_html}</div>',
        unsafe_allow_html=True,
    )


def empty_state(title: str, detail: str) -> None:
    st.markdown(
        f'<div class="ds-empty"><div class="ds-empty-title">{escape(title)}</div>'
        f'<div class="ds-empty-text">{escape(detail)}</div></div>',
        unsafe_allow_html=True,
    )


def quality_card(check: QualityCheck) -> str:
    status = check.status if check.status in {"good", "warning", "issue"} else "good"
    return (
        '<div class="ds-quality-card">'
        '<div class="ds-quality-head">'
        f'<span class="ds-dot ds-dot--{status}"></span>'
        f'<span class="ds-quality-label">{escape(check.label)}</span>'
        "</div>"
        f'<p class="ds-quality-detail">{escape(check.detail)}</p>'
        "</div>"
    )
