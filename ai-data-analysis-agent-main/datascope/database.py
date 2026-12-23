"""Temporary per-session DuckDB database management."""

from __future__ import annotations

import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

import duckdb
import pandas as pd

from .config import TABLE_NAME


class DatabaseError(RuntimeError):
    """A user-facing problem while preparing the local DuckDB workspace."""


@dataclass(frozen=True)
class DatabaseHandle:
    directory: str
    path: str


def create_database(frame: pd.DataFrame) -> DatabaseHandle:
    """Create a temporary DuckDB database containing only the uploaded dataset."""
    directory = Path(tempfile.mkdtemp(prefix="datascope-"))
    database_path = directory / "dataset.duckdb"
    connection = None
    try:
        connection = duckdb.connect(
            str(database_path),
            config={"enable_external_access": False},
        )
        incoming = frame.reset_index(drop=True)
        connection.register("incoming_frame", incoming)
        connection.execute(
            f"CREATE TABLE {TABLE_NAME} AS SELECT * FROM incoming_frame"
        )
        connection.unregister("incoming_frame")
    except Exception as error:
        shutil.rmtree(directory, ignore_errors=True)
        raise DatabaseError(
            "Could not prepare the DuckDB workspace for this dataset. "
            "Check column types and try a clean CSV or XLSX file."
        ) from error
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass

    return DatabaseHandle(directory=str(directory), path=str(database_path))


def cleanup_database(handle: DatabaseHandle | None) -> None:
    """Remove a temporary database directory created by this application."""
    if handle is None:
        return
    path = Path(handle.directory)
    try:
        resolved = path.resolve()
        temp_root = Path(tempfile.gettempdir()).resolve()
    except Exception:
        return
    if resolved.parent != temp_root or not resolved.name.startswith("datascope-"):
        return
    shutil.rmtree(resolved, ignore_errors=True)
