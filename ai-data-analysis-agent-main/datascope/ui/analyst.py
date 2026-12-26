"""AI analyst chat workspace with Transparent SQL Inspection & Live Query Editor."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from datascope import theme
from datascope.agent import AnalysisError, run_analysis_detailed
from datascope.database import run_readonly_sql
from datascope.ingestion import LoadedDataset
from datascope.openrouter import MISSING_KEY_MESSAGE, provider_status
from datascope.theme import badge
from datascope.ui import components, state
from datascope.visualization import export_dataframe_csv

SUGGESTED_QUESTIONS = [
    "What are the most important trends in this dataset?",
    "Which categories have the highest revenue or values?",
    "Identify missing-data patterns and anomalies.",
    "Summarize key metrics (count, mean, median, std dev).",
    "Compare top-performing segments side by side.",
    "If multiple tables are loaded, join them and report top insights.",
]


def _render_sql_inspector(
    sql_queries: list[dict],
    reasoning_steps: list[dict],
    msg_index: int,
    database_path: str,
) -> None:
    if not sql_queries and not reasoning_steps:
        return

    with st.expander(
        f"🔍 SQL & Thought Process ({len(sql_queries)} quer{'y' if len(sql_queries) == 1 else 'ies'}, {len(reasoning_steps)} steps)",
        expanded=False,
    ):
        if reasoning_steps:
            st.markdown("**Agent reasoning steps**")
            for step_idx, step in enumerate(reasoning_steps, start=1):
                icon = "✓" if step.get("ok", True) else "⚠"
                st.caption(f"{step_idx}. {icon} `{step.get('tool', 'tool')}` — {step.get('summary', '')}")

        for q_idx, q_item in enumerate(sql_queries):
            sql_text = str(q_item.get("sql", "")).strip()
            if not sql_text:
                continue
            st.markdown(f"**Query #{q_idx + 1}**")
            st.code(sql_text, language="sql")

            edited_sql = st.text_area(
                f"Edit & re-run Query #{q_idx + 1}",
                value=sql_text,
                height=110,
                key=f"sql_edit_{msg_index}_{q_idx}",
            )
            c1, c2 = st.columns([1.2, 1.2], gap="small")
            with c1:
                if st.button(
                    "▶ Run edited SQL",
                    key=f"sql_run_{msg_index}_{q_idx}",
                    type="primary",
                    width="stretch",
                ):
                    df, truncated, err = run_readonly_sql(database_path, edited_sql)
                    if err:
                        st.error(err)
                    else:
                        st.session_state[f"sql_result_{msg_index}_{q_idx}"] = (df, truncated)
                        st.toast(f"Query executed ({len(df):,} rows)", icon="✅")

            cached = st.session_state.get(f"sql_result_{msg_index}_{q_idx}")
            if cached is not None:
                df, truncated = cached
                if isinstance(df, pd.DataFrame) and not df.empty:
                    with c2:
                        st.download_button(
                            "⬇ Download CSV",
                            data=export_dataframe_csv(df),
                            file_name=f"query_result_{msg_index}_{q_idx + 1}.csv",
                            mime="text/csv",
                            key=f"sql_dl_{msg_index}_{q_idx}",
                            width="stretch",
                        )
                    st.dataframe(df, width="stretch", hide_index=True, height=min(280, 48 + 34 * len(df)))
                    if truncated:
                        theme.small_note("Showing first 1,000 rows.")
                elif isinstance(df, pd.DataFrame):
                    st.info("Query returned 0 rows.")


def _render_message(item: dict, msg_index: int, show_sql: bool, database_path: str) -> None:
    role = "user" if item.get("role") == "user" else "assistant"
    avatar = "👤" if role == "user" else "◈"
    with st.chat_message(role, avatar=avatar):
        content = str(item.get("content", ""))
        if item.get("error"):
            st.error(content)
        else:
            st.markdown(content)
            if role == "assistant" and show_sql:
                _render_sql_inspector(
                    item.get("sql_queries", []),
                    item.get("reasoning_steps", []),
                    msg_index,
                    database_path,
                )


def render(dataset: LoadedDataset) -> None:
    status = provider_status()
    history = st.session_state.setdefault("history", [])
    db_handle = st.session_state.get("database")
    database_path = db_handle.path if db_handle is not None else ""

    header_l, header_m, header_r = st.columns([3.4, 1.5, 1.2], vertical_alignment="center")
    with header_l:
        theme.section_header(
            "AI analyst",
            "Ask questions in plain English. Inspect reasoning traces, edit generated SQL, and export query CSVs.",
        )
    with header_m:
        show_sql = st.toggle(
            "Show SQL / Trace",
            value=bool(st.session_state.get("show_sql_inspector", True)),
            key="analyst_show_sql_toggle",
        )
        st.session_state["show_sql_inspector"] = show_sql
    with header_r:
        st.button(
            "Clear chat",
            key="clear_conversation_button",
            on_click=state.clear_conversation,
            disabled=not bool(history),
            width="stretch",
        )

    components.dataset_strip(dataset)

    datasets_map = st.session_state.get("datasets", {})
    table_count = len(datasets_map) if isinstance(datasets_map, dict) else 1
    info_html = (
        '<div class="ds-chip-row">'
        + badge(status.provider, "accent")
        + badge(status.router, "neutral")
        + badge(f"Max {status.max_tokens:,} tokens", "neutral")
        + badge(f"{table_count} table{'s' if table_count != 1 else ''}", "good")
        + "</div>"
    )
    st.markdown(info_html, unsafe_allow_html=True)

    if not status.key_configured:
        st.info(MISSING_KEY_MESSAGE)

    # Interactive standalone SQL scratchpad (always works even without AI key!)
    with st.expander("⚡ Direct SQL Workbench (read-only DuckDB — works offline)", expanded=False):
        tables = list(datasets_map.keys()) if isinstance(datasets_map, dict) and datasets_map else ["uploaded_data"]
        default_sql = f"SELECT * FROM {tables[0]} LIMIT 25;"
        scratch_sql = st.text_area(
            "SQL query",
            value=default_sql,
            height=110,
            key="analyst_sql_scratchpad",
            help=f"Available tables: {', '.join(tables)} (plus uploaded_data alias)",
        )
        sc1, sc2 = st.columns([1.2, 1.2], gap="small")
        with sc1:
            if st.button("▶ Execute SQL", key="analyst_sql_exec_btn", type="primary", width="stretch"):
                df, truncated, err = run_readonly_sql(database_path, scratch_sql)
                if err:
                    st.error(err)
                else:
                    st.session_state["scratchpad_result"] = (df, truncated)
                    st.toast(f"Returned {len(df):,} rows", icon="✅")
        scratch_res = st.session_state.get("scratchpad_result")
        if scratch_res is not None:
            df, truncated = scratch_res
            if isinstance(df, pd.DataFrame):
                with sc2:
                    if not df.empty:
                        st.download_button(
                            "⬇ Download CSV",
                            data=export_dataframe_csv(df),
                            file_name="datascope_sql_result.csv",
                            mime="text/csv",
                            key="analyst_scratch_dl",
                            width="stretch",
                        )
                st.dataframe(df, width="stretch", hide_index=True, height=min(320, 48 + 34 * max(1, len(df))))
                if truncated:
                    theme.small_note("Showing first 1,000 rows.")

    suggestion: str | None = None
    if not history:
        st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
        theme.section_header(
            "Suggested questions",
            "Pick a starting point or type your own question below.",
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

    for idx, item in enumerate(history):
        _render_message(item, idx, show_sql, database_path)

    typed = st.chat_input(
        "Ask a question about your dataset(s)...",
        key="analyst_chat_input",
        disabled=not status.key_configured,
    )
    question = (suggestion or typed or "").strip()
    if not question:
        return
    history.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="👤"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="◈"):
        with st.spinner("Inspecting schema, executing read-only SQL, and synthesizing answer..."):
            error_message: str | None = None
            result_obj = None
            try:
                result_obj = run_analysis_detailed(
                    question,
                    database_path,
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
                entry = {
                    "role": "assistant",
                    "content": result_obj.answer,
                    "sql_queries": result_obj.sql_queries,
                    "reasoning_steps": result_obj.reasoning_steps,
                    "provider": result_obj.provider,
                    "model": result_obj.model,
                }
                history.append(entry)
                st.markdown(result_obj.answer)
                if show_sql:
                    _render_sql_inspector(
                        entry["sql_queries"],
                        entry["reasoning_steps"],
                        len(history) - 1,
                        database_path,
                    )
