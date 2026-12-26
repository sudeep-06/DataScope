"""Universal LLM provider integration for Agno (OpenRouter, OpenAI, Anthropic, Google, xAI/Grok, Groq, DeepSeek, Mistral, OpenLLM/Custom)."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import (
    PROVIDER_NAME,
    PROVIDER_SPECS,
    ROUTER_MODEL,
    ProviderSpec,
    get_max_tokens,
)

# Neutral message safe to show outside Settings/About (does not ask user to paste keys in chat or random tabs).
MISSING_KEY_MESSAGE = (
    "AI Analyst is not activated yet. Configure your preferred AI provider in the Settings tab."
)

SETTINGS_MISSING_KEY_MESSAGE = (
    "No API key is configured for the selected provider. Enter your key below in Settings, "
    "or add it to Streamlit secrets / environment variables."
)

_KEY_PATTERNS = [
    re.compile(r"\bsk-or-[A-Za-z0-9_\-]+\b"),
    re.compile(r"\bsk-ant-[A-Za-z0-9_\-]+\b"),
    re.compile(r"\bsk-proj-[A-Za-z0-9_\-]+\b"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_\-]{20,}\b"),
    re.compile(r"\bxai-[A-Za-z0-9_\-]{16,}\b"),
    re.compile(r"\bgsk_[A-Za-z0-9_\-]{16,}\b"),
]
_BEARER_PATTERN = re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._\-]+")


class ProviderConfigurationError(RuntimeError):
    """The AI provider is not configured correctly."""


@dataclass(frozen=True)
class ProviderStatus:
    provider: str
    router: str
    key_configured: bool
    key_source: str | None
    max_tokens: int
    provider_id: str = "openrouter"
    base_url: str = ""
    fallback_model: str | None = None


def get_provider_spec(provider_id: str = "openrouter") -> ProviderSpec:
    return PROVIDER_SPECS.get(provider_id, PROVIDER_SPECS["openrouter"])


def _read_streamlit_secret(env_var: str) -> str:
    try:
        import streamlit as st

        value = st.secrets.get(env_var, "")
    except Exception:
        return ""
    return str(value or "").strip()


def _read_dotenv_value(env_var: str) -> str:
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.is_file():
        return ""
    try:
        lines = env_path.read_text(encoding="utf-8").splitlines()
    except Exception:
        return ""
    for line in lines:
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("#") or "=" not in cleaned:
            continue
        if cleaned.startswith("export "):
            cleaned = cleaned[len("export ") :].strip()
        key, _, value = cleaned.partition("=")
        if key.strip() != env_var:
            continue
        return value.strip().strip('"').strip("'")
    return ""


def _read_session_key(provider_id: str) -> str:
    try:
        import streamlit as st

        keys = st.session_state.get("_session_api_keys", {})
        if isinstance(keys, dict):
            return str(keys.get(provider_id, "") or "").strip()
    except Exception:
        return ""
    return ""


def _read_session_config() -> tuple[str, str, str, int]:
    """Return (provider_id, model_id, base_url, max_tokens) from session state or defaults."""
    provider_id = "openrouter"
    model_id = ROUTER_MODEL
    base_url = ""
    max_tokens = get_max_tokens()
    try:
        import streamlit as st

        provider_id = str(st.session_state.get("llm_provider_id", "openrouter") or "openrouter")
        if provider_id not in PROVIDER_SPECS:
            provider_id = "openrouter"
        spec = get_provider_spec(provider_id)
        model_id = str(st.session_state.get("llm_model_id", spec.default_model) or spec.default_model)
        base_url = str(st.session_state.get("llm_base_url", spec.default_base_url) or "").strip()
        raw_tokens = st.session_state.get("llm_max_tokens", None)
        if raw_tokens is not None:
            max_tokens = get_max_tokens(int(raw_tokens))
    except Exception:
        spec = get_provider_spec(provider_id)
        model_id = spec.default_model
        base_url = spec.default_base_url
    return provider_id, model_id, base_url, max_tokens


def resolve_api_key(
    provider_id: str = "openrouter",
    override_key: str | None = None,
) -> tuple[str, str | None]:
    """Return the API key and its source label without ever exposing the key."""
    if override_key is not None and override_key.strip():
        return override_key.strip(), "Provided"
    spec = get_provider_spec(provider_id)
    session_val = _read_session_key(provider_id)
    if session_val:
        return session_val, "Session Settings"
    secret = _read_streamlit_secret(spec.env_var)
    if secret:
        return secret, "Streamlit secrets"
    env_value = os.getenv(spec.env_var, "").strip()
    if env_value:
        return env_value, "Environment variable"
    dotenv_value = _read_dotenv_value(spec.env_var)
    if dotenv_value:
        return dotenv_value, ".env file"
    return "", None


def get_api_key(provider_id: str | None = None) -> str:
    if provider_id is None:
        provider_id, _, _, _ = _read_session_config()
    key, _ = resolve_api_key(provider_id)
    return key


def provider_status(provider_id: str | None = None) -> ProviderStatus:
    active_pid, model_id, base_url, max_tokens = _read_session_config()
    pid = provider_id or active_pid
    spec = get_provider_spec(pid)
    if provider_id is not None and provider_id != active_pid:
        model_id = spec.default_model
        base_url = spec.default_base_url
    key, source = resolve_api_key(pid)
    # Local OpenAI-compatible servers may work without a strict key if base_url is configured.
    key_ready = bool(key)
    return ProviderStatus(
        provider=spec.label,
        router=model_id,
        key_configured=key_ready,
        key_source=source,
        max_tokens=max_tokens,
        provider_id=pid,
        base_url=base_url,
        fallback_model=spec.fallback_model,
    )


def validate_api_key_format(provider_id: str, raw_key: str) -> tuple[bool, str | None]:
    """Validate basic formatting of a key without storing or logging it."""
    cleaned = str(raw_key or "").strip()
    if not cleaned:
        return False, "API key cannot be empty."
    if any(ch.isspace() for ch in cleaned):
        return False, "API key must not contain spaces or newlines."
    if provider_id == "openrouter" and not cleaned.startswith("sk-or-"):
        return False, "OpenRouter keys typically start with 'sk-or-'."
    if provider_id == "anthropic" and not cleaned.startswith("sk-ant-"):
        return False, "Anthropic keys typically start with 'sk-ant-'."
    if provider_id == "openai" and not cleaned.startswith("sk-"):
        return False, "OpenAI keys typically start with 'sk-' or 'sk-proj-'."
    if provider_id == "google" and not cleaned.startswith("AIza"):
        return False, "Google Gemini keys typically start with 'AIza'."
    if provider_id == "xai" and not cleaned.startswith("xai-"):
        return False, "xAI (Grok) keys typically start with 'xai-'."
    if provider_id == "groq" and not cleaned.startswith("gsk_"):
        return False, "Groq keys typically start with 'gsk_'."
    if len(cleaned) < 6:
        return False, "That key looks too short."
    return True, None


def redact_secrets(text: str, api_key: str = "") -> str:
    """Remove anything that looks like an API key from a text value."""
    value = str(text or "")
    if api_key:
        value = value.replace(api_key, "[redacted]")
    for pattern in _KEY_PATTERNS:
        value = pattern.sub("[redacted]", value)
    value = _BEARER_PATTERN.sub(r"\1[redacted]", value)
    return value


def sanitize_message(text: str, api_key: str = "", limit: int = 500) -> str:
    value = redact_secrets(text, api_key)
    return value if len(value) <= limit else value[:limit] + "…"


def build_model(
    provider_id: str | None = None,
    model_id: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    max_tokens: int | None = None,
) -> Any:
    """Instantiate the appropriate Agno model object for any supported provider."""
    sess_pid, sess_model, sess_base_url, sess_max_tokens = _read_session_config()
    pid = provider_id or sess_pid
    spec = get_provider_spec(pid)
    mid = (model_id or sess_model or spec.default_model).strip()
    burl = (base_url if base_url is not None else sess_base_url).strip()
    tokens = get_max_tokens(max_tokens if max_tokens is not None else sess_max_tokens)

    key = (api_key if api_key is not None else resolve_api_key(pid)[0]).strip()
    if not key:
        raise ProviderConfigurationError(MISSING_KEY_MESSAGE)

    common = {
        "id": mid,
        "api_key": key,
        "max_tokens": tokens,
        "temperature": 0.2,
    }

    try:
        if pid == "openrouter":
            from agno.models.openrouter import OpenRouter

            return OpenRouter(
                **common,
                timeout=90.0,
                retries=1,
                delay_between_retries=1,
            )
        if pid == "openai":
            from agno.models.openai import OpenAIChat

            return OpenAIChat(**common, timeout=90.0, retries=1)
        if pid == "anthropic":
            from agno.models.anthropic import Claude

            return Claude(
                id=mid,
                api_key=key,
                max_tokens=tokens,
                temperature=0.2,
            )
        if pid == "google":
            from agno.models.google import Gemini

            return Gemini(
                id=mid,
                api_key=key,
                temperature=0.2,
                max_output_tokens=tokens,
            )
        if pid == "xai":
            from agno.models.xai import xAI

            return xAI(id=mid, api_key=key, max_tokens=tokens, temperature=0.2)
        if pid == "groq":
            from agno.models.groq import Groq

            return Groq(id=mid, api_key=key, max_tokens=tokens, temperature=0.2)
        if pid == "deepseek":
            from agno.models.deepseek import DeepSeek

            return DeepSeek(id=mid, api_key=key, max_tokens=tokens, temperature=0.2)
        if pid == "mistral":
            from agno.models.mistral import MistralChat

            return MistralChat(id=mid, api_key=key, max_tokens=tokens, temperature=0.2)
        if pid == "custom":
            from agno.models.openai.like import OpenAILike

            endpoint = burl or spec.default_base_url
            return OpenAILike(
                id=mid,
                api_key=key,
                base_url=endpoint,
                max_tokens=tokens,
                temperature=0.2,
            )
        # Fallback to OpenRouter if unknown id
        from agno.models.openrouter import OpenRouter

        return OpenRouter(**common, timeout=90.0, retries=1, delay_between_retries=1)
    except ImportError as error:
        raise ProviderConfigurationError(
            f"The {spec.label} integration package is not installed in this environment. "
            "Try OpenRouter or OpenAI, or install the provider SDK."
        ) from error


def build_openrouter_model(api_key: str | None = None):
    """Backward-compatible helper returning Agno's OpenRouter model object."""
    return build_model(
        provider_id="openrouter",
        model_id=ROUTER_MODEL,
        api_key=api_key,
    )


