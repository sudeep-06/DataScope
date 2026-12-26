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


def test_landing_page_is_minimal_and_routes_to_workspace():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception
    assert len(app.sidebar) == 0
    assert len(app.button) == 1
    assert app.button[0].key == "landing_launch_workspace_btn"
    assert any("<video" in m.value and "loop" in m.value for m in app.markdown)
    assert any(
        "From raw data to actionable intelligence. All in one workspace." in m.value
        for m in app.markdown
    )
    assert not app.file_uploader

    app.button(key="landing_launch_workspace_btn").click().run()
    assert not app.exception
    assert app.session_state["entered_workspace"] is True
    assert len(app.sidebar) > 0
    assert not any("<video" in m.value for m in app.markdown)

    app.button(key="sidebar_landing_btn").click().run()
    assert not app.exception
    assert app.session_state["entered_workspace"] is False
    assert len(app.sidebar) == 0
    assert len(app.button) == 1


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
