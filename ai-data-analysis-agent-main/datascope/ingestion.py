"""Dataset ingestion for CSV and XLSX uploads."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

import pandas as pd

from .config import MAX_ROWS, MAX_UPLOAD_BYTES, MAX_UPLOAD_MB, SUPPORTED_EXTENSIONS


class DatasetError(ValueError):
    """A user-facing problem with an uploaded dataset."""


@dataclass(frozen=True)
class LoadedDataset:
    frame: pd.DataFrame
    name: str
    sheet: str | None
    size_bytes: int
    truncated: bool


def safe_filename(name: str) -> str:
    """Return only the file name, with directory parts removed."""
    cleaned = Path(str(name)).name.strip()
    return cleaned or "dataset"


def validate_upload(name: str, content: bytes) -> str:
    """Validate file type and size, and return a safe file name."""
    filename = safe_filename(name)
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise DatasetError("Unsupported file type. Upload a .csv or .xlsx file.")
    if not content:
        raise DatasetError("The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise DatasetError(
            f"The file is larger than {MAX_UPLOAD_MB} MB. "
            "Upload a smaller file or reduce the dataset first."
        )
    return filename


def list_sheets(content: bytes) -> list[str]:
    """Return the worksheet names in an XLSX workbook."""
    try:
        workbook = pd.ExcelFile(BytesIO(content), engine="openpyxl")
        try:
            names = [str(name) for name in workbook.sheet_names]
        finally:
            workbook.close()
    except Exception as error:
        raise DatasetError(
            "Could not read the XLSX workbook. Check that the file is a valid "
            "Excel .xlsx file."
        ) from error
    if not names:
        raise DatasetError("The workbook contains no worksheets.")
    return names


def _normalise_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Strip column names, fill blanks, and make all column names unique."""
    columns: list[str] = []
    used: set[str] = set()
    for index, raw in enumerate(frame.columns):
        base = str(raw).strip() or f"column_{index + 1}"
        name = base
        suffix = 2
        while name in used:
            name = f"{base}_{suffix}"
            suffix += 1
        used.add(name)
        columns.append(name)
    result = frame.copy()
    result.columns = columns
    return result


def read_dataset(
    name: str,
    content: bytes,
    sheet: str | None = None,
) -> LoadedDataset:
    """Read a CSV or XLSX upload into a normalised DataFrame."""
    filename = validate_upload(name, content)
    suffix = Path(filename).suffix.lower()
    read_limit = MAX_ROWS + 1

    if suffix == ".csv":
        try:
            frame = pd.read_csv(BytesIO(content), nrows=read_limit)
        except UnicodeDecodeError as error:
            raise DatasetError(
                "Could not decode the CSV file. Save it with UTF-8 encoding and upload it again."
            ) from error
        except Exception as error:
            raise DatasetError(
                "Could not parse the CSV file. Check that it is comma-separated "
                "and has a valid header row."
            ) from error
        selected_sheet = None
    else:
        sheets = list_sheets(content)
        selected_sheet = sheet if sheet is not None else sheets[0]
        if selected_sheet not in sheets:
            raise DatasetError("The selected worksheet does not exist in this workbook.")
        try:
            frame = pd.read_excel(
                BytesIO(content),
                sheet_name=selected_sheet,
                nrows=read_limit,
                engine="openpyxl",
            )
        except Exception as error:
            raise DatasetError(
                "Could not read the selected worksheet. Check that it contains tabular data."
            ) from error

    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise DatasetError("The selected file or worksheet contains no data.")

    truncated = len(frame) > MAX_ROWS
    if truncated:
        frame = frame.head(MAX_ROWS).copy()

    frame = _normalise_columns(frame)
    frame = frame.reset_index(drop=True)
    return LoadedDataset(
        frame=frame,
        name=filename,
        sheet=selected_sheet,
        size_bytes=len(content),
        truncated=truncated,
    )
