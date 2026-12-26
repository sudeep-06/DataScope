"""Interactive Data Preprocessing Pipeline UI."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme
from datascope.ingestion import LoadedDataset
from datascope.preprocessing import (
    CAST_TYPES,
    FILTER_OPERATORS,
    IMPUTE_STRATEGIES,
    MATH_OPERATORS,
    ComputedColumn,
    FilterRule,
    PrepPipeline,
    apply_pipeline,
)
from datascope.profiling import numeric_columns
from datascope.ui import components, state
from datascope.visualization import export_dataframe_csv


def render(dataset: LoadedDataset) -> None:
    theme.section_header(
        "Data preparation studio",
        "Select, rename, impute missing values, filter rows, cast types, and engineer computed columns with live preview.",
    )
    components.dataset_strip(dataset)

    base_frame = dataset.frame
    all_cols = [str(c) for c in base_frame.columns]
    pipeline: PrepPipeline = st.session_state.get("prep_pipeline") or PrepPipeline()

    tab_cols, tab_impute, tab_filter, tab_feat = st.tabs(
        ["Columns & Rename", "Missing & Duplicates", "Row Filters", "Types & Features"]
    )

    with tab_cols:
        with st.container(border=True):
            selected = st.multiselect(
                "Columns to keep",
                options=all_cols,
                default=pipeline.selected_columns if pipeline.selected_columns else all_cols,
                key="prep_selected_cols",
                help="Uncheck columns to hide them from the prepared dataset.",
            )
            if not selected:
                st.error("Select at least one column to keep.")
            pipeline.selected_columns = selected

            st.markdown("##### Rename columns (optional)")
            rename_cols = st.columns(2, gap="small")
            new_renames: dict[str, str] = {}
            for idx, col in enumerate(selected[:16]):
                with rename_cols[idx % 2]:
                    current_alias = pipeline.renames.get(col, col)
                    val = st.text_input(
                        f"Rename `{col}`",
                        value=current_alias,
                        key=f"prep_rename_{col}",
                    ).strip()
                    if val and val != col:
                        new_renames[col] = val
            pipeline.renames = new_renames

    with tab_impute:
        with st.container(border=True):
            pipeline.drop_duplicates = st.checkbox(
                "Remove duplicate rows",
                value=pipeline.drop_duplicates,
                key="prep_drop_dups",
            )
            null_cols = [c for c in all_cols if base_frame[c].isna().sum() > 0]
            if not null_cols:
                components.status_banner(
                    "good",
                    "No missing values detected",
                    "All columns in this dataset are 100% complete.",
                )
            else:
                st.markdown("##### Null value imputation")
                new_imputes: dict[str, tuple[str, str]] = {}
                for col in null_cols:
                    n_miss = int(base_frame[col].isna().sum())
                    c1, c2 = st.columns([2.2, 1.3], gap="small")
                    prev_strat, prev_val = pipeline.imputations.get(col, (IMPUTE_STRATEGIES[0], ""))
                    idx = IMPUTE_STRATEGIES.index(prev_strat) if prev_strat in IMPUTE_STRATEGIES else 0
                    with c1:
                        strat = st.selectbox(
                            f"`{col}` ({n_miss:,} missing)",
                            IMPUTE_STRATEGIES,
                            index=idx,
                            key=f"prep_imp_strat_{col}",
                        )
                    custom_val = prev_val
                    with c2:
                        if strat == "Fill with custom value":
                            custom_val = st.text_input(
                                "Fill value",
                                value=prev_val,
                                key=f"prep_imp_val_{col}",
                            )
                    if strat != "Keep as-is":
                        new_imputes[col] = (strat, custom_val)
                pipeline.imputations = new_imputes

    with tab_filter:
        with st.container(border=True):
            st.markdown("##### Add conditional row filter")
            fc1, fc2, fc3, fc4 = st.columns([1.8, 1.2, 1.8, 0.9], gap="small", vertical_alignment="bottom")
            with fc1:
                f_col = st.selectbox("Column", all_cols, key="prep_filter_col")
            with fc2:
                f_op = st.selectbox("Operator", FILTER_OPERATORS, key="prep_filter_op")
            with fc3:
                f_val = st.text_input(
                    "Value",
                    value="",
                    disabled=f_op in ("is null", "is not null"),
                    key="prep_filter_val",
                    placeholder="e.g. North or 500",
                )
            with fc4:
                if st.button("Add", key="prep_add_filter_btn", type="primary", width="stretch"):
                    if f_op not in ("is null", "is not null") and not f_val.strip():
                        st.error("Enter a filter value.")
                    else:
                        pipeline.filters.append(FilterRule(f_col, f_op, f_val.strip()))
                        st.toast(f"Added filter: {f_col} {f_op} {f_val}", icon="🔎")
                        st.rerun()

            if pipeline.filters:
                st.markdown("##### Active filters")
                for i, rule in enumerate(list(pipeline.filters)):
                    rc1, rc2 = st.columns([4, 1], vertical_alignment="center")
                    with rc1:
                        st.markdown(f"- `{rule.column}` **{rule.operator}** `{rule.value}`")
                    with rc2:
                        if st.button("Remove", key=f"prep_rm_filter_{i}", width="stretch"):
                            pipeline.filters.pop(i)
                            st.rerun()

    with tab_feat:
        with st.container(border=True):
            st.markdown("##### Type casting")
            tc1, tc2, tc3 = st.columns([2, 1.5, 1], gap="small", vertical_alignment="bottom")
            with tc1:
                c_col = st.selectbox("Column to cast", all_cols, key="prep_cast_col")
            with tc2:
                c_type = st.selectbox("Target type", CAST_TYPES, key="prep_cast_type")
            with tc3:
                if st.button("Cast", key="prep_add_cast_btn", width="stretch"):
                    pipeline.type_casts[c_col] = c_type
                    st.toast(f"Scheduled cast: {c_col} → {c_type}", icon="🔧")
                    st.rerun()

            if pipeline.type_casts:
                for col, tgt in list(pipeline.type_casts.items()):
                    st.markdown(f"- Cast `{col}` → **{tgt}**")

            theme.divider()
            st.markdown("##### Feature engineering (math transform)")
            num_cols = numeric_columns(base_frame)
            if not num_cols:
                st.info("No numeric columns available for arithmetic feature engineering.")
            else:
                ec1, ec2, ec3, ec4, ec5 = st.columns([1.4, 1.2, 0.9, 1.3, 0.8], gap="small", vertical_alignment="bottom")
                with ec1:
                    new_col_name = st.text_input("New column name", placeholder="e.g. margin_pct", key="prep_feat_name")
                with ec2:
                    left_col = st.selectbox("Left column", num_cols, key="prep_feat_left")
                with ec3:
                    op = st.selectbox("Op", MATH_OPERATORS, key="prep_feat_op")
                with ec4:
                    rhs_options = num_cols + ["(Custom number)"]
                    rhs_choice = st.selectbox("Right operand", rhs_options, key="prep_feat_right")
                scalar_val = None
                if rhs_choice == "(Custom number)":
                    scalar_val = st.number_input("Scalar value", value=1.0, key="prep_feat_scalar")
                with ec5:
                    if st.button("Create", key="prep_add_feat_btn", type="primary", width="stretch"):
                        if not new_col_name.strip():
                            st.error("Enter a name for the new column.")
                        else:
                            pipeline.computed_columns.append(
                                ComputedColumn(
                                    name=new_col_name.strip(),
                                    left_col=left_col,
                                    operator=op,
                                    right_col=None if rhs_choice == "(Custom number)" else rhs_choice,
                                    scalar=float(scalar_val) if scalar_val is not None else None,
                                )
                            )
                            st.toast(f"Created feature `{new_col_name.strip()}`", icon="✨")
                            st.rerun()

                if pipeline.computed_columns:
                    for i, comp in enumerate(list(pipeline.computed_columns)):
                        rhs = comp.right_col if comp.right_col else comp.scalar
                        st.markdown(f"- `{comp.name}` = `{comp.left_col}` {comp.operator} `{rhs}`")

    st.session_state["prep_pipeline"] = pipeline
    preview_df, step_log, warnings = apply_pipeline(base_frame, pipeline)

    for w in warnings:
        st.warning(w)

    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        theme.section_header(
            "Real-time transformed preview",
            f"Before: {len(base_frame):,} rows × {len(base_frame.columns):,} cols  →  After: {len(preview_df):,} rows × {len(preview_df.columns):,} cols",
        )
        if step_log:
            st.caption("Pending transforms: " + " · ".join(step_log))

        act1, act2, act3 = st.columns([1.4, 1.1, 1.2], gap="small")
        with act1:
            if st.button(
                "Apply changes to active dataset",
                key="prep_apply_btn",
                type="primary",
                width="stretch",
                disabled=not bool(step_log),
            ):
                updated = LoadedDataset(
                    frame=preview_df,
                    name=dataset.name,
                    sheet=dataset.sheet,
                    size_bytes=dataset.size_bytes,
                    truncated=dataset.truncated,
                )
                tag = st.session_state.get("active_dataset_tag")
                state.register_dataset(updated, tag=tag, replace_all=False)
                st.toast("Transforms applied & synced to DuckDB!", icon="✅")
                st.rerun()
        with act2:
            if st.button("Reset draft", key="prep_reset_btn", width="stretch"):
                st.session_state["prep_pipeline"] = PrepPipeline()
                st.toast("Reset preprocessing draft", icon="↺")
                st.rerun()
        with act3:
            st.download_button(
                "⬇ Export prepped CSV",
                data=export_dataframe_csv(preview_df),
                file_name=f"prepped_{dataset.name if dataset.name.endswith('.csv') else dataset.name + '.csv'}",
                mime="text/csv",
                key="prep_download_csv",
                width="stretch",
            )

        st.dataframe(
            preview_df.head(config.PREVIEW_ROWS),
            width="stretch",
            hide_index=True,
            height=min(420, 48 + 34 * min(len(preview_df), 12)),
        )
