"""DataScope — AI Data Analytics Workspace (Streamlit entrypoint)."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme
from datascope.openrouter import provider_status
from datascope.ui import (
    about,
    analyst,
    dashboard,
    dataprep,
    landing,
    overview,
    settings,
    sidebar,
    state,
    visualize,
    workspaces,
)


def main() -> None:
    st.set_page_config(
        page_title=config.APP_TITLE,
        page_icon="◈",
        layout="wide",
        initial_sidebar_state="auto",
    )
    state.init_state()
    theme.inject_theme(dark_mode=bool(st.session_state.get("dark_mode", False)))

    def _render_landing() -> None:
        landing.render(on_launch=lambda: st.switch_page(workspace_page))

    def _render_workspace() -> None:
        st.session_state["entered_workspace"] = True
        status = provider_status()
        dataset = st.session_state.get("dataset")
        view = sidebar.render_sidebar(
            dataset,
            status,
            on_back_to_landing=lambda: _go_to_landing(landing_page),
        )

        if view == "Settings":
            settings.render()
        elif view == "About":
            about.render()
        elif view == "Workspaces":
            workspaces.render()
        elif dataset is None or view == "Dashboard":
            dashboard.render_dashboard(dataset)
        elif view == "Dataset overview":
            overview.render(dataset)
        elif view == "Data prep":
            dataprep.render(dataset)
        elif view == "Visualization":
            visualize.render(dataset)
        else:
            analyst.render(dataset)

    landing_page = st.Page(_render_landing, title="DataScope", url_path="", default=True)
    workspace_page = st.Page(_render_workspace, title="Workspace", url_path="workspace")
    nav = st.navigation([landing_page, workspace_page], position="hidden")
    nav.run()


def _go_to_landing(landing_page: st.Page) -> None:
    state.back_to_landing()
    st.switch_page(landing_page)


if __name__ == "__main__":
    main()
