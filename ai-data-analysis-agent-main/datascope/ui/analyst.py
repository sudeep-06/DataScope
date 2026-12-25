"""AI analyst chat workspace."""

from __future__ import annotations

import streamlit as st

from datascope import theme
from datascope.agent import AnalysisError, run_analysis
from datascope.ingestion import LoadedDataset
from datascope.openrouter import MISSING_KEY_MESSAGE, provider_status
from datascope.theme import badge
from datascope.ui import components, state

SUGGESTED_QUESTIONS = [
    "What are the most important trends in this dataset?",
    "Which categories have the highest values?",
    "Identify missing-data patterns.",
    "Find unusual observations.",
    "Compare the top-performing categories.",
    "Summarize the dataset with meaningful statistics.",
]


def _render_message(item: dict) -> None:
    role = "user" if item.get("role") == "user" else "assistant"
    avatar = "👤" if role == "user" else "📊"
    with st.chat_message(role, avatar=avatar):
        content = str(item.get("content", ""))
        if item.get("error"):
            st.error(content)
        else:
            st.markdown(content)


def render(dataset: LoadedDataset) -> None:
    status = provider_status()
    history = st.session_state.setdefault("history", [])

    header_columns = st.columns([4, 1])
    with header_columns[0]:
        theme.section_header(
            "AI analyst",
            "Ask questions about your dataset. The agent inspects the schema and runs read-only DuckDB SQL.",
        )
    with header_columns[1]:
        st.button(
            "Clear conversation",
            key="clear_conversation_button",
            on_click=state.clear_conversation,
            disabled=not bool(history),
            width="stretch",
        )

    components.dataset_strip(dataset)

    info_html = (
        '<div class="ds-chip-row">'
        + badge("OpenRouter", "accent")
        + badge(status.router, "neutral")
        + badge(f"Max {status.max_tokens:,} tokens", "neutral")
        + "</div>"
    )
    st.markdown(info_html, unsafe_allow_html=True)
    theme.small_note(
        "Questions and the query results needed for each answer are sent to "
        "OpenRouter free models. The agent treats dataset contents as untrusted data."
    )

    if not status.key_configured:
        st.warning(MISSING_KEY_MESSAGE)

    suggestion: str | None = None
    if not history:
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        theme.section_header(
            "Suggested questions",
            "Choose a starting point or write your own question below.",
        )
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        grid = st.columns(2, gap="medium")
        for index, question in enumerate(SUGGESTED_QUESTIONS):
            with grid[index % 2]:
                if st.button(
                    question,
                    key=f"suggest_{index}",
                    width="stretch",
                    disabled=not status.key_configured,
                ):
                    suggestion = question

    for item in history:
        _render_message(item)

    typed = st.chat_input(
        "Ask a question about your dataset",
        key="analyst_chat_input",
        disabled=not status.key_configured,
    )
    question = (suggestion or typed or "").strip()
    if not question:
        return
    history.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="👤"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="📊"):
        with st.spinner("Inspecting the dataset and running read-only analysis..."):
            error_message: str | None = None
            try:
                answer = run_analysis(
                    question,
                    st.session_state.database.path,
                    st.session_state.get("schema_hint", ""),
                    history=history,
                )
            except AnalysisError as error:
                error_message = error.message
            except Exception:
                error_message = (
                    "The analysis failed before a response was returned. "
                    "Check the connection and try again."
                )
            if error_message is not None:
                history.append(
                    {"role": "assistant", "content": error_message, "error": True}
                )
                st.error(error_message)
            else:
                history.append({"role": "assistant", "content": answer})
                st.markdown(answer)