def describe_provider_error(
    error: Exception,
    api_key: str = "",
    provider_label: str = PROVIDER_NAME,
) -> str:
    """Map provider exceptions to safe, actionable messages without leaking secrets."""
    if isinstance(error, ProviderConfigurationError):
        return redact_secrets(str(error), api_key)

    status = getattr(error, "status_code", None)
    raw_message = getattr(error, "message", None)
    raw = sanitize_message(raw_message or str(error), api_key=api_key, limit=600)
    lowered = raw.lower()
    name = type(error).__name__.lower()

    if (
        "authentication" in name
        or status in (401, 403)
        or any(
            marker in lowered
            for marker in (
                "invalid api key",
                "invalid_api_key",
                "unauthorized",
                "user not found",
                "no auth credentials",
                "authentication",
            )
        )
    ):
        return (
            f"{provider_label} rejected the configured credentials. "
            "Please verify your configuration in the Settings tab and try again."
        )

    if status == 402 or any(
        marker in lowered
        for marker in (
            "insufficient credits",
            "insufficient_quota",
            "credit balance",
            "not enough credits",
            "payment required",
        )
    ):
        return (
            f"{provider_label} could not complete the request due to account quota or credit limits. "
            "Switch to a free-tier model in Settings or check your provider account."
        )

    if (
        "ratelimit" in name
        or status == 429
        or any(
            marker in lowered
            for marker in ("rate limit", "rate-limit", "too many requests", "429")
        )
    ):
        return (
            f"{provider_label} rate limit reached. Wait a moment and try again, "
            "or select an alternate model in Settings."
        )

    if "contextwindow" in name or any(
        marker in lowered
        for marker in (
            "context length",
            "context window",
            "maximum context",
            "too many tokens",
            "token limit",
        )
    ):
        return (
            "The conversation is too long for the selected model. Clear the "
            "conversation or ask a shorter, more specific question."
        )

    if any(marker in lowered for marker in ("timeout", "timed out", "deadline exceeded")):
        return (
            f"The request to {provider_label} timed out. Try again or ask a shorter question."
        )

    if any(
        marker in lowered
        for marker in (
            "connection error",
            "connection reset",
            "failed to connect",
            "name or service not known",
            "temporary failure in name resolution",
        )
    ):
        return f"Could not reach {provider_label}. Check the network connection and try again."

    if status in (404, 502, 503, 504, 529) or any(
        marker in lowered
        for marker in (
            "no endpoints found",
            "model not found",
            "unavailable",
            "provider returned error",
            "no allowed providers",
            "overloaded",
        )
    ):
        return (
            f"The selected {provider_label} model is temporarily unavailable. "
            "Try again shortly or switch models in Settings."
        )

    if status:
        return f"{provider_label} could not complete the request (HTTP {status}). Try again later."

    return (
        "The analysis request failed before a response was returned. "
        "Check the connection and try again."
    )
