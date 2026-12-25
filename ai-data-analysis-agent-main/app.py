"""DataScope — AI Data Analytics Workspace (Streamlit entrypoint)."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme
from datascope.openrouter import provider_status
from datascope.ui import analyst, dashboard, overview, sidebar, state, visualize


def main() -> None:
    st.set_page_config(
        page_title=config.APP_TITLE,
        page_icon="◈",
        layout="wide",
        initial_sidebar_state="auto",
    )
    theme.inject_theme()
    state.init_state()

    status = provider_status()
    dataset = st.session_state.get("dataset")
    view = sidebar.render_sidebar(dataset, status)

    if dataset is None or view == "Dashboard":
        dashboard.render_dashboard(dataset)
    elif view == "Dataset overview":
        overview.render(dataset)
    elif view == "Visualization":
        visualize.render(dataset)
    else:
        analyst.render(dataset)


if __name__ == "__main__":
    main()
