"""Temporary per-session DuckDB database management with multi-dataset support."""

from __future__ import annotations

import re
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
    tables: tuple[str, ...] = (TABLE_NAME,)
    primary_table: str = TABLE_NAME


_NON_IDENT = re.compile(r"[^a-zA-Z0-9_]+")
_ALLOWED_STATEMENTS = {
    duckdb.StatementType.SELECT,
    duckdb.StatementType.EXPLAIN,
}
_FORBIDDEN_FIRST_KEYWORDS = {
    "ALTER",
    "ATTACH",
    "CALL",
    "CHECKPOINT",
    "COPY",
    "CREATE",
    "DELETE",
    "DETACH",
    "DROP",
    "EXECUTE",
    "EXPORT",
    "IMPORT",
    "INSERT",
    "INSTALL",
    "LOAD",
    "MERGE",
    "PRAGMA",
    "PREPARE",
    "RESET",
    "SET",
    "TRUNCATE",
    "UPDATE",
    "USE",
    "VACUUM",
}
_LEADING_COMMENTS = re.compile(r"^(?:\s+|--[^\n]*(?:\n|$)|/\*.*?\*/)+", re.DOTALL)
_FIRST_KEYWORD = re.compile(r"([A-Za-z]+)")


def sanitize_table_name(raw_name: str, existing: set[str] | None = None) -> str:
    """Convert a filename or label into a safe DuckDB SQL identifier."""
    stem = Path(str(raw_name or "dataset")).stem.lower()
    cleaned = _NON_IDENT.sub("_", stem).strip("_")
    if not cleaned:
        cleaned = "dataset"
    if cleaned[0].isdigit():
        cleaned = f"t_{cleaned}"
    if cleaned == TABLE_NAME:
        cleaned = f"{cleaned}_1"
    if existing is None:
        return cleaned
    candidate = cleaned
    suffix = 2
    while candidate in existing:
        candidate = f"{cleaned}_{suffix}"
        suffix += 1
    return candidate


def _quote_ident(name: str) -> str:
    return '"' + str(name).replace('"', '""') + '"'


def create_database(frame: pd.DataFrame, table_name: str = TABLE_NAME) -> DatabaseHandle:
    """Create a temporary DuckDB database containing one uploaded dataset."""
    return create_multi_database({table_name: frame}, primary_table=table_name)


def create_multi_database(
    datasets: dict[str, pd.DataFrame],
    primary_table: str | None = None,
) -> DatabaseHandle:
    """Create a temporary DuckDB database containing one or more named tables.

    Always exposes `uploaded_data` pointing to the primary dataset so legacy
    single-table queries continue to work alongside cross-dataset JOINs.
    """
    if not datasets:
        raise DatabaseError("At least one dataset is required to build the workspace database.")

    directory = Path(tempfile.mkdtemp(prefix="datascope-"))
    database_path = directory / "dataset.duckdb"
    connection = None
    created_tables: list[str] = []
    chosen_primary = primary_table if primary_table in datasets else next(iter(datasets))

    try:
        connection = duckdb.connect(
            str(database_path),
            config={"enable_external_access": False},
        )
        for tbl_name, frame in datasets.items():
            incoming = frame.reset_index(drop=True)
            temp_view = f"__incoming_{len(created_tables)}"
            connection.register(temp_view, incoming)
            connection.execute(
                f"CREATE TABLE {_quote_ident(tbl_name)} AS SELECT * FROM {_quote_ident(temp_view)}"
            )
            connection.unregister(temp_view)
            created_tables.append(tbl_name)

        # Keep TABLE_NAME ("uploaded_data") available pointing at primary dataset.
        if TABLE_NAME not in created_tables:
            connection.execute(
                f"CREATE VIEW {_quote_ident(TABLE_NAME)} AS SELECT * FROM {_quote_ident(chosen_primary)}"
            )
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

    return DatabaseHandle(
        directory=str(directory),
        path=str(database_path),
        tables=tuple(created_tables),
        primary_table=chosen_primary,
    )


def _clean_sql(query: str) -> str:
    text = str(query or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def run_readonly_sql(
    database_path: str,
    query: str,
    max_rows: int = 1000,
) -> tuple[pd.DataFrame, bool, str | None]:
    """Safely execute a single read-only SQL query and return (dataframe, truncated, error)."""
    sql = _clean_sql(query)
    if not sql:
        return pd.DataFrame(), False, "The SQL query is empty."

    first_keyword = _FIRST_KEYWORD.match(_LEADING_COMMENTS.sub("", sql))
    if (
        first_keyword is None
        or first_keyword.group(1).upper() in _FORBIDDEN_FIRST_KEYWORDS
    ):
        return (
            pd.DataFrame(),
            False,
            "Only read-only SELECT or EXPLAIN statements are allowed.",
        )

    try:
        statements = duckdb.extract_statements(sql)
    except Exception as error:
        return pd.DataFrame(), False, f"SQL parse error: {error}"

    if len(statements) != 1:
        return pd.DataFrame(), False, "Only one SQL statement is allowed per execution."
    if statements[0].type not in _ALLOWED_STATEMENTS:
        return (
            pd.DataFrame(),
            False,
            "Only read-only SELECT or EXPLAIN statements are allowed.",
        )

    connection = None
    try:
        connection = duckdb.connect(
            database_path,
            read_only=True,
            config={"enable_external_access": False},
        )
        rel = connection.sql(sql)
        df = rel.fetchdf()
    except duckdb.Error as error:
        return pd.DataFrame(), False, f"SQL error: {error}"
    except Exception as error:
        return pd.DataFrame(), False, f"Could not execute query: {error}"
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass

    truncated = len(df) > max_rows
    if truncated:
        df = df.head(max_rows).copy()
    return df, truncated, None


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
