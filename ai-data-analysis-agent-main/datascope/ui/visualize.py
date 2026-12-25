"""Interactive visualization workspace."""

from __future__ import annotations

import streamlit as st

from datascope import theme
from datascope import visualization
from datascope.ingestion import LoadedDataset
from datascope.profiling import numeric_columns
from datascope.ui import components

NO_GROUP = "None (no grouping)"


def _group_value(selection: str) -> str | None:
    return None if selection == NO_GROUP else selection


def _render_controls(
    frame,
    chart_type: str,
    key_prefix: str,
) -> tuple[str | None, str | None, str | None, str]:
    all_columns = [str(column) for column in frame.columns]
    numeric = numeric_columns(frame)
    x_col: str | None = None
    y_col: str | None = None
    group_col: str | None = None
    aggregation = "Sum"

    if chart_type in ("Bar chart", "Line chart"):
        controls = st.columns(4, gap="small")
        with controls[3]:
            aggregation_options = (
                visualization.AGGREGATIONS if numeric else ["Count"]
            )
            default_index = 0
            if numeric and chart_type == "Line chart":
                default_index = visualization.AGGREGATIONS.index("Average")
            aggregation = st.selectbox(
                "Aggregation",
                aggregation_options,
                index=default_index,
                key=f"{key_prefix}_aggregation",
            )
        with controls[0]:
            x_col = st.selectbox(
                "X-axis",
                all_columns,
                key=f"{key_prefix}_x",
            )
        with controls[1]:
            if aggregation == "Count":
                y_col = None
                st.selectbox(
                    "Y-axis",
                    ["Row count"],
                    disabled=True,
                    key=f"{key_prefix}_y_count",
                )
            else:
                y_col = st.selectbox(
                    "Y-axis",
                    numeric,
                    key=f"{key_prefix}_y",
                )
        with controls[2]:
            group_options = [NO_GROUP] + [
                column
                for column in all_columns
                if column not in {x_col, y_col}
            ]
            selection = st.selectbox(
                "Grouping column",
                group_options,
                key=f"{key_prefix}_group_{x_col}_{y_col}",
            )
            group_col = _group_value(selection)

    elif chart_type == "Scatter plot":
        if len(numeric) < 2:
            st.info("At least two numeric columns are needed for a scatter plot.")
            return None, None, None, aggregation
        controls = st.columns(3, gap="small")
        with controls[0]:
            x_col = st.selectbox(
                "X-axis",
                numeric,
                key=f"{key_prefix}_x",
            )
        y_options = [column for column in numeric if column != x_col] or numeric
        with controls[1]:
            y_col = st.selectbox(
                "Y-axis",
                y_options,
                key=f"{key_prefix}_y_{x_col}",
            )
        with controls[2]:
            group_options = [NO_GROUP] + [
                column
                for column in all_columns
                if column not in {x_col, y_col}
            ]
            selection = st.selectbox(
                "Grouping column",
                group_options,
                key=f"{key_prefix}_group_{x_col}_{y_col}",
            )
            group_col = _group_value(selection)
        theme.small_note("Scatter plots use raw rows; aggregation is not applied.")

    elif chart_type == "Histogram":
        if not numeric:
            st.info("No numeric columns are available for a histogram.")
            return None, None, None, aggregation
        controls = st.columns(2, gap="small")
        with controls[0]:
            x_col = st.selectbox(
                "Column",
                numeric,
                key=f"{key_prefix}_x",
            )
        with controls[1]:
            group_options = [NO_GROUP] + [
                column for column in all_columns if column != x_col
            ]
            selection = st.selectbox(
                "Grouping column",
                group_options,
                key=f"{key_prefix}_group_{x_col}",
            )
            group_col = _group_value(selection)
        theme.small_note("Histogram counts rows in up to 20 numeric bins.")

    elif chart_type == "Category distribution":
        controls = st.columns(2, gap="small")
        with controls[0]:
            x_col = st.selectbox(
                "Category column",
                all_columns,
                key=f"{key_prefix}_x",
            )
        with controls[1]:
            group_options = [NO_GROUP] + [
                column for column in all_columns if column != x_col
            ]
            selection = st.selectbox(
                "Grouping column",
                group_options,
                key=f"{key_prefix}_group_{x_col}",
            )
            group_col = _group_value(selection)
        aggregation = "Count"

    return x_col, y_col, group_col, aggregation


def render(dataset: LoadedDataset) -> None:
    frame = dataset.frame
    digest = str(st.session_state.get("dataset_digest", ""))[:8]
    theme.section_header(
        "Visualization workspace",
        "Build interactive charts with validated columns, groupings, and aggregations.",
    )
    components.dataset_strip(dataset)

    with st.container(border=True):
        chart_type = st.selectbox(
            "Chart type",
            visualization.CHART_TYPES,
            key=f"viz_{digest}_chart_type",
        )
        key_prefix = f"viz_{digest}_{chart_type.replace(' ', '_').lower()}"
        x_col, y_col, group_col, aggregation = _render_controls(
            frame, chart_type, key_prefix
        )

    if chart_type == "Correlation heatmap":
        x_col = y_col = group_col = None
        aggregation = "Sum"

    try:
        result = visualization.build_chart(
            frame,
            chart_type,
            x_column=x_col,
            y_column=y_col,
            group_column=group_col,
            aggregation=aggregation,
        )
    except visualization.ChartError as error:
        st.warning(str(error))
        return

    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.altair_chart(result.chart, width="stretch", theme=None)
        if result.note:
            theme.small_note(result.note)
