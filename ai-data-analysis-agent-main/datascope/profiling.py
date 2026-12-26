"""Dataset profiling, quality checks, and schema hints."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .config import MAX_ROWS, TABLE_NAME


@dataclass(frozen=True)
class OverviewMetrics:
    rows: int
    columns: int
    missing_values: int
    duplicate_rows: int
    memory_bytes: int


@dataclass(frozen=True)
class QualityCheck:
    label: str
    status: str  # "good", "warning", or "issue"
    detail: str


def format_bytes(value: int) -> str:
    size = float(max(0, value))
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(size):,} B"
            return f"{size:,.1f} {unit}"
        size /= 1024
    return f"{size:,.1f} GB"


def friendly_dtype(series: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "Boolean"
    if pd.api.types.is_numeric_dtype(series):
        return "Numeric"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "Date / time"
    return "Text"


def numeric_columns(frame: pd.DataFrame) -> list[str]:
    return [
        str(column)
        for column in frame.columns
        if pd.api.types.is_numeric_dtype(frame[column])
        and not pd.api.types.is_bool_dtype(frame[column])
    ]


def compute_overview(frame: pd.DataFrame) -> OverviewMetrics:
    rows, columns = frame.shape
    missing_values = int(frame.isna().sum().sum())
    duplicate_rows = int(frame.duplicated().sum())
    memory_bytes = int(frame.memory_usage(deep=True).sum())
    return OverviewMetrics(
        rows=int(rows),
        columns=int(columns),
        missing_values=missing_values,
        duplicate_rows=duplicate_rows,
        memory_bytes=memory_bytes,
    )


def _sample_value(series: pd.Series) -> str:
    values = series.dropna()
    if values.empty:
        return "—"
    text = str(values.iloc[0]).replace("\r", " ").replace("\n", " ").strip()
    if not text:
        return "—"
    return text[:40] + "…" if len(text) > 40 else text


def column_profile(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    total = max(1, len(frame))
    for index, column in enumerate(frame.columns):
        series = frame[column]
        missing = int(series.isna().sum())
        rows.append(
            {
                "Column": str(column),
                "Data type": friendly_dtype(series),
                "Dtype": str(series.dtype),
                "Missing": missing,
                "Missing %": round(missing * 100 / total, 1),
                "Unique values": int(series.nunique(dropna=True)),
                "Example": _sample_value(series),
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Column",
            "Data type",
            "Dtype",
            "Missing",
            "Missing %",
            "Unique values",
            "Example",
        ],
    )


def quality_checks(
    frame: pd.DataFrame,
    metrics: OverviewMetrics,
    truncated: bool = False,
) -> list[QualityCheck]:
    checks: list[QualityCheck] = []
    cells = metrics.rows * metrics.columns
    missing_pct = (metrics.missing_values * 100 / cells) if cells else 0.0

    if metrics.missing_values == 0:
        checks.append(QualityCheck("Completeness", "good", "No missing cells found."))
    elif missing_pct < 5:
        checks.append(
            QualityCheck(
                "Completeness",
                "good",
                f"{missing_pct:.1f}% of cells are missing.",
            )
        )
    elif missing_pct < 20:
        checks.append(
            QualityCheck(
                "Completeness",
                "warning",
                f"{missing_pct:.1f}% of cells are missing.",
            )
        )
    else:
        checks.append(
            QualityCheck(
                "Completeness",
                "issue",
                f"{missing_pct:.1f}% of cells are missing.",
            )
        )

    duplicate_pct = (
        metrics.duplicate_rows * 100 / metrics.rows if metrics.rows else 0.0
    )
    if metrics.duplicate_rows == 0:
        checks.append(QualityCheck("Duplicate records", "good", "No duplicate rows."))
    elif duplicate_pct <= 5:
        checks.append(
            QualityCheck(
                "Duplicate records",
                "warning",
                f"{metrics.duplicate_rows:,} duplicate rows ({duplicate_pct:.1f}%).",
            )
        )
    else:
        checks.append(
            QualityCheck(
                "Duplicate records",
                "issue",
                f"{metrics.duplicate_rows:,} duplicate rows ({duplicate_pct:.1f}%).",
            )
        )

    empty_columns = int((frame.isna().all()).sum())
    if empty_columns:
        checks.append(
            QualityCheck(
                "Empty columns",
                "warning",
                f"{empty_columns} column(s) contain only missing values.",
            )
        )
    else:
        checks.append(QualityCheck("Empty columns", "good", "Every column has values."))

    constant_columns = int((frame.nunique(dropna=True) <= 1).sum())
    if constant_columns:
        checks.append(
            QualityCheck(
                "Variation",
                "warning",
                f"{constant_columns} column(s) have a single unique value.",
            )
        )
    else:
        checks.append(
            QualityCheck("Variation", "good", "Every column has more than one value.")
        )

    if numeric_columns(frame):
        checks.append(
            QualityCheck(
                "Numeric fields",
                "good",
                "Numeric columns are available for measures and charts.",
            )
        )
    else:
        checks.append(
            QualityCheck(
                "Numeric fields",
                "warning",
                "No numeric columns found. Charts are limited to counts.",
            )
        )

    if truncated:
        checks.append(
            QualityCheck(
                "Row limit",
                "warning",
                f"Only the first {MAX_ROWS:,} rows were loaded.",
            )
        )
    else:
        checks.append(
            QualityCheck(
                "Row limit",
                "good",
                f"{metrics.rows:,} of {MAX_ROWS:,} allowed rows loaded.",
            )
        )

    return checks


def schema_hint(frame: pd.DataFrame, max_columns: int = 80) -> str:
    """Build a compact schema summary for the agent prompt."""
    total_columns = len(frame.columns)
    lines = [
        f"Table: {TABLE_NAME}",
        f"Loaded rows: {len(frame):,}",
        f"Columns ({total_columns:,}):",
    ]
    for column in list(frame.columns)[:max_columns]:
        name = str(column).replace("\r", " ").replace("\n", " ").strip()
        if len(name) > 80:
            name = name[:80] + "…"
        dtype = str(frame[column].dtype)
        lines.append(f"- {name}: {dtype}")
    if total_columns > max_columns:
        lines.append(
            f"- … and {total_columns - max_columns:,} more columns. "
            "Use describe_table to inspect them."
        )
    return "\n".join(lines)


def multi_schema_hint(
    datasets: dict[str, pd.DataFrame],
    primary_table: str = TABLE_NAME,
    max_columns: int = 50,
) -> str:
    """Build a compact multi-table schema summary for cross-dataset SQL analysis."""
    if not datasets:
        return ""
    if len(datasets) == 1:
        tbl, frame = next(iter(datasets.items()))
        text = schema_hint(frame, max_columns=max_columns)
        if tbl != TABLE_NAME:
            text = f"Primary alias: {TABLE_NAME} -> {tbl}\n" + text
        return text

    sections = [
        f"Multi-dataset workspace ({len(datasets)} tables loaded). "
        f"Primary alias `{TABLE_NAME}` points to `{primary_table}`."
    ]
    for table_name, frame in datasets.items():
        cols = list(frame.columns)[:max_columns]
        col_lines = [
            f"  - {str(c).strip()}: {frame[c].dtype}" for c in cols
        ]
        if len(frame.columns) > max_columns:
            col_lines.append(f"  - … and {len(frame.columns) - max_columns} more columns")
        sections.append(
            f"Table: {table_name} ({len(frame):,} rows, {len(frame.columns):,} cols)\n"
            + "\n".join(col_lines)
        )
    return "\n\n".join(sections)

