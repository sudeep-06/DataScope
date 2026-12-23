"""Read-only SQL guard tests."""

import pandas as pd
import pytest

from datascope.agent_tools import SafeDuckDbTools
from datascope.database import cleanup_database, create_database


@pytest.fixture
def tools():
    handle = create_database(
        pd.DataFrame({"x": [1, 2, 3], "label": ["a", "b", "c"]})
    )
    duckdb_tools = SafeDuckDbTools(
        db_path=handle.path,
        read_only=True,
        config={"enable_external_access": False},
    )
    try:
        yield duckdb_tools
    finally:
        duckdb_tools.close()
        cleanup_database(handle)


def test_select_with_comments_and_code_fence(tools):
    result = tools.run_query(
        "-- total for x\nSELECT SUM(x) AS total FROM uploaded_data"
    )
    assert "6" in result

    result = tools.run_query(
        "/* count rows */ SELECT COUNT(*) AS n FROM uploaded_data"
    )
    assert "3" in result

    result = tools.run_query(
        "```sql\nSELECT MAX(x) AS top FROM uploaded_data\n```"
    )
    assert "3" in result


@pytest.mark.parametrize(
    "query",
    [
        "PRAGMA database_list",
        "-- comment\nPRAGMA database_list",
        "/* comment */ PRAGMA database_list",
    ],
)
def test_pragma_is_blocked_even_with_comments(tools, query):
    result = tools.run_query(query)
    assert "only read-only SELECT" in result


@pytest.mark.parametrize(
    "query",
    [
        "DROP TABLE uploaded_data",
        "CREATE TABLE extra (a INT)",
        "SET memory_limit = '1GB'",
        "ATTACH ':memory:' AS other",
        "COPY (SELECT 1) TO '/tmp/out.csv'",
        "SELECT 1; SELECT 2",
    ],
)
def test_non_select_and_multiple_statements_are_blocked(tools, query):
    result = tools.run_query(query)
    assert result.startswith("Error:")
