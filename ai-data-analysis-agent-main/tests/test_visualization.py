"""Chart validation and build tests."""

import pandas as pd
import pytest

from datascope.visualization import ChartError, build_chart


@pytest.fixture
def frame():
    return pd.DataFrame(
        {
            "category": ["a", "b", "a", "c"],
            "value": [1.0, 2.0, 3.0, 4.0],
            "other": [10.0, 20.0, 30.0, 40.0],
        }
    )


@pytest.mark.parametrize(
    "chart_type, kwargs",
    [
        ("Bar chart", {"x_column": "category", "y_column": "value"}),
        (
            "Line chart",
            {
                "x_column": "category",
                "y_column": "value",
                "aggregation": "Average",
            },
        ),
        ("Scatter plot", {"x_column": "value", "y_column": "other"}),
        ("Histogram", {"x_column": "value"}),
        ("Correlation heatmap", {}),
        ("Category distribution", {"x_column": "category"}),
    ],
)
def test_valid_chart_types_build(frame, chart_type, kwargs):
    result = build_chart(frame, chart_type, **kwargs)
    assert result.chart is not None
    assert result.rows_used > 0


@pytest.mark.parametrize(
    "kwargs, expected",
    [
        ({"chart_type": "Pie chart"}, "supported chart type"),
        (
            {
                "chart_type": "Bar chart",
                "x_column": "category",
                "y_column": "value",
                "aggregation": "Total",
            },
            "supported aggregation",
        ),
        (
            {"chart_type": "Bar chart", "x_column": "missing", "y_column": "value"},
            "valid column for the X-axis",
        ),
        (
            {"chart_type": "Bar chart", "x_column": "category", "y_column": "category"},
            "Y-axis must be a numeric column",
        ),
        (
            {
                "chart_type": "Bar chart",
                "x_column": "category",
                "y_column": "value",
                "group_column": "category",
            },
            "grouping column must be different",
        ),
        (
            {"chart_type": "Scatter plot", "x_column": "value", "y_column": "value"},
            "two different numeric columns",
        ),
        (
            {"chart_type": "Histogram", "x_column": "category"},
            "X-axis must be a numeric column",
        ),
        (
            {"chart_type": "Category distribution", "x_column": "missing"},
            "valid column for the category column",
        ),
    ],
)
def test_invalid_chart_configuration_raises(frame, kwargs, expected):
    with pytest.raises(ChartError, match=expected):
        build_chart(frame, **kwargs)


def test_heatmap_requires_two_numeric_columns():
    frame = pd.DataFrame({"category": ["a", "b"], "value": [1.0, 2.0]})
    with pytest.raises(ChartError, match="At least two numeric columns"):
        build_chart(frame, "Correlation heatmap")
