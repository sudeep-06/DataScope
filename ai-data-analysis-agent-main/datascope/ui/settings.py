"""Settings page: Universal AI Provider & Model Configuration (ONLY place to enter API keys)."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme
from datascope.openrouter import (
    get_provider_spec,
    provider_status,
    validate_api_key_format,
)
from datascope.ui import components


def render() -> None:
    theme.section_header(
        "Settings & AI Provider Hub",
        "Universal configuration for OpenRouter, OpenAI, Anthropic, Google Gemini, xAI Grok, Groq, DeepSeek, Mistral, and OpenLLM / custom endpoints.",
    )
    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)

    provider_ids = list(config.PROVIDER_SPECS.keys())
    current_pid = str(st.session_state.get("llm_provider_id", "openrouter"))
    if current_pid not in provider_ids:
        current_pid = "openrouter"

    with st.container(border=True):
        st.markdown("#### Select provider & model")
        selected_pid = st.selectbox(
            "AI Provider",
            provider_ids,
            index=provider_ids.index(current_pid),
            format_func=lambda pid: config.PROVIDER_SPECS[pid].label,
            key="settings_provider_select",
        )
        spec = get_provider_spec(selected_pid)
        st.session_state["llm_provider_id"] = selected_pid

        model_options = [m[0] for m in spec.models] + ["(Custom model ID)"]
        model_labels = {m[0]: f"{m[0]}  —  {m[1]}" for m in spec.models}
        model_labels["(Custom model ID)"] = "Custom model ID..."

        current_model = str(st.session_state.get("llm_model_id", spec.default_model))
        default_m_idx = model_options.index(current_model) if current_model in model_options else 0
        chosen_option = st.selectbox(
            "Model tier",
            model_options,
            index=default_m_idx,
            format_func=lambda m: model_labels.get(m, m),
            key=f"settings_model_select_{selected_pid}",
        )
        if chosen_option == "(Custom model ID)":
            chosen_model = st.text_input(
                "Custom model ID",
                value=current_model if current_model not in model_labels else spec.default_model,
                key=f"settings_custom_model_{selected_pid}",
            ).strip()
        else:
            chosen_model = chosen_option

        base_url = st.session_state.get("llm_base_url", spec.default_base_url)
        if spec.supports_base_url:
            base_url = st.text_input(
                "OpenAI-compatible Base URL",
                value=base_url or spec.default_base_url,
                key="settings_base_url",
                help="Example: http://localhost:11434/v1 (Ollama) or your vLLM / OpenLLM / LiteLLM endpoint.",
            ).strip()

        max_tokens = st.slider(
            "Max output tokens",
            min_value=config.MIN_MAX_TOKENS,
            max_value=config.MAX_MAX_TOKENS,
            value=int(st.session_state.get("llm_max_tokens", config.DEFAULT_MAX_TOKENS)),
            step=128,
            key="settings_max_tokens",
        )

        st.session_state["llm_model_id"] = chosen_model or spec.default_model
        st.session_state["llm_base_url"] = base_url
        st.session_state["llm_max_tokens"] = max_tokens

    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("#### Secure API key vault (session memory only)")
        status = provider_status(selected_pid)
        if status.key_configured:
            components.status_banner(
                "good",
                f"{spec.label} key configured",
                f"Source: {status.key_source}. Key value is hidden and never saved to disk or workspace exports.",
            )
        else:
            components.status_banner(
                "warning",
                f"{spec.label} key not set yet",
                f"Expected format: {spec.key_format}",
            )

        st.caption(
            f"**Format guide:** `{spec.key_format}` ({spec.key_prefix_hint}) · "
            f"Env var / Streamlit secret name: `{spec.env_var}`"
        )

        with st.form(f"api_key_form_{selected_pid}", clear_on_submit=True):
            raw_key = st.text_input(
                f"{spec.label} API key",
                type="password",
                placeholder=spec.key_format,
                help="Hidden input. Kept only in session memory for security — never written to workspaces or logs.",
            )
            c1, c2 = st.columns([1.4, 1.0], gap="small")
            with c1:
                save_clicked = st.form_submit_button("Save key securely", type="primary", width="stretch")
            with c2:
                clear_clicked = st.form_submit_button("Remove session key", width="stretch")

            if save_clicked:
                ok, err = validate_api_key_format(selected_pid, raw_key)
                if not ok:
                    st.error(err)
                else:
                    keys = dict(st.session_state.get("_session_api_keys", {}))
                    keys[selected_pid] = raw_key.strip()
                    st.session_state["_session_api_keys"] = keys
                    st.toast(f"Saved {spec.label} key securely in session memory!", icon="🔒")
                    st.rerun()
            if clear_clicked:
                keys = dict(st.session_state.get("_session_api_keys", {}))
                keys.pop(selected_pid, None)
                st.session_state["_session_api_keys"] = keys
                st.toast(f"Cleared {spec.label} session key.", icon="🗑️")
                st.rerun()

    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("#### Supported provider key formats")
        rows = [
            {
                "Provider": p.label,
                "Env / Secret Name": p.env_var,
                "Key Format": p.key_format,
                "Default Model": p.default_model,
            }
            for p in config.PROVIDER_SPECS.values()
        ]
        st.dataframe(rows, width="stretch", hide_index=True)
