"""Tests for DataScope 2.0 enhancements: multi-dataset, prep, workspace, providers, SQL trace, exports."""

from __future__ import annotations

import pandas as pd
import pytest

from datascope.agent_tools import SafeDuckDbTools
from datascope.database import (
    cleanup_database,
    create_multi_database,
    run_readonly_sql,
    sanitize_table_name,
)
from datascope.openrouter import redact_secrets, validate_api_key_format
from datascope.preprocessing import ComputedColumn, FilterRule, PrepPipeline, apply_pipeline
from datascope.profiling import multi_schema_hint
from datascope.visualization import (
    build_chart,
    export_chart_html,
    export_chart_vega_json,
    export_dataframe_csv,
)
from datascope.workspace import (
    delete_workspace_local,
    deserialize_workspace,
    list_local_workspaces,
    load_workspace_local,
    save_workspace_local,
    serialize_workspace,
)


def test_sanitize_table_name():
    assert sanitize_table_name("Sales Orders 2025.csv") == "sales_orders_2025"
    assert sanitize_table_name("2025_data.xlsx") == "t_2025_data"
    assert sanitize_table_name("uploaded_data.csv") == "uploaded_data_1"
    used = {"orders"}
    assert sanitize_table_name("orders.csv", used) == "orders_2"


def test_multi_database_join_and_readonly_guard():
    orders = pd.DataFrame({"order_id": [1, 2], "customer_id": ["C1", "C2"], "revenue": [100, 250]})
    customers = pd.DataFrame({"customer_id": ["C1", "C2"], "segment": ["Enterprise", "SMB"]})
    handle = create_multi_database({"orders": orders, "customers": customers}, primary_table="orders")
    try:
        hint = multi_schema_hint({"orders": orders, "customers": customers}, primary_table="orders")
        assert "orders" in hint and "customers" in hint

        df, truncated, err = run_readonly_sql(
            handle.path,
            "SELECT c.segment, SUM(o.revenue) AS rev FROM orders o JOIN customers c ON o.customer_id = c.customer_id GROUP BY c.segment",
        )
        assert err is None
        assert not truncated
        assert len(df) == 2

        _, _, block_err = run_readonly_sql(handle.path, "DROP TABLE orders")
        assert block_err is not None

        # Verify uploaded_data alias still works
        alias_df, _, alias_err = run_readonly_sql(handle.path, "SELECT COUNT(*) AS n FROM uploaded_data")
        assert alias_err is None
        assert int(alias_df["n"].iloc[0]) == 2
    finally:
        cleanup_database(handle)


def test_safe_tools_logs_queries_and_steps():
    orders = pd.DataFrame({"x": [10, 20, 30]})
    handle = create_multi_database({"orders": orders}, primary_table="orders")
    tools = SafeDuckDbTools(db_path=handle.path, read_only=True, config={"enable_external_access": False})
    try:
        res = tools.run_query("SELECT SUM(x) AS total FROM uploaded_data")
        assert "60" in res
        assert len(tools.query_log) == 1
        assert tools.query_log[0]["ok"] is True
        assert len(tools.step_log) == 1
    finally:
        tools.close()
        cleanup_database(handle)


def test_preprocessing_pipeline_end_to_end():
    raw = pd.DataFrame(
        {
            "region": ["North", "South", "North", "North"],
            "revenue": [100.0, None, 200.0, 200.0],
            "cost": [60.0, 40.0, 120.0, 120.0],
            "unused": ["a", "b", "c", "c"],
        }
    )
    pipe = PrepPipeline(
        selected_columns=["region", "revenue", "cost"],
        renames={"region": "territory"},
        imputations={"revenue": ("Fill with mean (numeric)", "")},
        drop_duplicates=True,
        filters=[FilterRule("region", "==", "North")],
        computed_columns=[ComputedColumn("profit", "revenue", "-", right_col="cost")],
    )
    out, log, warnings = apply_pipeline(raw, pipe)
    assert not warnings
    assert len(log) >= 4
    assert list(out.columns) == ["territory", "revenue", "cost", "profit"]
    assert len(out) == 2
    assert list(out["profit"]) == [40.0, 80.0]


def test_workspace_serialization_and_local_storage(tmp_path):
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    payload = serialize_workspace(
        name="Test WS",
        description="Unit test workspace",
        datasets={"demo": {"name": "demo.csv", "sheet": None, "size_bytes": 12, "truncated": False, "frame": df}},
        active_tag="demo",
        history=[{"role": "user", "content": "hi"}],
        viz_prefs={"color_scheme": "Electric Green"},
        dark_mode=True,
        workspace_id="test_ws_01",
    )
    saved_path = save_workspace_local(payload, "test_ws_01", directory=tmp_path)
    assert saved_path.is_file()

    listing = list_local_workspaces(directory=tmp_path)
    assert len(listing) == 1
    assert listing[0].name == "Test WS"

    loaded = load_workspace_local("test_ws_01", directory=tmp_path)
    assert loaded["dark_mode"] is True
    assert loaded["viz_prefs"]["color_scheme"] == "Electric Green"
    assert len(loaded["datasets"]["demo"]["frame"]) == 2
    assert deserialize_workspace(payload)["meta"]["id"] == "test_ws_01"

    assert delete_workspace_local("test_ws_01", directory=tmp_path) is True
    assert list_local_workspaces(directory=tmp_path) == []


def test_provider_key_validation_and_redaction():
    assert validate_api_key_format("openrouter", "sk-or-v1-1234567890")[0] is True
    assert validate_api_key_format("openrouter", "bad-key")[0] is False
    assert validate_api_key_format("anthropic", "sk-ant-api03-123456")[0] is True
    assert validate_api_key_format("google", "AIzaSy1234567890")[0] is True
    assert validate_api_key_format("xai", "xai-1234567890")[0] is True
    assert validate_api_key_format("groq", "gsk_1234567890")[0] is True

    leaked = "Error with sk-ant-api03-SECRETTOKEN12345 and AIzaSyABCDEFGH123456789012345"
    redacted = redact_secrets(leaked)
    assert "SECRETTOKEN" not in redacted
    assert "AIzaSy" not in redacted


def test_visualization_customization_and_exports():
    df = pd.DataFrame({"cat": ["A", "B", "C"], "val": [10, 25, 15]})
    result = build_chart(
        df,
        "Bar chart",
        x_column="cat",
        y_column="val",
        aggregation="Sum",
        color_scheme="Electric Green",
        chart_height=420,
        sort_order="ascending",
        show_labels=True,
        dark_mode=True,
    )
    assert result.data is not None
    assert len(export_dataframe_csv(result.data)) > 0
    assert b"vega" in export_chart_html(result.chart).lower()
    assert b"$schema" in export_chart_vega_json(result.chart)
