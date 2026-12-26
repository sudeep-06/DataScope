"""Workspace persistence UI: save, load, export, and delete analysis sessions."""

from __future__ import annotations

import uuid

import streamlit as st

from datascope import theme
from datascope.ingestion import LoadedDataset
from datascope.ui import components, state
from datascope.workspace import (
    WorkspaceError,
    delete_workspace_local,
    deserialize_workspace,
    list_local_workspaces,
    load_workspace_local,
    save_workspace_local,
    serialize_workspace,
)


def _restore_workspace(bundle: dict) -> None:
    datasets = bundle.get("datasets", {})
    if not datasets:
        raise WorkspaceError("This workspace contains no datasets.")
    first_tag = None
    for idx, (tag, info) in enumerate(datasets.items()):
        ds = LoadedDataset(
            frame=info["frame"],
            name=info["name"],
            sheet=info.get("sheet"),
            size_bytes=info.get("size_bytes", 0),
            truncated=bool(info.get("truncated", False)),
        )
        state.register_dataset(ds, tag=tag, replace_all=(idx == 0))
        if first_tag is None:
            first_tag = tag
    active_tag = bundle.get("active_tag") or first_tag
    if active_tag and active_tag in datasets:
        state.switch_active_dataset(active_tag)
    st.session_state["history"] = list(bundle.get("history", []))
    st.session_state["viz_prefs"] = dict(bundle.get("viz_prefs", {}))
    st.session_state["dark_mode"] = bool(bundle.get("dark_mode", False))
    st.session_state["entered_workspace"] = True


def render() -> None:
    theme.section_header(
        "Workspaces & persistence",
        "Save and restore datasets, chat history, SQL traces, chart preferences, and theme. Credentials are never included in saved workspaces.",
    )
    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)

    datasets_map: dict[str, LoadedDataset] = st.session_state.get("datasets", {})
    has_data = isinstance(datasets_map, dict) and len(datasets_map) > 0

    col_save, col_import = st.columns([1.2, 1.0], gap="medium")
    with col_save:
        with st.container(border=True):
            st.markdown("#### Save current workspace")
            if not has_data:
                components.status_banner(
                    "warning",
                    "No active dataset",
                    "Load a dataset (or the demo workspace) before saving.",
                )
            ws_name = st.text_input("Workspace name", placeholder="e.g. Q4 Revenue Review", key="ws_save_name")
            ws_desc = st.text_area("Description (optional)", placeholder="Notes on findings or active filters...", height=80, key="ws_save_desc")

            c1, c2 = st.columns(2, gap="small")
            ws_payload = None
            ws_id = uuid.uuid4().hex[:12]
            if has_data and ws_name.strip():
                serial_dict = {
                    tag: {
                        "name": ds.name,
                        "sheet": ds.sheet,
                        "size_bytes": ds.size_bytes,
                        "truncated": ds.truncated,
                        "frame": ds.frame,
                    }
                    for tag, ds in datasets_map.items()
                }
                ws_payload = serialize_workspace(
                    name=ws_name,
                    description=ws_desc,
                    datasets=serial_dict,
                    active_tag=st.session_state.get("active_dataset_tag"),
                    history=st.session_state.get("history", []),
                    viz_prefs=st.session_state.get("viz_prefs", {}),
                    dark_mode=bool(st.session_state.get("dark_mode", False)),
                    workspace_id=ws_id,
                )

            with c1:
                if st.button(
                    "Save locally",
                    key="ws_save_local_btn",
                    type="primary",
                    width="stretch",
                    disabled=not has_data,
                ):
                    if not ws_name.strip():
                        st.error("Please enter a workspace name.")
                    elif ws_payload is not None:
                        try:
                            save_workspace_local(ws_payload, ws_id)
                            st.toast(f"Saved workspace '{ws_name.strip()}'!", icon="💾")
                            st.rerun()
                        except WorkspaceError as err:
                            st.error(str(err))
            with c2:
                if ws_payload is not None:
                    safe_file = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in ws_name.strip().lower()) or "workspace"
                    st.download_button(
                        "⬇ Export JSON",
                        data=ws_payload,
                        file_name=f"{safe_file}.datascope.json",
                        mime="application/json",
                        key="ws_export_json_btn",
                        width="stretch",
                    )
                else:
                    st.button("⬇ Export JSON", disabled=True, width="stretch", key="ws_export_disabled")

    with col_import:
        with st.container(border=True):
            st.markdown("#### Import workspace file")
            theme.small_note("Works seamlessly on Streamlit Cloud and across devices.")
            uploaded_ws = st.file_uploader(
                "Upload a .datascope.json file",
                type=["json"],
                key="ws_import_uploader",
            )
            if uploaded_ws is not None:
                if st.button("Restore uploaded workspace", key="ws_restore_upload_btn", type="primary", width="stretch"):
                    try:
                        bundle = deserialize_workspace(uploaded_ws.getvalue())
                        _restore_workspace(bundle)
                        st.toast(f"Restored '{bundle['meta'].get('name', 'workspace')}'!", icon="✅")
                        st.rerun()
                    except WorkspaceError as err:
                        st.error(str(err))

    st.markdown('<div class="ds-spacer-md"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        theme.section_header(
            "Saved local workspaces",
            "Reload or remove workspaces stored on this host.",
        )
        saved = list_local_workspaces()
        if not saved:
            theme.small_note("No local workspaces saved yet.")
        else:
            for meta in saved:
                rc1, rc2, rc3 = st.columns([3.2, 1.0, 0.9], vertical_alignment="center")
                with rc1:
                    desc_part = f" — {meta.description}" if meta.description else ""
                    st.markdown(
                        f"**{theme.escape(meta.name)}**{theme.escape(desc_part)}  \n"
                        f"<span class='ds-meta'>{meta.dataset_count} dataset(s) · {meta.message_count} messages · {theme.escape(meta.updated_at)}</span>",
                        unsafe_allow_html=True,
                    )
                with rc2:
                    if st.button("Load", key=f"ws_load_{meta.id}", width="stretch"):
                        try:
                            bundle = load_workspace_local(meta.id)
                            _restore_workspace(bundle)
                            st.toast(f"Loaded '{meta.name}'!", icon="✅")
                            st.rerun()
                        except WorkspaceError as err:
                            st.error(str(err))
                with rc3:
                    if st.button("Delete", key=f"ws_del_{meta.id}", width="stretch"):
                        delete_workspace_local(meta.id)
                        st.toast(f"Deleted '{meta.name}'", icon="🗑️")
                        st.rerun()
