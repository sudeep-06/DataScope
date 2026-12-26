"""Application-wide configuration constants."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

APP_TITLE = "DataScope — AI Data Analytics Workspace"
APP_VERSION = "2.0.0"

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
MAX_MAX_TOKENS = 8192

MAX_HISTORY_EXCHANGES = 4
MAX_HISTORY_ITEM_CHARS = 700

SUPPORTED_EXTENSIONS = (".csv", ".xlsx")
UPLOAD_TYPES = ["csv", "xlsx"]

NAV_ITEMS = [
    "Dashboard",
    "Dataset overview",
    "Data prep",
    "Visualization",
    "AI analyst",
    "Workspaces",
    "Settings",
    "About",
]

WORKSPACES_DIR = Path(
    os.getenv("DATASCOPE_WORKSPACES_DIR", str(Path.home() / ".datascope" / "workspaces"))
)

DEMO_DATA_DIR = Path(__file__).resolve().parent.parent / "demo_data"


@dataclass(frozen=True)
class ProviderSpec:
    id: str
    label: str
    env_var: str
    key_format: str
    key_prefix_hint: str
    docs_url: str
    default_model: str
    models: tuple[tuple[str, str], ...]  # (model_id, tier_label)
    supports_base_url: bool = False
    default_base_url: str = ""
    fallback_model: str | None = None


PROVIDER_SPECS: dict[str, ProviderSpec] = {
    "openrouter": ProviderSpec(
        id="openrouter",
        label="OpenRouter",
        env_var="OPENROUTER_API_KEY",
        key_format="sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Starts with sk-or-",
        docs_url="https://openrouter.ai/keys",
        default_model="openrouter/free",
        models=(
            ("openrouter/free", "Free router (auto)"),
            ("google/gemini-2.0-flash-exp:free", "Free · Gemini 2.0 Flash"),
            ("meta-llama/llama-3.3-70b-instruct:free", "Free · Llama 3.3 70B"),
            ("openai/gpt-4o-mini", "Standard · GPT-4o mini"),
            ("anthropic/claude-3.5-sonnet", "Premium · Claude 3.5 Sonnet"),
            ("openai/gpt-4o", "Premium · GPT-4o"),
        ),
        fallback_model="openrouter/free",
    ),
    "openai": ProviderSpec(
        id="openai",
        label="OpenAI",
        env_var="OPENAI_API_KEY",
        key_format="sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Starts with sk- or sk-proj-",
        docs_url="https://platform.openai.com/api-keys",
        default_model="gpt-4o-mini",
        models=(
            ("gpt-4o-mini", "Standard · GPT-4o mini"),
            ("gpt-4.1-mini", "Standard · GPT-4.1 mini"),
            ("gpt-4o", "Premium · GPT-4o"),
            ("gpt-4.1", "Premium · GPT-4.1"),
        ),
        fallback_model="gpt-4o-mini",
    ),
    "anthropic": ProviderSpec(
        id="anthropic",
        label="Anthropic (Claude)",
        env_var="ANTHROPIC_API_KEY",
        key_format="sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Starts with sk-ant-",
        docs_url="https://console.anthropic.com/settings/keys",
        default_model="claude-3-5-haiku-latest",
        models=(
            ("claude-3-5-haiku-latest", "Standard · Claude 3.5 Haiku"),
            ("claude-3-7-sonnet-latest", "Premium · Claude 3.7 Sonnet"),
            ("claude-sonnet-4-20250514", "Premium · Claude Sonnet 4"),
        ),
        fallback_model="claude-3-5-haiku-latest",
    ),
    "google": ProviderSpec(
        id="google",
        label="Google (Gemini)",
        env_var="GOOGLE_API_KEY",
        key_format="AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Starts with AIza",
        docs_url="https://aistudio.google.com/apikey",
        default_model="gemini-2.0-flash",
        models=(
            ("gemini-2.0-flash", "Free/Fast · Gemini 2.0 Flash"),
            ("gemini-2.5-flash", "Standard · Gemini 2.5 Flash"),
            ("gemini-2.5-pro", "Premium · Gemini 2.5 Pro"),
        ),
        fallback_model="gemini-2.0-flash",
    ),
    "xai": ProviderSpec(
        id="xai",
        label="xAI (Grok)",
        env_var="XAI_API_KEY",
        key_format="xai-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Starts with xai-",
        docs_url="https://console.x.ai/",
        default_model="grok-3-mini",
        models=(
            ("grok-3-mini", "Standard · Grok 3 Mini"),
            ("grok-3", "Premium · Grok 3"),
        ),
        fallback_model="grok-3-mini",
    ),
    "groq": ProviderSpec(
        id="groq",
        label="Groq",
        env_var="GROQ_API_KEY",
        key_format="gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Starts with gsk_",
        docs_url="https://console.groq.com/keys",
        default_model="llama-3.3-70b-versatile",
        models=(
            ("llama-3.1-8b-instant", "Fast · Llama 3.1 8B"),
            ("llama-3.3-70b-versatile", "Standard · Llama 3.3 70B"),
        ),
        fallback_model="llama-3.1-8b-instant",
    ),
    "deepseek": ProviderSpec(
        id="deepseek",
        label="DeepSeek",
        env_var="DEEPSEEK_API_KEY",
        key_format="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Starts with sk-",
        docs_url="https://platform.deepseek.com/api_keys",
        default_model="deepseek-chat",
        models=(
            ("deepseek-chat", "Standard · DeepSeek Chat"),
            ("deepseek-reasoner", "Premium · DeepSeek Reasoner"),
        ),
        fallback_model="deepseek-chat",
    ),
    "mistral": ProviderSpec(
        id="mistral",
        label="Mistral",
        env_var="MISTRAL_API_KEY",
        key_format="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        key_prefix_hint="Alphanumeric token from Mistral Console",
        docs_url="https://console.mistral.ai/api-keys/",
        default_model="mistral-small-latest",
        models=(
            ("mistral-small-latest", "Standard · Mistral Small"),
            ("mistral-large-latest", "Premium · Mistral Large"),
        ),
        fallback_model="mistral-small-latest",
    ),
    "custom": ProviderSpec(
        id="custom",
        label="OpenLLM / Custom (OpenAI-Compatible)",
        env_var="OPENAI_COMPAT_API_KEY",
        key_format="sk-xxxx (or 'ollama' / local token)",
        key_prefix_hint="Any bearer token for your OpenAI-compatible endpoint",
        docs_url="https://github.com/ollama/ollama",
        default_model="llama3.2",
        models=(
            ("llama3.2", "Local · Llama 3.2"),
            ("qwen2.5:7b", "Local · Qwen 2.5 7B"),
            ("mistral", "Local · Mistral"),
        ),
        supports_base_url=True,
        default_base_url="http://localhost:11434/v1",
        fallback_model=None,
    ),
}

COLOR_SCHEMES: dict[str, list[str]] = {
    "Electric Green": [
        "#00C853",
        "#009624",
        "#00E676",
        "#0EA5E9",
        "#14B8A6",
        "#F59E0B",
        "#6366F1",
        "#EF4444",
    ],
    "Sheets Emerald": [
        "#0F9D58",
        "#34A853",
        "#4285F4",
        "#FBBC04",
        "#EA4335",
        "#00ACC1",
        "#AB47BC",
        "#FF7043",
    ],
    "Ocean Blue": [
        "#0284C7",
        "#0369A1",
        "#0EA5E9",
        "#14B8A6",
        "#6366F1",
        "#38BDF8",
        "#0F766E",
        "#1D4ED8",
    ],
    "Executive Slate": [
        "#0F172A",
        "#334155",
        "#00C853",
        "#0284C7",
        "#64748B",
        "#94A3B8",
        "#059669",
        "#475569",
    ],
    "Vibrant Sunset": [
        "#F97316",
        "#EF4444",
        "#EC4899",
        "#8B5CF6",
        "#F59E0B",
        "#06B6D4",
        "#10B981",
        "#3B82F6",
    ],
}

HEATMAP_SCHEMES: dict[str, str] = {
    "Electric Green": "greens",
    "Red-Blue Diverging": "redblue",
    "Viridis": "viridis",
    "Plasma": "plasma",
    "Teal-Blue": "tealblues",
}


def get_max_tokens(override: int | None = None) -> int:
    """Return a bounded completion-token limit for the selected LLM model."""
    if override is not None:
        return max(MIN_MAX_TOKENS, min(MAX_MAX_TOKENS, int(override)))
    raw = os.getenv("DATASCOPE_MAX_TOKENS", "").strip()
    if not raw:
        return DEFAULT_MAX_TOKENS
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_MAX_TOKENS
    return max(MIN_MAX_TOKENS, min(MAX_MAX_TOKENS, value))
