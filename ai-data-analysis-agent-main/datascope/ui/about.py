"""About page: architecture, workflow, security guarantees, and provider key format reference."""

from __future__ import annotations

import streamlit as st

from datascope import config, theme


def render() -> None:
    theme.section_header(
        f"About DataScope v{config.APP_VERSION}",
        "An electric-fast AI data analytics workspace uniting spreadsheet ergonomics, DuckDB SQL, and transparent LLM execution.",
    )
    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with st.container(border=True):
            st.markdown("#### Core capabilities")
            st.markdown(
                """
                - **Multi-Dataset DuckDB Engine**: Load multiple CSV/XLSX files and run cross-table `JOIN`s and `UNION`s safely.
                - **Interactive Data Prep Studio**: Select/hide/rename columns, impute missing values, remove duplicates, filter rows, cast types, and engineer computed features with real-time preview.
                - **Transparent AI Analyst**: Inspect reasoning steps and every SQL query generated, edit queries inline, re-execute read-only SQL, and download CSV results.
                - **Enhanced Visualizations & Exports**: Customize palettes, sorting, labels, height, and dark mode; export as interactive HTML, Vega-Lite JSON, CSV, and PNG/SVG/PDF.
                - **Portable Workspaces**: Save and restore datasets, chat history, SQL traces, and preferences as JSON.
                """
            )
    with c2:
        with st.container(border=True):
            st.markdown("#### Security & privacy design")
            st.markdown(
                """
                - **Strict Read-Only SQL**: Blocks DDL, DML, `PRAGMA`, `ATTACH`, `COPY`, `SET`, and multi-statement queries at the parser layer.
                - **Isolated Session Storage**: Every session runs in a temporary DuckDB directory with `enable_external_access = False`.
                - **Hidden Credential Handling**: API keys are configured exclusively in **Settings** (or via Streamlit Cloud secrets / environment variables), masked with password inputs, redacted from errors, and **never** written to saved workspaces.
                - **Prompt Injection Defense**: Dataset cells and column names are framed as untrusted metadata.
                """
            )

    st.markdown('<div class="ds-spacer-sm"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("#### Supported AI provider key formats")
        st.caption("For Streamlit Community Cloud deployments, add any of these keys under App Settings → Secrets.")
        rows = [
            {
                "Provider": p.label,
                "Secret / Env Var": p.env_var,
                "Expected Format": p.key_format,
                "Prefix Hint": p.key_prefix_hint,
            }
            for p in config.PROVIDER_SPECS.values()
        ]
        st.dataframe(rows, width="stretch", hide_index=True)
