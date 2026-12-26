"""Session persistence and workspace save/load utilities.

Never stores API keys or credentials inside workspace files.
"""

from __future__ import annotations

import io
import json
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from .config import WORKSPACES_DIR

WORKSPACE_FORMAT_VERSION = 1
_SAFE_ID = re.compile(r"^[a-zA-Z0-9_\-]{1,64}$")


class WorkspaceError(ValueError):
    """A user-facing error while saving or loading a workspace."""


@dataclass(frozen=True)
class WorkspaceMeta:
    id: str
    name: str
    description: str
    created_at: str
    updated_at: str
    dataset_count: int
    message_count: int
    dataset_names: tuple[str, ...]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def serialize_workspace(
    name: str,
    description: str,
    datasets: dict[str, dict[str, Any]],
    active_tag: str | None,
    history: list[dict[str, Any]],
    viz_prefs: dict[str, Any] | None = None,
    dark_mode: bool = False,
    workspace_id: str | None = None,
) -> bytes:
    """Serialize workspace state to portable JSON bytes (excluding secrets)."""
    clean_name = str(name or "").strip()
    if not clean_name:
        raise WorkspaceError("Workspace name is required.")

    serialized_datasets: dict[str, dict[str, Any]] = {}
    for tag, info in datasets.items():
        frame: pd.DataFrame = info["frame"]
        csv_buf = io.StringIO()
        frame.to_csv(csv_buf, index=False)
        serialized_datasets[tag] = {
            "name": str(info.get("name", f"{tag}.csv")),
            "sheet": info.get("sheet"),
            "size_bytes": int(info.get("size_bytes", len(csv_buf.getvalue().encode("utf-8")))),
            "truncated": bool(info.get("truncated", False)),
            "csv": csv_buf.getvalue(),
        }

    # Ensure no sensitive keys slip into history or prefs
    safe_history = [
        {
            k: v
            for k, v in item.items()
            if k in ("role", "content", "error", "sql_queries", "reasoning_steps", "tool_calls", "provider", "model", "timestamp")
        }
        for item in history
    ]

    now = _utc_now()
    payload = {
        "format_version": WORKSPACE_FORMAT_VERSION,
        "meta": {
            "id": workspace_id or uuid.uuid4().hex[:12],
            "name": clean_name[:100],
            "description": str(description or "").strip()[:500],
            "created_at": now,
            "updated_at": now,
            "dataset_count": len(serialized_datasets),
            "message_count": len(safe_history),
            "dataset_names": [d["name"] for d in serialized_datasets.values()],
        },
        "active_tag": active_tag,
        "datasets": serialized_datasets,
        "history": safe_history,
        "viz_prefs": dict(viz_prefs or {}),
        "dark_mode": bool(dark_mode),
    }
    return json.dumps(payload, indent=2, default=str).encode("utf-8")


def deserialize_workspace(raw_bytes: bytes) -> dict[str, Any]:
    """Parse and validate a saved workspace JSON payload."""
    try:
        payload = json.loads(raw_bytes.decode("utf-8"))
    except Exception as error:
        raise WorkspaceError("Invalid workspace file. Expected a valid DataScope JSON file.") from error

    if not isinstance(payload, dict) or "meta" not in payload or "datasets" not in payload:
        raise WorkspaceError("Workspace file is missing required metadata or datasets.")

    parsed_datasets: dict[str, dict[str, Any]] = {}
    for tag, info in dict(payload.get("datasets", {})).items():
        if not isinstance(info, dict) or "csv" not in info:
            continue
        try:
            frame = pd.read_csv(io.StringIO(info["csv"]))
        except Exception as error:
            raise WorkspaceError(f"Could not restore dataset '{tag}'.") from error
        parsed_datasets[str(tag)] = {
            "name": str(info.get("name", f"{tag}.csv")),
            "sheet": info.get("sheet"),
            "size_bytes": int(info.get("size_bytes", 0)),
            "truncated": bool(info.get("truncated", False)),
            "frame": frame,
        }

    return {
        "meta": payload["meta"],
        "active_tag": payload.get("active_tag"),
        "datasets": parsed_datasets,
        "history": list(payload.get("history", [])),
        "viz_prefs": dict(payload.get("viz_prefs", {})),
        "dark_mode": bool(payload.get("dark_mode", False)),
    }


def _ensure_dir(directory: Path | None = None) -> Path:
    target = directory or WORKSPACES_DIR
    target.mkdir(parents=True, exist_ok=True)
    return target


def save_workspace_local(
    payload_bytes: bytes,
    workspace_id: str,
    directory: Path | None = None,
) -> Path:
    if not _SAFE_ID.match(workspace_id):
        raise WorkspaceError("Invalid workspace identifier.")
    target_dir = _ensure_dir(directory)
    path = target_dir / f"{workspace_id}.datascope.json"
    path.write_bytes(payload_bytes)
    return path


def list_local_workspaces(directory: Path | None = None) -> list[WorkspaceMeta]:
    target_dir = directory or WORKSPACES_DIR
    if not target_dir.is_dir():
        return []
    items: list[WorkspaceMeta] = []
    for path in sorted(target_dir.glob("*.datascope.json"), reverse=True):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            meta = data.get("meta", {})
            items.append(
                WorkspaceMeta(
                    id=str(meta.get("id", path.stem.replace(".datascope", ""))),
                    name=str(meta.get("name", "Untitled")),
                    description=str(meta.get("description", "")),
                    created_at=str(meta.get("created_at", "")),
                    updated_at=str(meta.get("updated_at", "")),
                    dataset_count=int(meta.get("dataset_count", 0)),
                    message_count=int(meta.get("message_count", 0)),
                    dataset_names=tuple(meta.get("dataset_names", [])),
                )
            )
        except Exception:
            continue
    return items


def load_workspace_local(workspace_id: str, directory: Path | None = None) -> dict[str, Any]:
    if not _SAFE_ID.match(workspace_id):
        raise WorkspaceError("Invalid workspace identifier.")
    target_dir = directory or WORKSPACES_DIR
    path = target_dir / f"{workspace_id}.datascope.json"
    if not path.is_file():
        raise WorkspaceError("Saved workspace not found.")
    return deserialize_workspace(path.read_bytes())


def delete_workspace_local(workspace_id: str, directory: Path | None = None) -> bool:
    if not _SAFE_ID.match(workspace_id):
        return False
    target_dir = directory or WORKSPACES_DIR
    path = target_dir / f"{workspace_id}.datascope.json"
    if path.is_file():
        path.unlink()
        return True
    return False
