"""Interactive chart building and validation with Altair."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import altair as alt
import pandas as pd

from .profiling import numeric_columns

ACCENT = "#4F46E5"
PALETTE = [
    "#4F46E5",
    "#7C3AED",
    "#0EA5E9",
    "#10B981",
    "#F59E0B",
    "#EF4444",
    "#EC4899",
    "#14B8A6",
]
MISSING_LABEL = "(missing)"

CHART_TYPES = [
    "Bar chart",
    "Line chart",
    "Scatter plot",
    "Histogram",
    "Correlation heatmap",
    "Category distribution",
]
AGGREGATIONS = ["Sum", "Average", "Median", "Min", "Max", "Count"]
_AGG_FUNCTIONS = {
    "Sum": "sum",
    "Average": "mean",
    "Median": "median",
    "Min": "min",
    "Max": "max",
}
MAX_BAR_CATEGORIES = 25
MAX_BAR_GROUPS = 12
MAX_LINE_POINTS = 500
MAX_SCATTER_ROWS = 2000
MAX_HEATMAP_COLUMNS = 12
MAX_DISTRIBUTION_CATEGORIES = 20
MAX_DISTRIBUTION_GROUPS = 10


class ChartError(ValueError):
    """A user-facing chart configuration problem."""


@dataclass(frozen=True)
class ChartResult:
    chart: Any
    note: str | None
    rows_used: int


def _category_labels(series: pd.Series) -> pd.Series:
    labels = series.astype("string").fillna(MISSING_LABEL)
    return labels.astype(str)


def _style_chart(chart: Any, height: int = 380) -> Any:
    configured = (
        chart.properties(height=height)
        .configure_view(strokeWidth=0)
        .configure_axis(
            gridColor="#EEF0F4",
            domainColor="#D1D5DB",
            tickColor="#D1D5DB",
            labelColor="#4B5563",
            titleColor="#374151",
            labelFontSize=11,
            titleFontSize=12,
            titleFontWeight=600,
        )
        .configure_legend(
            labelColor="#374151",
            titleColor="#374151",
            labelFontSize=11,
            titleFontSize=12,
        )
    )
    return configured


def _require_column(frame: pd.DataFrame, column: str, role: str) -> None:
    if not column or column not in frame.columns:
        raise ChartError(f"Select a valid column for the {role}.")


def _require_numeric(frame: pd.DataFrame, column: str, role: str) -> None:
    _require_column(frame, column, role)
    if column not in numeric_columns(frame):
        raise ChartError(f"The {role} must be a numeric column.")


def _clean_group(
    frame: pd.DataFrame,
    group_column: str | None,
    excluded: tuple[str | None, ...] = (),
) -> str | None:
    if not group_column or group_column == "None":
        return None
    _require_column(frame, group_column, "grouping column")
    if group_column in excluded:
        raise ChartError("The grouping column must be different from the axis columns.")
    return group_column


def _aggregate(
    frame: pd.DataFrame,
    x_column: str,
    y_column: str | None,
    group_column: str | None,
    aggregation: str,
    convert_x: bool,
) -> pd.DataFrame:
    work = pd.DataFrame(index=frame.index)
    if convert_x:
        work["x_value"] = _category_labels(frame[x_column])
    else:
        work["x_value"] = frame[x_column]
        if pd.api.types.is_datetime64_any_dtype(work["x_value"]) or pd.api.types.is_numeric_dtype(
            work["x_value"]
        ):
            work = work[work["x_value"].notna()]
    if group_column is not None:
        work["group"] = _category_labels(frame[group_column])
    keys = ["x_value"] + (["group"] if group_column is not None else [])

    if aggregation == "Count":
        out = (
            work.groupby(keys, dropna=False, observed=True)
            .size()
            .reset_index(name="value")
        )
    else:
        work["value"] = pd.to_numeric(frame[y_column], errors="coerce")
        work = work.dropna(subset=["value"])
        if work.empty:
            raise ChartError("The selected measure has no numeric values to aggregate.")
        function = _AGG_FUNCTIONS[aggregation]
        out = (
            work.groupby(keys, dropna=False, observed=True)["value"]
            .agg(function)
            .reset_index()
        )
    if out.empty:
        raise ChartError("No rows are available to plot for this configuration.")
    return out


def _limit_groups(
    out: pd.DataFrame, group_column: str | None
) -> tuple[pd.DataFrame, str | None]:
    if group_column is None or out["group"].nunique() <= MAX_BAR_GROUPS:
        return out, None
    totals = out.groupby("group")["value"].sum().sort_values(ascending=False)
    keep = totals.head(MAX_BAR_GROUPS).index.tolist()
    return out[out["group"].isin(keep)].copy(), f"Showing the top {MAX_BAR_GROUPS} groups."


def _bar_chart(
    frame: pd.DataFrame,
    x_column: str,
    y_column: str | None,
    group_column: str | None,
    aggregation: str,
) -> ChartResult:
    group = _clean_group(frame, group_column, excluded=(x_column, y_column))
    out = _aggregate(frame, x_column, y_column, group, aggregation, convert_x=True)
    out, note = _limit_groups(out, group)

    totals = out.groupby("x_value")["value"].sum().sort_values(ascending=False)
    if len(totals) > MAX_BAR_CATEGORIES:
        keep = totals.head(MAX_BAR_CATEGORIES).index.tolist()
        out = out[out["x_value"].isin(keep)].copy()
        totals = totals.loc[keep]
        extra = f"Showing the top {MAX_BAR_CATEGORIES} categories."
        note = f"{note} {extra}".strip() if note else extra
    order = totals.index.tolist()

    measure_label = "Rows" if aggregation == "Count" else f"{aggregation} of {y_column}"
    encodings: dict[str, Any] = {
        "x": alt.X("x_value:N", title=str(x_column), sort=order),
        "y": alt.Y("value:Q", title=measure_label),
        "tooltip": [
            alt.Tooltip("x_value:N", title=str(x_column)),
            alt.Tooltip("value:Q", title=measure_label),
        ],
    }
    if group is not None:
        encodings["color"] = alt.Color(
            "group:N",
            title=str(group),
            scale=alt.Scale(range=PALETTE),
        )
        encodings["tooltip"].append(alt.Tooltip("group:N", title=str(group)))
    else:
        encodings["color"] = alt.value(ACCENT)

    chart = alt.Chart(out).mark_bar(cornerRadiusEnd=4).encode(**encodings)
    return ChartResult(chart=_style_chart(chart, 380), note=note, rows_used=len(out))


def _line_chart(
    frame: pd.DataFrame,
    x_column: str,
    y_column: str | None,
    group_column: str | None,
    aggregation: str,
) -> ChartResult:
    group = _clean_group(frame, group_column, excluded=(x_column, y_column))
    x_series = frame[x_column]
    is_temporal = pd.api.types.is_datetime64_any_dtype(x_series)
    is_numeric = x_column in numeric_columns(frame) or pd.api.types.is_numeric_dtype(
        x_series
    )
    convert_x = not (is_temporal or is_numeric)
    out = _aggregate(frame, x_column, y_column, group, aggregation, convert_x=convert_x)
    out = out.sort_values(["x_value"], kind="mergesort").reset_index(drop=True)

    note: str | None = None
    if len(out) > MAX_LINE_POINTS:
        out = out.head(MAX_LINE_POINTS).copy()
        note = f"Showing the first {MAX_LINE_POINTS} grouped points."

    x_type = "T" if is_temporal else ("Q" if is_numeric else "N")
    measure_label = "Rows" if aggregation == "Count" else f"{aggregation} of {y_column}"
    x_encoding: dict[str, Any] = {"title": str(x_column)}
    if x_type == "N":
        x_encoding["sort"] = out["x_value"].drop_duplicates().tolist()
    encodings: dict[str, Any] = {
        "x": alt.X(f"x_value:{x_type}", **x_encoding),
        "y": alt.Y("value:Q", title=measure_label),
        "tooltip": [
            alt.Tooltip(f"x_value:{x_type}", title=str(x_column)),
            alt.Tooltip("value:Q", title=measure_label),
        ],
    }
    if group is not None:
        encodings["color"] = alt.Color(
            "group:N",
            title=str(group),
            scale=alt.Scale(range=PALETTE),
        )
        encodings["tooltip"].append(alt.Tooltip("group:N", title=str(group)))
    else:
        encodings["color"] = alt.value(ACCENT)

    chart = alt.Chart(out).mark_line(
        point=len(out) <= 60,
        strokeWidth=2.2,
        interpolate="monotone",
    ).encode(**encodings)
    return ChartResult(chart=_style_chart(chart, 380), note=note, rows_used=len(out))


def _scatter_chart(
    frame: pd.DataFrame,
    x_column: str,
    y_column: str,
    group_column: str | None,
) -> ChartResult:
    if x_column == y_column:
        raise ChartError("Select two different numeric columns for the scatter plot.")
    group = _clean_group(frame, group_column, excluded=(x_column, y_column))
    work = pd.DataFrame(
        {
            "x_value": pd.to_numeric(frame[x_column], errors="coerce"),
            "y_value": pd.to_numeric(frame[y_column], errors="coerce"),
        }
    )
    if group is not None:
        work["group"] = _category_labels(frame[group])
    work = work.dropna(subset=["x_value", "y_value"])
    if work.empty:
        raise ChartError("No rows with numeric values are available for the scatter plot.")

    note: str | None = None
    total = len(work)
    if total > MAX_SCATTER_ROWS:
        work = work.sample(n=MAX_SCATTER_ROWS, random_state=42)
        note = f"Showing a random sample of {MAX_SCATTER_ROWS:,} of {total:,} rows."

    encodings: dict[str, Any] = {
        "x": alt.X("x_value:Q", title=str(x_column)),
        "y": alt.Y("y_value:Q", title=str(y_column)),
        "tooltip": [
            alt.Tooltip("x_value:Q", title=str(x_column)),
            alt.Tooltip("y_value:Q", title=str(y_column)),
        ],
    }
    if group is not None:
        encodings["color"] = alt.Color(
            "group:N",
            title=str(group),
            scale=alt.Scale(range=PALETTE),
        )
        encodings["tooltip"].append(alt.Tooltip("group:N", title=str(group)))
    else:
        encodings["color"] = alt.value(ACCENT)

    chart = alt.Chart(work).mark_circle(size=55, opacity=0.65).encode(**encodings)
    return ChartResult(chart=_style_chart(chart, 400), note=note, rows_used=len(work))


def _histogram_chart(
    frame: pd.DataFrame,
    x_column: str,
    group_column: str | None,
) -> ChartResult:
    _require_numeric(frame, x_column, "X-axis")
    group = _clean_group(frame, group_column, excluded=(x_column,))
    work = pd.DataFrame({"x_value": pd.to_numeric(frame[x_column], errors="coerce")})
    if group is not None:
        work["group"] = _category_labels(frame[group])
    work = work.dropna(subset=["x_value"])
    if work.empty:
        raise ChartError("The selected column has no numeric values to plot.")

    encodings: dict[str, Any] = {
        "x": alt.X("x_value:Q", bin=alt.Bin(maxbins=20), title=str(x_column)),
        "y": alt.Y("count():Q", title="Rows", axis=alt.Axis(tickMinStep=1, format=".0f")),
        "tooltip": [alt.Tooltip("count():Q", title="Rows")],
    }
    if group is not None:
        encodings["color"] = alt.Color(
            "group:N",
            title=str(group),
            scale=alt.Scale(range=PALETTE),
        )
    else:
        encodings["color"] = alt.value(ACCENT)

    chart = alt.Chart(work).mark_bar(opacity=0.85, cornerRadiusEnd=3).encode(**encodings)
    return ChartResult(
        chart=_style_chart(chart, 380),
        note="Histogram uses up to 20 bins.",
        rows_used=len(work),
    )


def _heatmap_chart(frame: pd.DataFrame) -> ChartResult:
    numeric = numeric_columns(frame)
    if len(numeric) < 2:
        raise ChartError(
            "At least two numeric columns are needed for a correlation heatmap."
        )
    note: str | None = None
    selected = numeric[:MAX_HEATMAP_COLUMNS]
    if len(numeric) > MAX_HEATMAP_COLUMNS:
        note = f"Using the first {MAX_HEATMAP_COLUMNS} numeric columns."
    correlation = frame[selected].apply(pd.to_numeric, errors="coerce").corr(
        numeric_only=True
    )
    long = (
        correlation.round(3)
        .reset_index(names="column_a")
        .melt(id_vars="column_a", var_name="column_b", value_name="correlation")
    )
    long = long.dropna(subset=["correlation"])
    if long.empty:
        raise ChartError("No numeric pairs are available for a correlation heatmap.")

    base = (
        alt.Chart(long)
        .mark_rect()
        .encode(
            x=alt.X("column_a:N", title="", sort=selected),
            y=alt.Y("column_b:N", title="", sort=selected),
            color=alt.Color(
                "correlation:Q",
                title="Correlation",
                scale=alt.Scale(scheme="redblue", domain=[-1, 1], reverse=True),
            ),
            tooltip=[
                alt.Tooltip("column_a:N", title="Column"),
                alt.Tooltip("column_b:N", title="Compared with"),
                alt.Tooltip("correlation:Q", title="Correlation", format=".2f"),
            ],
        )
    )
    chart: Any = base
    if len(selected) <= 8:
        text = (
            alt.Chart(long)
            .mark_text(fontSize=10)
            .encode(
                x=alt.X("column_a:N", title="", sort=selected),
                y=alt.Y("column_b:N", title="", sort=selected),
                text=alt.Text("correlation:Q", format=".2f"),
                color=alt.condition(
                    "abs(datum.correlation) > 0.65",
                    alt.value("#FFFFFF"),
                    alt.value("#111827"),
                ),
            )
        )
        chart = base + text

    height = max(320, min(520, 36 * len(selected) + 120))
    styled = (
        _style_chart(chart, height)
        .configure_axisX(labelAngle=-35, labelLimit=180)
        .configure_axisY(labelLimit=180)
    )
    return ChartResult(chart=styled, note=note, rows_used=len(long))


def _category_distribution(
    frame: pd.DataFrame,
    x_column: str,
    group_column: str | None,
) -> ChartResult:
    _require_column(frame, x_column, "category column")
    group = _clean_group(frame, group_column, excluded=(x_column,))
    work = pd.DataFrame({"category": _category_labels(frame[x_column])})
    if group is not None:
        work["group"] = _category_labels(frame[group])
    keys = ["category"] + (["group"] if group is not None else [])
    out = work.groupby(keys, dropna=False, observed=True).size().reset_index(name="count")
    if out.empty:
        raise ChartError("No categories are available to plot.")

    note: str | None = None
    if group is not None and out["group"].nunique() > MAX_DISTRIBUTION_GROUPS:
        totals = out.groupby("group")["count"].sum().sort_values(ascending=False)
        keep = totals.head(MAX_DISTRIBUTION_GROUPS).index.tolist()
        out = out[out["group"].isin(keep)].copy()
        note = f"Showing the top {MAX_DISTRIBUTION_GROUPS} groups."

    totals = out.groupby("category")["count"].sum().sort_values(ascending=False)
    if len(totals) > MAX_DISTRIBUTION_CATEGORIES:
        keep = totals.head(MAX_DISTRIBUTION_CATEGORIES).index.tolist()
        out = out[out["category"].isin(keep)].copy()
        totals = totals.loc[keep]
        extra = f"Showing the top {MAX_DISTRIBUTION_CATEGORIES} categories."
        note = f"{note} {extra}".strip() if note else extra
    order = totals.index.tolist()

    encodings: dict[str, Any] = {
        "y": alt.Y("category:N", title=str(x_column), sort=order),
        "x": alt.X("count:Q", title="Rows", axis=alt.Axis(tickMinStep=1, format=".0f")),
        "tooltip": [
            alt.Tooltip("category:N", title=str(x_column)),
            alt.Tooltip("count:Q", title="Rows"),
        ],
    }
    if group is not None:
        encodings["color"] = alt.Color(
            "group:N",
            title=str(group),
            scale=alt.Scale(range=PALETTE),
        )
        encodings["tooltip"].append(alt.Tooltip("group:N", title=str(group)))
    else:
        encodings["color"] = alt.value(ACCENT)

    height = max(260, min(520, 28 * len(order) + 80))
    chart = alt.Chart(out).mark_bar(cornerRadiusEnd=4).encode(**encodings)
    return ChartResult(chart=_style_chart(chart, height), note=note, rows_used=len(out))


def build_chart(
    frame: pd.DataFrame,
    chart_type: str,
    x_column: str | None = None,
    y_column: str | None = None,
    group_column: str | None = None,
    aggregation: str = "Sum",
) -> ChartResult:
    """Validate the configuration and build an Altair chart."""
    if chart_type not in CHART_TYPES:
        raise ChartError("Choose a supported chart type.")
    if aggregation not in AGGREGATIONS:
        raise ChartError("Choose a supported aggregation method.")

    if chart_type == "Correlation heatmap":
        return _heatmap_chart(frame)

    if chart_type in ("Scatter plot", "Histogram"):
        x_col = x_column or ""
        _require_column(frame, x_col, "X-axis" if chart_type == "Scatter plot" else "column")
        if chart_type == "Scatter plot":
            y_col = y_column or ""
            _require_numeric(frame, x_col, "X-axis")
            _require_numeric(frame, y_col, "Y-axis")
            return _scatter_chart(frame, x_col, y_col, group_column)
        return _histogram_chart(frame, x_col, group_column)

    if chart_type == "Category distribution":
        return _category_distribution(frame, x_column or "", group_column)

    x_col = x_column or ""
    _require_column(frame, x_col, "X-axis")
    if aggregation != "Count":
        y_col = y_column or ""
        if not y_col:
            raise ChartError("Select a numeric column for the Y-axis.")
        _require_numeric(frame, y_col, "Y-axis")
    else:
        y_col = None

    if chart_type == "Bar chart":
        return _bar_chart(frame, x_col, y_col, group_column, aggregation)
    return _line_chart(frame, x_col, y_col, group_column, aggregation)


def missing_values_chart(frame: pd.DataFrame) -> Any | None:
    """Return a small chart of missing values by column, or None if complete."""
    counts = frame.isna().sum()
    counts = counts[counts > 0].sort_values(ascending=False)
    if counts.empty:
        return None
    data = pd.DataFrame(
        {
            "column_label": [str(name) for name in counts.index[:12]],
            "missing": [int(value) for value in counts.values[:12]],
        }
    )
    order = data["column_label"].tolist()
    height = max(180, min(340, 26 * len(order) + 70))
    chart = (
        alt.Chart(data)
        .mark_bar(cornerRadiusEnd=4, color=ACCENT, size=28)
        .encode(
            y=alt.Y("column_label:N", title="", sort=order),
            x=alt.X("missing:Q", title="Missing values", axis=alt.Axis(tickMinStep=1, format=".0f")),
            tooltip=[
                alt.Tooltip("column_label:N", title="Column"),
                alt.Tooltip("missing:Q", title="Missing values"),
            ],
        )
    )
    return _style_chart(chart, height)
