"""Interactive data preprocessing pipeline and transforms."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

IMPUTE_STRATEGIES = [
    "Keep as-is",
    "Drop rows with nulls",
    "Fill with mean (numeric)",
    "Fill with median (numeric)",
    "Fill with mode (most frequent)",
    "Fill with 0",
    "Fill with custom value",
]

FILTER_OPERATORS = [
    "==",
    "!=",
    ">",
    ">=",
    "<",
    "<=",
    "contains",
    "not contains",
    "is null",
    "is not null",
]

CAST_TYPES = [
    "numeric",
    "integer",
    "text",
    "datetime",
    "boolean",
]

MATH_OPERATORS = ["+", "-", "*", "/", "% of"]


@dataclass
class FilterRule:
    column: str
    operator: str
    value: str = ""


@dataclass
class ComputedColumn:
    name: str
    left_col: str
    operator: str
    right_col: str | None = None
    scalar: float | None = None


@dataclass
class PrepPipeline:
    selected_columns: list[str] = field(default_factory=list)
    renames: dict[str, str] = field(default_factory=dict)
    imputations: dict[str, tuple[str, str]] = field(default_factory=dict)  # col -> (strategy, custom_val)
    drop_duplicates: bool = False
    filters: list[FilterRule] = field(default_factory=list)
    type_casts: dict[str, str] = field(default_factory=dict)
    computed_columns: list[ComputedColumn] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "selected_columns": list(self.selected_columns),
            "renames": dict(self.renames),
            "imputations": {k: list(v) for k, v in self.imputations.items()},
            "drop_duplicates": bool(self.drop_duplicates),
            "filters": [
                {"column": f.column, "operator": f.operator, "value": f.value}
                for f in self.filters
            ],
            "type_casts": dict(self.type_casts),
            "computed_columns": [
                {
                    "name": c.name,
                    "left_col": c.left_col,
                    "operator": c.operator,
                    "right_col": c.right_col,
                    "scalar": c.scalar,
                }
                for c in self.computed_columns
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PrepPipeline":
        return cls(
            selected_columns=list(data.get("selected_columns", [])),
            renames=dict(data.get("renames", {})),
            imputations={
                k: (str(v[0]), str(v[1]) if len(v) > 1 else "")
                for k, v in dict(data.get("imputations", {})).items()
            },
            drop_duplicates=bool(data.get("drop_duplicates", False)),
            filters=[
                FilterRule(
                    column=str(f.get("column", "")),
                    operator=str(f.get("operator", "==")),
                    value=str(f.get("value", "")),
                )
                for f in data.get("filters", [])
            ],
            type_casts=dict(data.get("type_casts", {})),
            computed_columns=[
                ComputedColumn(
                    name=str(c.get("name", "")),
                    left_col=str(c.get("left_col", "")),
                    operator=str(c.get("operator", "+")),
                    right_col=c.get("right_col"),
                    scalar=c.get("scalar"),
                )
                for c in data.get("computed_columns", [])
            ],
        )


def apply_pipeline(
    frame: pd.DataFrame,
    pipeline: PrepPipeline,
) -> tuple[pd.DataFrame, list[str], list[str]]:
    """Apply preprocessing pipeline safely.

    Returns (transformed_frame, applied_steps_log, warnings_log).
    """
    df = frame.copy()
    log: list[str] = []
    warnings: list[str] = []

    # 1. Column selection
    if pipeline.selected_columns:
        valid_cols = [c for c in pipeline.selected_columns if c in df.columns]
        if not valid_cols:
            warnings.append("No valid columns selected; keeping all columns.")
        elif len(valid_cols) != len(df.columns):
            dropped = len(df.columns) - len(valid_cols)
            df = df[valid_cols].copy()
            log.append(f"Selected {len(valid_cols)} columns (hid {dropped}).")

    # 2. Drop duplicates
    if pipeline.drop_duplicates:
        before = len(df)
        df = df.drop_duplicates().reset_index(drop=True)
        removed = before - len(df)
        log.append(f"Removed {removed:,} duplicate row(s).")

    # 3. Null value imputation
    for col, (strategy, custom_val) in pipeline.imputations.items():
        if col not in df.columns or strategy == "Keep as-is":
            continue
        null_count = int(df[col].isna().sum())
        if null_count == 0:
            continue
        if strategy == "Drop rows with nulls":
            df = df.dropna(subset=[col]).reset_index(drop=True)
            log.append(f"Dropped {null_count:,} row(s) with null '{col}'.")
        elif strategy == "Fill with mean (numeric)":
            numeric = pd.to_numeric(df[col], errors="coerce")
            if numeric.notna().any():
                val = float(numeric.mean())
                df[col] = numeric.fillna(val)
                log.append(f"Imputed {null_count:,} null(s) in '{col}' with mean ({val:.2f}).")
            else:
                warnings.append(f"Column '{col}' has no numeric values for mean imputation.")
        elif strategy == "Fill with median (numeric)":
            numeric = pd.to_numeric(df[col], errors="coerce")
            if numeric.notna().any():
                val = float(numeric.median())
                df[col] = numeric.fillna(val)
                log.append(f"Imputed {null_count:,} null(s) in '{col}' with median ({val:.2f}).")
            else:
                warnings.append(f"Column '{col}' has no numeric values for median imputation.")
        elif strategy == "Fill with mode (most frequent)":
            modes = df[col].mode(dropna=True)
            if not modes.empty:
                val = modes.iloc[0]
                df[col] = df[col].fillna(val)
                log.append(f"Imputed {null_count:,} null(s) in '{col}' with mode ('{val}').")
            else:
                warnings.append(f"Column '{col}' has no non-null values for mode imputation.")
        elif strategy == "Fill with 0":
            df[col] = df[col].fillna(0)
            log.append(f"Imputed {null_count:,} null(s) in '{col}' with 0.")
        elif strategy == "Fill with custom value":
            fill_obj: Any = custom_val
            if pd.api.types.is_numeric_dtype(df[col]):
                try:
                    fill_obj = float(custom_val)
                except ValueError:
                    df[col] = df[col].astype("object")
            df[col] = df[col].fillna(fill_obj)
            log.append(f"Imputed {null_count:,} null(s) in '{col}' with '{custom_val}'.")

    # 4. Row filters
    for rule in pipeline.filters:
        col = rule.column
        op = rule.operator
        raw_val = rule.value
        if col not in df.columns:
            warnings.append(f"Filter skipped: column '{col}' not found.")
            continue
        before = len(df)
        try:
            series = df[col]
            if op == "is null":
                mask = series.isna()
            elif op == "is not null":
                mask = series.notna()
            elif op == "contains":
                mask = series.astype(str).str.contains(raw_val, case=False, na=False, regex=False)
            elif op == "not contains":
                mask = ~series.astype(str).str.contains(raw_val, case=False, na=False, regex=False)
            elif op in ("==", "!=", ">", ">=", "<", "<="):
                if pd.api.types.is_numeric_dtype(series):
                    target = float(raw_val)
                    num_series = pd.to_numeric(series, errors="coerce")
                    mask = _compare_series(num_series, op, target)
                else:
                    str_series = series.astype(str)
                    mask = _compare_series(str_series, op, raw_val)
            else:
                warnings.append(f"Unsupported filter operator '{op}'.")
                continue
            df = df[mask.fillna(False)].reset_index(drop=True)
            log.append(
                f"Filtered '{col} {op} {raw_val}'. Kept {len(df):,} of {before:,} rows."
            )
        except ValueError:
            warnings.append(f"Filter value '{raw_val}' is invalid for column '{col}'.")

    # 5. Type casting
    for col, target in pipeline.type_casts.items():
        if col not in df.columns or not target:
            continue
        try:
            if target == "numeric":
                df[col] = pd.to_numeric(df[col], errors="coerce")
            elif target == "integer":
                df[col] = pd.to_numeric(df[col], errors="coerce").round().astype("Int64")
            elif target == "text":
                df[col] = df[col].astype("string")
            elif target == "datetime":
                df[col] = pd.to_datetime(df[col], errors="coerce")
            elif target == "boolean":
                df[col] = df[col].astype("boolean")
            log.append(f"Cast '{col}' to {target}.")
        except Exception:
            warnings.append(f"Could not cast '{col}' to {target}.")

    # 6. Computed columns (feature engineering)
    for comp in pipeline.computed_columns:
        new_name = comp.name.strip()
        if not new_name:
            warnings.append("Skipped computed column with empty name.")
            continue
        if comp.left_col not in df.columns:
            warnings.append(f"Skipped '{new_name}': column '{comp.left_col}' missing.")
            continue
        left = pd.to_numeric(df[comp.left_col], errors="coerce")
        if comp.right_col and comp.right_col in df.columns:
            right = pd.to_numeric(df[comp.right_col], errors="coerce")
            rhs_label = comp.right_col
        elif comp.scalar is not None:
            right = comp.scalar
            rhs_label = str(comp.scalar)
        else:
            warnings.append(f"Skipped '{new_name}': invalid right-hand operand.")
            continue

        try:
            if comp.operator == "+":
                df[new_name] = left + right
            elif comp.operator == "-":
                df[new_name] = left - right
            elif comp.operator == "*":
                df[new_name] = left * right
            elif comp.operator == "/":
                df[new_name] = left / right.replace(0, pd.NA) if isinstance(right, pd.Series) else (left / right if right != 0 else pd.NA)
            elif comp.operator == "% of":
                denom = right.replace(0, pd.NA) if isinstance(right, pd.Series) else (right if right != 0 else pd.NA)
                df[new_name] = (left / denom) * 100.0
            log.append(f"Created column '{new_name}' = {comp.left_col} {comp.operator} {rhs_label}.")
        except Exception:
            warnings.append(f"Failed to compute '{new_name}'.")

    # 7. Renames (applied last so earlier rules reference original names)
    valid_renames = {
        old: new.strip()
        for old, new in pipeline.renames.items()
        if old in df.columns and new.strip() and new.strip() != old
    }
    if valid_renames:
        used: set[str] = set()
        safe_renames: dict[str, str] = {}
        for col in df.columns:
            target = valid_renames.get(col, col)
            if target in used:
                warnings.append(f"Rename conflict for '{target}'; keeping '{col}'.")
                safe_renames[col] = col
                used.add(col)
            else:
                safe_renames[col] = target
                used.add(target)
        df = df.rename(columns=safe_renames)
        applied_count = sum(1 for k, v in safe_renames.items() if k != v)
        if applied_count:
            log.append(f"Renamed {applied_count} column(s).")

    return df.reset_index(drop=True), log, warnings


def _compare_series(series: pd.Series, op: str, value: Any) -> pd.Series:
    if op == "==":
        return series == value
    if op == "!=":
        return series != value
    if op == ">":
        return series > value
    if op == ">=":
        return series >= value
    if op == "<":
        return series < value
    if op == "<=":
        return series <= value
    return pd.Series(True, index=series.index)
