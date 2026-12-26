"""Read-only DuckDB tools for the Agno analyst agent with query inspection logging."""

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
    """DuckDbTools with strict read-only SQL, bounded result sizes, and inspection log."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.query_log: list[dict[str, Any]] = []
        self.step_log: list[dict[str, Any]] = []

    def _record_query(self, sql: str, output: str, ok: bool) -> None:
        self.query_log.append(
            {
                "sql": sql,
                "output_preview": _clip(output, 1500),
                "ok": ok,
            }
        )
        self.step_log.append(
            {
                "tool": "run_query",
                "summary": _clip(sql.replace("\n", " "), 120),
                "ok": ok,
            }
        )

    def show_tables(self, show_all: bool = False) -> str:
        result = super().show_tables(show_all=show_all)
        self.step_log.append({"tool": "show_tables", "summary": "Listed workspace tables", "ok": True})
        return result

    def describe_table(self, table: str) -> str:
        result = super().describe_table(table=table)
        self.step_log.append({"tool": "describe_table", "summary": f"Inspected schema of {table}", "ok": True})
        return result

    def summarize_table(self, table: str) -> str:
        result = super().summarize_table(table=table)
        self.step_log.append({"tool": "summarize_table", "summary": f"Summarized statistics for {table}", "ok": True})
        return result

    def run_query(self, query: str) -> str:
        sql = _clean_sql(query)
        if not sql:
            msg = "Error: the SQL query is empty."
            self._record_query(sql, msg, ok=False)
            return msg
        first_keyword = _FIRST_KEYWORD.match(_LEADING_COMMENTS.sub("", sql))
        if (
            first_keyword is None
            or first_keyword.group(1).upper() in _FORBIDDEN_FIRST_KEYWORDS
        ):
            self._record_query(sql, _READ_ONLY_ERROR, ok=False)
            return _READ_ONLY_ERROR
        try:
            statements = duckdb.extract_statements(sql)
        except Exception:
            msg = (
                "Error: the SQL query could not be parsed. "
                "Use one read-only SELECT statement."
            )
            self._record_query(sql, msg, ok=False)
            return msg
        if len(statements) != 1:
            msg = "Error: only one SQL statement is allowed per call."
            self._record_query(sql, msg, ok=False)
            return msg
        if statements[0].type not in _ALLOWED_STATEMENTS:
            self._record_query(sql, _READ_ONLY_ERROR, ok=False)
            return _READ_ONLY_ERROR
        try:
            result = self.connection.sql(sql)
            columns = [str(column) for column in result.columns]
            rows = result.fetchmany(MAX_QUERY_ROWS + 1)
        except duckdb.Error as error:
            msg = f"SQL error: {_clip(str(error), 400)}"
            self._record_query(sql, msg, ok=False)
            return msg
        except Exception:
            msg = "Error: the query could not be executed."
            self._record_query(sql, msg, ok=False)
            return msg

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
        self._record_query(sql, output, ok=True)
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
