"""Temporary database cleanup tests for uploads and session reset."""

from pathlib import Path

import pandas as pd
import pytest

from datascope.database import cleanup_database
from datascope.ui import dashboard, state


class FakeUpload:
    def __init__(self, name: str, content: bytes):
        self.name = name
        self._content = content

    def getvalue(self) -> bytes:
        return self._content


class FakeStreamlit:
    def __init__(self):
        self.session_state = {}
        self.errors = []

    def error(self, message: str) -> None:
        self.errors.append(message)


@pytest.fixture
def temp_database_root(tmp_path, monkeypatch):
    created = []

    def fake_mkdtemp(prefix="tmp", dir=None):
        directory = tmp_path / f"{prefix}{len(created)}"
        directory.mkdir()
        created.append(directory)
        return str(directory)

    monkeypatch.setattr("datascope.database.tempfile.mkdtemp", fake_mkdtemp)
    monkeypatch.setattr(
        "datascope.database.tempfile.gettempdir",
        lambda: str(tmp_path.resolve()),
    )
    return created


def test_failed_profiling_cleans_new_database(temp_database_root, monkeypatch):
    fake_st = FakeStreamlit()
    monkeypatch.setattr(dashboard, "st", fake_st)

    def fail_profiling(frame):
        raise RuntimeError("profiling failed")

    monkeypatch.setattr(dashboard, "column_profile", fail_profiling)
    upload = FakeUpload("data.csv", b"cat,val\nx,1\ny,2\n")

    current, loaded = dashboard._process_upload(upload, None)

    assert current is None
    assert loaded is False
    assert fake_st.errors == ["The dataset could not be loaded. Check the file and try again."]
    assert len(temp_database_root) == 1
    assert not temp_database_root[0].exists()


def test_replacing_dataset_cleans_old_database(temp_database_root, monkeypatch):
    fake_st = FakeStreamlit()
    monkeypatch.setattr(dashboard, "st", fake_st)

    first = FakeUpload("first.csv", b"cat,val\nx,1\ny,2\n")
    loaded_first, loaded_now = dashboard._process_upload(first, None)
    assert loaded_first is not None
    assert loaded_now is True
    old_handle = fake_st.session_state["database"]
    old_directory = temp_database_root[0]
    assert old_directory.exists()

    second = FakeUpload("second.csv", b"cat,val\nx,10\n")
    loaded_second, loaded_now = dashboard._process_upload(
        second, loaded_first
    )
    assert loaded_second is not None
    assert loaded_now is True
    assert fake_st.session_state["dataset_digest"] != ""
    assert not old_directory.exists()
    assert temp_database_root[1].exists()

    cleanup_directory = Path(fake_st.session_state["database"].directory)
    cleanup_database(fake_st.session_state["database"])
    assert not cleanup_directory.exists()


def test_clear_session_cleans_database_and_state(temp_database_root, monkeypatch):
    fake_st = FakeStreamlit()
    monkeypatch.setattr(state, "st", fake_st)

    handle = dashboard.create_database(pd.DataFrame({"x": [1, 2]}))
    fake_st.session_state.update(
        {
            "dataset": object(),
            "database": handle,
            "dataset_digest": "abc",
            "history": [{"role": "user", "content": "hi"}],
            "active_view": "AI analyst",
        }
    )

    state.clear_session()

    assert not temp_database_root[0].exists()
    assert "dataset" not in fake_st.session_state
    assert "database" not in fake_st.session_state
    assert fake_st.session_state["history"] == []
    assert fake_st.session_state["active_view"] == "Dashboard"
    assert fake_st.session_state["uploader_version"] == 1
