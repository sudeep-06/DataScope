"""Application-wide configuration constants."""

from __future__ import annotations

import os

APP_TITLE = "DataScope — AI Data Analytics Workspace"

PROVIDER_NAME = "OpenRouter"
ROUTER_MODEL = "openrouter/free"
TABLE_NAME = "uploaded_data"

MAX_UPLOAD_MB = 25
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
MAX_ROWS = 200_000
PREVIEW_ROWS = 100

MAX_QUERY_ROWS = 100
MAX_RESULT_CHARS = 12_000
MAX_TOOL_CALLS = 8

DEFAULT_MAX_TOKENS = 1200
MIN_MAX_TOKENS = 256
MAX_MAX_TOKENS = 4096

MAX_HISTORY_EXCHANGES = 2
MAX_HISTORY_ITEM_CHARS = 600

SUPPORTED_EXTENSIONS = (".csv", ".xlsx")
UPLOAD_TYPES = ["csv", "xlsx"]

NAV_ITEMS = [
    "Dashboard",
    "Dataset overview",
    "Visualization",
    "AI analyst",
]


def get_max_tokens() -> int:
    """Return a bounded completion-token limit for the OpenRouter model."""
    raw = os.getenv("DATASCOPE_MAX_TOKENS", "").strip()
    if not raw:
        return DEFAULT_MAX_TOKENS
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_MAX_TOKENS
    return max(MIN_MAX_TOKENS, min(MAX_MAX_TOKENS, value))
