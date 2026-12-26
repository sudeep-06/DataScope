"""Main view smoke tests with Streamlit AppTest across all DataScope 2.0 views."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from datascope.database import cleanup_database, create_database
from datascope.ingestion import read_dataset
from datascope.profiling import (
    column_profile,
    compute_overview,
    quality_checks,
    schema_hint,
)

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_landing_page_renders_without_dataset():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception


def test_landing_page_renders_and_routes_to_workspace():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception
    assert len(app.sidebar) == 0
    assert not app.file_uploader

    md = "\n".join(m.value for m in app.markdown)
    assert "Spreadsheets meet" in md
    assert "Multi-CSV" in md
    assert "Live Prep" in md
    assert "DuckDB Powered" in md
    assert "AI Insights" in md
    assert "<video" in md and "controls" in md and "autoplay" not in md
    assert "From raw data to actionable intelligence. All in one workspace." in md
    assert "Interactive Data Prep" in md
    assert "Transparent SQL Inspector" in md
    assert "Multi-Dataset Intelligence" in md
    assert "One-Click Export" in md
    assert "Load Files" in md
    assert "Profile &amp; Prepare" in md
    assert "Visualize &amp; Export" in md
    assert "AI SQL Analyst" in md
    assert "Your next insight starts with your data." in md

    assert app.button(key="landing_launch_workspace_btn") is not None
    assert app.button(key="landing_closing_launch_btn") is not None
    assert app.button(key="landing_theme_toggle") is not None

    app.button(key="landing_launch_workspace_btn").click().run()
    assert not app.exception
    assert app.session_state["entered_workspace"] is True
    assert len(app.sidebar) > 0
    assert not any("<video" in m.value for m in app.markdown)

    app.button(key="sidebar_landing_btn").click().run()
    assert not app.exception
    assert app.session_state["entered_workspace"] is False
    assert len(app.sidebar) == 0


@pytest.fixture
def dataset_state():
    content = b"cat,val,score\nx,1,10\ny,2,20\nx,3,30\n"
    dataset = read_dataset("sample.csv", content)
    handle = create_database(dataset.frame)
    metrics = compute_overview(dataset.frame)
    state = {
        "dataset": dataset,
        "datasets": {"sample": dataset},
        "active_dataset_tag": "sample",
        "database": handle,
        "dataset_digest": "test",
        "overview_metrics": metrics,
        "column_profile": column_profile(dataset.frame),
        "quality_checks": quality_checks(dataset.frame, metrics, False),
        "schema_hint": schema_hint(dataset.frame),
        "entered_workspace": True,
    }
    try:
        yield state
    finally:
        cleanup_database(handle)


@pytest.mark.parametrize(
    "view",
    [
        "Dashboard",
        "Dataset overview",
        "Data prep",
        "Visualization",
        "AI analyst",
        "Workspaces",
        "Settings",
        "About",
    ],
)
def test_main_view_renders_with_dataset(dataset_state, view):
    app = AppTest.from_file(APP_PATH, default_timeout=30)
    for key, value in dataset_state.items():
        app.session_state[key] = value
    app.session_state["active_view"] = view
    app.run()
    assert not app.exception


def test_dark_mode_renders_cleanly(dataset_state):
    app = AppTest.from_file(APP_PATH, default_timeout=30)
    for key, value in dataset_state.items():
        app.session_state[key] = value
    app.session_state["dark_mode"] = True
    app.session_state["active_view"] = "Visualization"
    app.run()
    assert not app.exception
