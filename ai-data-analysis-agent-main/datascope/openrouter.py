"""OpenRouter provider integration for Agno."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from .config import PROVIDER_NAME, ROUTER_MODEL, get_max_tokens

MISSING_KEY_MESSAGE = (
    "OpenRouter API key is not configured. Add OPENROUTER_API_KEY to "
    "Streamlit secrets (or set it as an environment variable or in a local "
    ".env file), then reload the page."
)

_KEY_PATTERN = re.compile(r"\bsk-or-[A-Za-z0-9_\-]+\b")
_BEARER_PATTERN = re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._\-]+")


class ProviderConfigurationError(RuntimeError):
    """The OpenRouter provider is not configured correctly."""


@dataclass(frozen=True)
class ProviderStatus:
    provider: str
    router: str
    key_configured: bool
    key_source: str | None
    max_tokens: int


def _read_streamlit_secret() -> str:
    try:
        import streamlit as st

        value = st.secrets.get("OPENROUTER_API_KEY", "")
    except Exception:
        return ""
    return str(value or "").strip()


def _read_dotenv_value() -> str:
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
        if key.strip() != "OPENROUTER_API_KEY":
            continue
        value = value.strip().strip('"').strip("'")
        return value
    return ""


def resolve_api_key() -> tuple[str, str | None]:
    """Return the API key and its source label without ever exposing the key."""
    secret = _read_streamlit_secret()
    if secret:
        return secret, "Streamlit secrets"
    env_value = os.getenv("OPENROUTER_API_KEY", "").strip()
    if env_value:
        return env_value, "Environment variable"
    dotenv_value = _read_dotenv_value()
    if dotenv_value:
        return dotenv_value, ".env file"
    return "", None


def get_api_key() -> str:
    key, _ = resolve_api_key()
    return key


def provider_status() -> ProviderStatus:
    key, source = resolve_api_key()
    return ProviderStatus(
        provider=PROVIDER_NAME,
        router=ROUTER_MODEL,
        key_configured=bool(key),
        key_source=source,
        max_tokens=get_max_tokens(),
    )


def redact_secrets(text: str, api_key: str = "") -> str:
    """Remove anything that looks like an API key from a text value."""
    value = str(text or "")
    if api_key:
        value = value.replace(api_key, "[redacted]")
    value = _KEY_PATTERN.sub("[redacted]", value)
    value = _BEARER_PATTERN.sub(r"\1[redacted]", value)
    return value


def sanitize_message(text: str, api_key: str = "", limit: int = 500) -> str:
    value = redact_secrets(text, api_key)
    return value if len(value) <= limit else value[:limit] + "…"


def build_openrouter_model(api_key: str | None = None):
    """Create Agno's official OpenRouter model object."""
    key = (api_key if api_key is not None else get_api_key()).strip()
    if not key:
        raise ProviderConfigurationError(MISSING_KEY_MESSAGE)
    try:
        from agno.models.openrouter import OpenRouter
    except ImportError as error:
        raise ProviderConfigurationError(
            "The Agno OpenRouter integration is not installed. "
            "Install the packages in requirements.txt and reload the app."
        ) from error

    return OpenRouter(
        id=ROUTER_MODEL,
        api_key=key,
        max_tokens=get_max_tokens(),
        temperature=0.2,
        timeout=90.0,
        retries=1,
        delay_between_retries=1,
    )


def describe_provider_error(error: Exception, api_key: str = "") -> str:
    """Map provider exceptions to safe, actionable messages."""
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
            "OpenRouter rejected the API key. Check OPENROUTER_API_KEY in "
            "Streamlit secrets or your local environment, then try again."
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
            "OpenRouter could not complete the request because the account has "
            "insufficient credits or quota. DataScope uses only the free model "
            "router (openrouter/free) and does not fall back to paid models. "
            "Check your OpenRouter account limits and try again."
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
            "OpenRouter free-model rate limit reached. Wait a short time and try "
            "again. Free-model limits reset over time."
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
            "The conversation is too long for the selected free model. Clear the "
            "conversation or ask a shorter, more specific question."
        )

    if any(
        marker in lowered
        for marker in ("timeout", "timed out", "deadline exceeded")
    ):
        return (
            "The request to OpenRouter timed out. Try again, or ask a shorter, "
            "more specific question."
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
        return (
            "Could not reach OpenRouter. Check the network connection and try again."
        )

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
            "No free model is available for this request right now. Free-model "
            "availability changes often. Try again in a moment, or ask a shorter "
            "question."
        )

    if status:
        return (
            f"OpenRouter could not complete the request (HTTP {status}). "
            "Try again later."
        )

    return (
        "The analysis request failed before a response was returned. "
        "Check the connection and try again."
    )
