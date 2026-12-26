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


def test_landing_and_workspace_separation():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception
    assert app.session_state["entered_workspace"] is False
    assert len(app.sidebar) == 0
    assert any("<video" in m.value and "loop" in m.value for m in app.markdown)

    app.button(key="landing_launch_workspace_btn").click().run()
    assert not app.exception
    assert app.session_state["entered_workspace"] is True
    assert len(app.sidebar) > 0
    assert not any("<video" in m.value for m in app.markdown)

    app.button(key="sidebar_landing_btn").click().run()
    assert not app.exception
    assert app.session_state["entered_workspace"] is False
    assert len(app.sidebar) == 0


def test_landing_page_how_it_works_toggle():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception
    assert not app.session_state["show_how_it_works"]
    app.button(key="landing_how_it_works_btn").click().run()
    assert not app.exception
    assert app.session_state["show_how_it_works"] is True
    app.button(key="landing_how_it_works_btn").click().run()
    assert not app.exception
    assert app.session_state["show_how_it_works"] is False


def test_landing_page_launch_and_demo_load():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception
    app.button(key="landing_load_demo_btn").click().run()
    assert not app.exception
    assert app.session_state["dataset"] is not None
    assert "sales_orders" in app.session_state["datasets"]
    assert "customers" in app.session_state["datasets"]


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
