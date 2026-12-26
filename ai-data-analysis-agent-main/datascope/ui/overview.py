"""Dataset overview: metrics, quality checks, profile, and preview."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme
from datascope.ingestion import LoadedDataset
from datascope.profiling import (
    column_profile,
    compute_overview,
    format_bytes,
    quality_checks,
)
from datascope.ui import components
from datascope.visualization import missing_values_chart


def render(dataset: LoadedDataset) -> None:
    frame = dataset.frame
    metrics = st.session_state.get("overview_metrics") or compute_overview(frame)
    profile = st.session_state.get("column_profile")
    if profile is None:
        profile = column_profile(frame)
    checks = st.session_state.get("quality_checks")
    if checks is None:
        checks = quality_checks(frame, metrics, dataset.truncated)

    theme.section_header(
        "Dataset overview",
        "Explore shape, quality, columns, and raw records in focused tabs.",
    )
    components.dataset_strip(dataset)

    metric_items = [
        ("Total rows", f"{metrics.rows:,}"),
        ("Total columns", f"{metrics.columns:,}"),
        ("Missing values", f"{metrics.missing_values:,}"),
        ("Duplicate records", f"{metrics.duplicate_rows:,}"),
        ("Memory usage", format_bytes(metrics.memory_bytes)),
    ]
    columns = st.columns(5, gap="small")
    for column, (label, value) in zip(columns, metric_items):
        with column:
            st.metric(label, value, border=True)

    st.markdown('<div class="ds-spacer-md"></div>', unsafe_allow_html=True)

    tab_quality, tab_missing, tab_profile, tab_preview = st.tabs(
        ["Quality indicators", "Missing values", "Column profile", "Data preview"]
    )

    with tab_quality:
        theme.section_header(
            "Data quality indicators",
            "Automated checks for completeness, duplicates, variation, and limits.",
        )
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        grid = st.columns(3, gap="medium")
        for index, check in enumerate(checks):
            with grid[index % 3]:
                with st.container(border=True):
                    st.markdown(components.quality_card(check), unsafe_allow_html=True)

    with tab_missing:
        theme.section_header(
            "Missing-value analysis",
            "Counts of missing cells for columns that contain gaps.",
        )
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        missing_chart = missing_values_chart(
            frame, dark_mode=bool(st.session_state.get("dark_mode", False))
        )
        if missing_chart is None:
            components.status_banner(
                "good",
                "No missing values",
                "Every cell in the loaded rows contains a value.",
            )
        else:
            with st.container(border=True):
                st.altair_chart(missing_chart, width="stretch", theme=None)
                theme.small_note("Shows up to the 12 columns with the most missing values.")

    with tab_profile:
        theme.section_header(
            "Column profile",
            "Data types, missing values, unique-value counts, and sample values.",
        )
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.dataframe(
                profile,
                width="stretch",
                hide_index=True,
                height=max(160, min(520, 48 + 35 * len(profile))),
                column_config={
                    "Column": st.column_config.TextColumn("Column", width="medium"),
                    "Data type": st.column_config.TextColumn("Type"),
                    "Dtype": st.column_config.TextColumn("Dtype"),
                    "Missing": st.column_config.NumberColumn("Missing"),
                    "Missing %": st.column_config.NumberColumn("Missing %", format="%.1f%%"),
                    "Unique values": st.column_config.NumberColumn("Unique"),
                    "Example": st.column_config.TextColumn("Example", width="large"),
                },
            )

    with tab_preview:
        preview = frame.head(config.PREVIEW_ROWS)
        theme.section_header(
            "Data preview",
            f"Showing the first {len(preview):,} of {metrics.rows:,} loaded rows.",
        )
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.dataframe(
                preview,
                width="stretch",
                hide_index=True,
                height=max(180, min(540, 48 + 35 * len(preview))),
            )
