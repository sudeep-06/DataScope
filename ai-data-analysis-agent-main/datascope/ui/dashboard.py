"""Dashboard: standalone landing page with workflow + workspace upload & multi-dataset hub."""

from __future__ import annotations

import hashlib

import streamlit as st

from datascope import config, theme
from datascope.database import DatabaseError, cleanup_database, create_database, sanitize_table_name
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
        "Multi-Dataset JOINs",
        f"Up to {config.MAX_UPLOAD_MB} MB",
        f"Up to {config.MAX_ROWS:,} rows",
    ]
    return '<div class="ds-chip-row">' + "".join(
        theme.chip(item) for item in chips
    ) + "</div>"


def load_demo_datasets() -> bool:
    """Load bundled demo CSV files (sales_orders + customers) into the workspace."""
    demo_dir = config.DEMO_DATA_DIR
    orders_path = demo_dir / "sales_orders.csv"
    customers_path = demo_dir / "customers.csv"
    if not orders_path.is_file():
        st.error("Demo dataset file not found in demo_data/.")
        return False

    try:
        orders_bytes = orders_path.read_bytes()
        orders_ds = read_dataset("sales_orders.csv", orders_bytes)
        state.register_dataset(
            orders_ds,
            tag="sales_orders",
            replace_all=True,
            digest=f"demo_orders:{hashlib.sha256(orders_bytes).hexdigest()[:12]}",
        )
        if customers_path.is_file():
            cust_bytes = customers_path.read_bytes()
            cust_ds = read_dataset("customers.csv", cust_bytes)
            state.register_dataset(
                cust_ds,
                tag="customers",
                replace_all=False,
                digest=f"demo_customers:{hashlib.sha256(cust_bytes).hexdigest()[:12]}",
            )
            # Make sales_orders primary
            state.switch_active_dataset("sales_orders")
        st.session_state["entered_workspace"] = True
        st.toast("Loaded demo workspace: sales_orders + customers (JOIN ready)!", icon="✅")
        return True
    except Exception as error:
        st.error(f"Could not load demo dataset: {error}")
        return False


