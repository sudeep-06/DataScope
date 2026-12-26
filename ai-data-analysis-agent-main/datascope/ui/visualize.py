"""Interactive visualization workspace with post-generation customization & exports."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme, visualization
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
            x_col = st.selectbox("X-axis", all_columns, key=f"{key_prefix}_x")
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
                y_col = st.selectbox("Y-axis", numeric, key=f"{key_prefix}_y")
        with controls[2]:
            group_options = [NO_GROUP] + [
                column for column in all_columns if column not in {x_col, y_col}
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
            x_col = st.selectbox("X-axis", numeric, key=f"{key_prefix}_x")
        y_options = [column for column in numeric if column != x_col] or numeric
        with controls[1]:
            y_col = st.selectbox("Y-axis", y_options, key=f"{key_prefix}_y_{x_col}")
        with controls[2]:
            group_options = [NO_GROUP] + [
                column for column in all_columns if column not in {x_col, y_col}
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
            x_col = st.selectbox("Column", numeric, key=f"{key_prefix}_x")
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
            x_col = st.selectbox("Category column", all_columns, key=f"{key_prefix}_x")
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
    dark_mode = bool(st.session_state.get("dark_mode", False))
    prefs: dict = dict(st.session_state.get("viz_prefs", {}))

    theme.section_header(
        "Visualization workspace",
        "Build, customize, and export interactive charts with one click.",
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

    with st.expander("⚙ Customize appearance & layout", expanded=False):
        c1, c2, c3, c4 = st.columns(4, gap="small")
        scheme_names = list(config.COLOR_SCHEMES.keys())
        default_scheme = prefs.get("color_scheme", scheme_names[0])
        with c1:
            color_scheme = st.selectbox(
                "Color palette",
                scheme_names,
                index=scheme_names.index(default_scheme) if default_scheme in scheme_names else 0,
                key="viz_custom_palette",
            )
        hm_names = list(config.HEATMAP_SCHEMES.keys())
        default_hm = prefs.get("heatmap_scheme", hm_names[0])
        with c2:
            heatmap_scheme = st.selectbox(
                "Heatmap scale",
                hm_names,
                index=hm_names.index(default_hm) if default_hm in hm_names else 0,
                key="viz_custom_heatmap_scheme",
            )
        with c3:
            sort_order = st.selectbox(
                "Category sort",
                ["descending", "ascending", "alphabetical"],
                index=["descending", "ascending", "alphabetical"].index(
                    prefs.get("sort_order", "descending")
                ),
                key="viz_custom_sort",
            )
        with c4:
            chart_height = st.slider(
                "Chart height (px)",
                min_value=260,
                max_value=720,
                value=int(prefs.get("chart_height", 400)),
                step=20,
                key="viz_custom_height",
            )
        c5, c6, c7 = st.columns(3, gap="small")
        with c5:
            point_size = st.slider("Scatter point size", 20, 200, int(prefs.get("point_size", 60)), 10, key="viz_custom_pts")
        with c6:
            opacity = st.slider("Point opacity", 0.2, 1.0, float(prefs.get("opacity", 0.72)), 0.05, key="viz_custom_opacity")
        with c7:
            show_labels = st.checkbox("Show bar value labels", value=bool(prefs.get("show_labels", False)), key="viz_custom_labels")

        st.session_state["viz_prefs"] = {
            "color_scheme": color_scheme,
            "heatmap_scheme": heatmap_scheme,
            "sort_order": sort_order,
            "chart_height": chart_height,
            "point_size": point_size,
            "opacity": opacity,
            "show_labels": show_labels,
        }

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
            color_scheme=color_scheme,
            heatmap_scheme=heatmap_scheme,
            chart_height=chart_height,
            sort_order=sort_order,
            point_size=point_size,
            opacity=opacity,
            show_labels=show_labels,
            dark_mode=dark_mode,
        )
    except visualization.ChartError as error:
        st.warning(str(error))
        return

    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.altair_chart(result.chart, width="stretch", theme=None)
        if result.note:
            theme.small_note(result.note)
        theme.divider()
        theme.small_note("One-click export (interactive HTML, Vega-Lite JSON, CSV data, PNG/SVG/PDF):")
        components.render_export_bar(
            chart=result.chart,
            data=result.data if result.data is not None else frame,
            prefix=f"viz_export_{digest}",
            filename_stem=f"datascope_{chart_type.replace(' ', '_').lower()}",
        )
