"""Reusable UI components for DataScope."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from datascope.ingestion import LoadedDataset
from datascope.profiling import OverviewMetrics, QualityCheck, format_bytes
from datascope.theme import badge, escape
from datascope.visualization import (
    export_chart_binary,
    export_chart_html,
    export_chart_vega_json,
    export_dataframe_csv,
)


def dataset_strip(dataset: LoadedDataset) -> None:
    rows = len(dataset.frame)
    columns = len(dataset.frame.columns)
    parts = [f"{rows:,} rows", f"{columns:,} columns", format_bytes(dataset.size_bytes)]
    if dataset.sheet:
        parts.insert(0, f"Worksheet: {dataset.sheet}")
    datasets_map = st.session_state.get("datasets", {})
    extra_badge = ""
    if isinstance(datasets_map, dict) and len(datasets_map) > 1:
        extra_badge = badge(f"{len(datasets_map)} tables active", "good")
    meta = " · ".join(parts)
    row_badge = badge("Row limit applied", "warning") if dataset.truncated else ""
    st.markdown(
        f"""
        <div class="ds-dataset-strip">
            {badge("Active dataset", "accent")}
            <span class="ds-dataset-name">{escape(dataset.name)}</span>
            <span class="ds-dataset-meta">{escape(meta)}</span>
            {extra_badge}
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


def render_export_bar(
    chart=None,
    data: pd.DataFrame | None = None,
    prefix: str = "export",
    filename_stem: str = "datascope_export",
) -> None:
    """One-click export bar for charts (HTML, Vega JSON, PNG, SVG, PDF) and CSV data."""
    cols = st.columns(5, gap="small")
    with cols[0]:
        if data is not None and not data.empty:
            st.download_button(
                "⬇ CSV",
                data=export_dataframe_csv(data),
                file_name=f"{filename_stem}.csv",
                mime="text/csv",
                key=f"{prefix}_csv",
                width="stretch",
            )
    if chart is not None:
        with cols[1]:
            st.download_button(
                "⬇ HTML (Interactive)",
                data=export_chart_html(chart),
                file_name=f"{filename_stem}.html",
                mime="text/html",
                key=f"{prefix}_html",
                width="stretch",
            )
        with cols[2]:
            st.download_button(
                "⬇ Vega JSON",
                data=export_chart_vega_json(chart),
                file_name=f"{filename_stem}.vega.json",
                mime="application/json",
                key=f"{prefix}_json",
                width="stretch",
            )
        with cols[3]:
            png_bytes, _ = export_chart_binary(chart, "png")
            if png_bytes:
                st.download_button(
                    "⬇ PNG (2×)",
                    data=png_bytes,
                    file_name=f"{filename_stem}.png",
                    mime="image/png",
                    key=f"{prefix}_png",
                    width="stretch",
                )
            else:
                st.button(
                    "PNG (via browser)",
                    key=f"{prefix}_png_info",
                    disabled=True,
                    width="stretch",
                    help="Install vl-convert-python for server-side PNG export, or use HTML/SVG menu.",
                )
        with cols[4]:
            svg_bytes, _ = export_chart_binary(chart, "svg")
            if svg_bytes:
                st.download_button(
                    "⬇ SVG",
                    data=svg_bytes,
                    file_name=f"{filename_stem}.svg",
                    mime="image/svg+xml",
                    key=f"{prefix}_svg",
                    width="stretch",
                )
            else:
                pdf_bytes, _ = export_chart_binary(chart, "pdf")
                if pdf_bytes:
                    st.download_button(
                        "⬇ PDF",
                        data=pdf_bytes,
                        file_name=f"{filename_stem}.pdf",
                        mime="application/pdf",
                        key=f"{prefix}_pdf",
                        width="stretch",
                    )
                else:
                    st.button(
                        "SVG / PDF",
                        key=f"{prefix}_svg_info",
                        disabled=True,
                        width="stretch",
                        help="Install vl-convert-python for direct SVG/PDF export.",
                    )