def _process_upload(
    uploaded,
    current: LoadedDataset | None,
    add_as_additional: bool = False,
) -> tuple[LoadedDataset | None, bool]:
    """Validate and load an uploaded file into session state.

    Keeps full backward compatibility with unit tests calling `_process_upload(upload, current)`.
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
        if not add_as_additional and st.session_state.get("dataset_digest") == digest:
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

        if add_as_additional and isinstance(st.session_state.get("datasets"), dict) and st.session_state.get("datasets"):
            cleanup_database(handle)
            tag = sanitize_table_name(loaded.name, set(st.session_state["datasets"].keys()))
            state.register_dataset(loaded, tag=tag, replace_all=False, digest=digest)
        else:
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
            # Keep multi-dataset dict in sync without requiring extra DuckDB rebuild if single
            tag = sanitize_table_name(loaded.name)
            st.session_state["datasets"] = {tag: loaded}
            st.session_state["active_dataset_tag"] = tag
            st.session_state["entered_workspace"] = True
        return loaded, True
    except DatasetError as error:
        st.error(str(error))
    except DatabaseError as error:
        st.error(str(error))
    except Exception:
        st.error("The dataset could not be loaded. Check the file and try again.")
    return current, False


def _render_upload_panel(
    dataset: LoadedDataset | None,
    title: str = "Upload a dataset",
    add_as_additional: bool = False,
    key_suffix: str = "main",
) -> tuple[LoadedDataset | None, bool]:
    version = int(st.session_state.get("uploader_version", 0))
    with st.container(border=True):
        theme.section_header(
            title,
            "Supported formats: CSV and XLSX. Files are profiled and loaded into an isolated per-session DuckDB database.",
        )
        st.markdown(_chips_html(), unsafe_allow_html=True)
        uploaded = st.file_uploader(
            "Choose a CSV or XLSX file",
            type=config.UPLOAD_TYPES,
            key=f"dataset_uploader_{key_suffix}_{version}",
            label_visibility="collapsed",
            help=(
                f"Upload a .csv or .xlsx file up to {config.MAX_UPLOAD_MB} MB. "
                f"Only the first {config.MAX_ROWS:,} rows are loaded."
            ),
        )
    return _process_upload(uploaded, dataset, add_as_additional=add_as_additional)


def _render_quick_actions() -> None:
    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    theme.section_header(
        "Workspace modules",
        "Jump straight into the focused studio you need.",
    )
    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4, gap="medium")
    with col1:
        with st.container(border=True):
            st.markdown("**Overview**")
            theme.small_note("Metrics, quality checks, missing values, and profile.")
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
            st.markdown("**Data prep**")
            theme.small_note("Select, rename, impute, filter, cast & engineer.")
            st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
            st.button(
                "Clean data",
                key="cta_open_prep",
                width="stretch",
                on_click=state.navigate_to,
                args=("Data prep",),
            )
    with col3:
        with st.container(border=True):
            st.markdown("**Visualization**")
            theme.small_note("Customizable Altair charts & 1-click exports.")
            st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
            st.button(
                "Open charts",
                key="cta_open_viz",
                width="stretch",
                on_click=state.navigate_to,
                args=("Visualization",),
            )
    with col4:
        with st.container(border=True):
            st.markdown("**AI analyst**")
            theme.small_note("Natural language + editable DuckDB SQL trace.")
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
            "Current active dataset",
            "Summary details for your active session table.",
        )
        components.dataset_details(dataset, metrics)

    datasets_map: dict[str, LoadedDataset] = st.session_state.get("datasets", {})
    if isinstance(datasets_map, dict) and len(datasets_map) > 1:
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            theme.section_header(
                f"Loaded tables ({len(datasets_map)})",
                "Reference any of these table names in SQL JOINs or switch the active dataset.",
            )
            for tag, ds in datasets_map.items():
                r_col1, r_col2, r_col3 = st.columns([3, 1.2, 0.9], vertical_alignment="center")
                with r_col1:
                    active_mark = " (active)" if tag == st.session_state.get("active_dataset_tag") else ""
                    st.markdown(f"**`{tag}`**{active_mark} — {ds.name} ({len(ds.frame):,} rows × {len(ds.frame.columns):,} cols)")
                with r_col2:
                    if st.button("Set active", key=f"activate_{tag}", width="stretch"):
                        state.switch_active_dataset(tag)
                        st.toast(f"Active dataset: {tag}", icon="🔄")
                        st.rerun()
                with r_col3:
                    if st.button("Remove", key=f"remove_{tag}", width="stretch"):
                        state.remove_dataset(tag)
                        st.toast(f"Removed {tag}", icon="🗑️")
                        st.rerun()


def render_landing_page() -> tuple[LoadedDataset | None, bool]:
    """Distinct standalone landing page with topbar, hero CTA above looping video, and demo loader."""
    dark_mode = bool(st.session_state.get("dark_mode", False))
    top_l, _, top_r = st.columns([3.2, 4.0, 1.3], vertical_alignment="center")
    with top_l:
        theme.brand()
    with top_r:
        st.button(
            "☀️ Light" if dark_mode else "🌙 Dark",
            key="landing_theme_toggle",
            type="secondary",
            width="stretch",
            on_click=state.toggle_dark_mode,
        )

    show_flow = bool(st.session_state.get("show_how_it_works", False))
    with st.container(key="landing_hero_card"):
        theme.landing_hero()

        btn_l, btn_c1, btn_c2, btn_c3, btn_r = st.columns([0.5, 1.9, 2.0, 1.9, 0.5], gap="small")
        with btn_c1:
            flow_label = "Hide workflow" if show_flow else "How it works"
            st.button(
                flow_label,
                key="landing_how_it_works_btn",
                type="secondary",
                width="stretch",
                on_click=state.toggle_how_it_works,
            )
        with btn_c2:
            st.button(
                "Launch Workspace →",
                key="landing_launch_workspace_btn",
                type="primary",
                width="stretch",
                on_click=state.enter_workspace,
            )
        with btn_c3:
            if st.button(
                "Try Demo Data ⚡",
                key="landing_load_demo_btn",
                width="stretch",
            ):
                if load_demo_datasets():
                    return st.session_state.get("dataset"), True

    theme.walkthrough_video_section()

    if show_flow:
        theme.how_it_works_flow()

    _, upload_col, _ = st.columns([0.5, 6.0, 0.5])
    with upload_col:
        current, loaded_now = _render_upload_panel(
            st.session_state.get("dataset"),
            title="Or jump straight in with your own file",
            key_suffix="landing",
        )

    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    theme.feature_highlights()
    return current, loaded_now


def render_landing_view() -> None:
    """Entrypoint for the standalone landing page (without workspace sidebar)."""
    _, loaded_now = render_landing_page()
    if loaded_now:
        st.toast("Dataset loaded into DuckDB workspace!", icon="✅")
        st.rerun()


def render_dashboard(dataset: LoadedDataset | None) -> None:
    if dataset is None and not st.session_state.get("entered_workspace", False):
        render_landing_view()
        return

    if dataset is None:
        theme.hero()
        c1, c2 = st.columns([2.2, 1.0], gap="medium")
        with c1:
            _, loaded_now = _render_upload_panel(None, title="Upload your first dataset", key_suffix="ws_empty")
            if loaded_now:
                st.toast("Dataset loaded successfully!", icon="✅")
                st.rerun()
        with c2:
            with st.container(border=True):
                theme.section_header(
                    "Instant demo workspace",
                    "Load two linked CSVs (`sales_orders` & `customers`) to test prep, charts, and SQL JOINs immediately.",
                )
                st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
                if st.button("Load Demo Dataset ⚡", key="ws_load_demo_btn", type="primary", width="stretch"):
                    if load_demo_datasets():
                        st.rerun()
        return

    header_left, header_right = st.columns([4.2, 1.4], vertical_alignment="center")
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
    col_add, col_rep = st.columns(2, gap="medium")
    with col_add:
        with st.expander("➕ Add another dataset (for JOINs / comparisons)"):
            _, loaded_extra = _render_upload_panel(
                dataset,
                title="Add additional table",
                add_as_additional=True,
                key_suffix="add_extra",
            )
            if loaded_extra:
                st.toast("Added table to multi-dataset workspace!", icon="➕")
                st.rerun()
    with col_rep:
        with st.expander("↺ Replace current dataset"):
            _, loaded_now = _render_upload_panel(
                dataset,
                title="Replace current dataset",
                add_as_additional=False,
                key_suffix="replace",
            )
            if loaded_now:
                st.toast("Workspace dataset replaced!", icon="🔄")
                st.rerun()
