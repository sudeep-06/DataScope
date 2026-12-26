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

    status = provider_status()
    dataset = st.session_state.get("dataset")
    if not bool(st.session_state.get("entered_workspace", False)):
        dashboard.render_landing_view()
        return

    view = sidebar.render_sidebar(dataset, status)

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


if __name__ == "__main__":
    main()
