"""Read-only DuckDB tools for the Agno analyst agent."""

from __future__ import annotations

import re
from typing import Any

import duckdb
from agno.tools.duckdb import DuckDbTools

from .config import MAX_QUERY_ROWS, MAX_RESULT_CHARS

SAFE_TOOLS = [
    "show_tables",
    "describe_table",
    "inspect_query",
    "run_query",
    "summarize_table",
]

_ALLOWED_STATEMENTS = {
    duckdb.StatementType.SELECT,
    duckdb.StatementType.EXPLAIN,
}
_READ_ONLY_ERROR = (
    "Error: only read-only SELECT statements are allowed. "
    "Do not use DDL, DML, PRAGMA, SET, ATTACH, or COPY."
)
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


def _clean_sql(query: str) -> str:
    text = str(query or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def _clip(text: str, limit: int) -> str:
    value = str(text)
    return value if len(value) <= limit else value[:limit] + "…"


def _format_cell(value: Any) -> str:
    if value is None:
        return "NULL"
    text = str(value).replace("\r", " ").replace("\n", " ").strip()
    return _clip(text, 200)


class SafeDuckDbTools(DuckDbTools):
    """DuckDbTools with strict read-only SQL and bounded result sizes."""

    def run_query(self, query: str) -> str:
        sql = _clean_sql(query)
        if not sql:
            return "Error: the SQL query is empty."
        first_keyword = _FIRST_KEYWORD.match(_LEADING_COMMENTS.sub("", sql))
        if (
            first_keyword is None
            or first_keyword.group(1).upper() in _FORBIDDEN_FIRST_KEYWORDS
        ):
            return _READ_ONLY_ERROR
        try:
            statements = duckdb.extract_statements(sql)
        except Exception:
            return (
                "Error: the SQL query could not be parsed. "
                "Use one read-only SELECT statement."
            )
        if len(statements) != 1:
            return "Error: only one SQL statement is allowed per call."
        if statements[0].type not in _ALLOWED_STATEMENTS:
            return _READ_ONLY_ERROR
        try:
            result = self.connection.sql(sql)
            columns = [str(column) for column in result.columns]
            rows = result.fetchmany(MAX_QUERY_ROWS + 1)
        except duckdb.Error as error:
            return f"SQL error: {_clip(str(error), 400)}"
        except Exception:
            return "Error: the query could not be executed."

        truncated_rows = len(rows) > MAX_QUERY_ROWS
        rows = rows[:MAX_QUERY_ROWS]
        lines = [" | ".join(columns)]
        for row in rows:
            lines.append(" | ".join(_format_cell(value) for value in row))
        if not rows:
            lines.append("(0 rows)")
        output = "\n".join(lines)
        if truncated_rows:
            output += (
                f"\n[Showing the first {MAX_QUERY_ROWS} rows. "
                "Aggregate or narrow the query for complete results.]"
            )
        if len(output) > MAX_RESULT_CHARS:
            output = (
                output[:MAX_RESULT_CHARS]
                + "\n[Result truncated to save tokens. Aggregate or narrow the query.]"
            )
        return output

    def close(self) -> None:
        """Close the cached DuckDB connection if it was opened."""
        connection = getattr(self, "_connection", None)
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass
            self._connection = None


def close_tools(tools: SafeDuckDbTools | None) -> None:
    if tools is not None:
        tools.close()
