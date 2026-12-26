"""Standalone SaaS landing page (/) for DataScope.

Uses DataScope's existing Electric Green & Off-White (plus Dark Mode) design tokens
in a clean, centered layout completely isolated from the /workspace application.
"""

from __future__ import annotations

from collections.abc import Callable

import streamlit as st

from datascope import theme
from datascope.ui import state

TAGLINE = "From raw data to actionable intelligence. All in one workspace."

_LANDING_ONLY_CSS = """
<style>
[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}
[data-testid="stHeader"] {
    background: transparent !important;
    border-bottom: none !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
}
.stApp {
    background-image:
        radial-gradient(ellipse 70% 42% at 50% 0%, rgba(0, 200, 83, 0.08) 0%, transparent 70%);
}
.block-container {
    max-width: 1120px !important;
    padding-top: 1.65rem !important;
    padding-bottom: 4rem !important;
    padding-left: 1.75rem !important;
    padding-right: 1.75rem !important;
}

/* Header */
.ds-lp-header-spacer { height: 0.75rem; }

/* Hero card */
.ds-lp-hero {
    position: relative;
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: 26px;
    padding: 3.2rem 2.2rem 2.5rem 2.2rem;
    box-shadow: var(--ds-shadow-lg);
    text-align: center;
    overflow: hidden;
    margin: 0.75rem auto 1.35rem auto;
}
.ds-lp-hero::before {
    content: "";
    position: absolute;
    inset: 0 0 auto 0;
    height: 4px;
    background: linear-gradient(90deg, #00C853 0%, #00E676 50%, #059669 100%);
}
.ds-lp-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.34rem 0.9rem;
    border-radius: 999px;
    background: var(--ds-accent-soft);
    border: 1px solid var(--ds-accent-ring);
    color: var(--ds-accent-strong);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}
.ds-lp-title {
    font-size: clamp(2.2rem, 4.7vw, 3.6rem) !important;
    font-weight: 800 !important;
    line-height: 1.07 !important;
    letter-spacing: -0.045em !important;
    color: var(--ds-text) !important;
    max-width: 820px;
    margin: 0 auto 1rem auto !important;
}
.ds-lp-accent {
    color: var(--ds-accent) !important;
}
.ds-lp-desc {
    color: var(--ds-muted) !important;
    font-size: clamp(1rem, 1.45vw, 1.16rem) !important;
    line-height: 1.6 !important;
    max-width: 660px;
    margin: 0 auto !important;
    font-weight: 400 !important;
}

/* Flat hero feature highlights (no interactive card/button affordance) */
.ds-lp-highlights {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.9rem 1.2rem;
    max-width: 860px;
    margin: 2rem auto 0 auto;
    padding-top: 1.35rem;
    border-top: 1px solid var(--ds-border);
}
.ds-lp-highlight {
    text-align: center;
    padding: 0.25rem 0.4rem;
}
.ds-lp-highlight-val {
    font-size: 1.05rem;
    font-weight: 800;
    color: var(--ds-accent-strong);
    letter-spacing: -0.02em;
}
.ds-lp-highlight-lbl {
    font-size: 0.74rem;
    color: var(--ds-muted);
    font-weight: 500;
    margin-top: 0.16rem;
}

/* CTA button tweaks */
.ds-lp-cta-wrap {
    margin: 0.1rem 0 2.1rem 0;
}
.st-key-landing_launch_workspace_btn button,
.st-key-landing_closing_launch_btn button {
    min-height: 2.85rem;
    font-size: 0.95rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.01em;
}

/* Product walkthrough 16:9 video */
.ds-lp-section-kicker {
    text-align: center;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: var(--ds-accent-strong);
    margin: 0 0 0.75rem 0;
}
.ds-lp-video-card {
    max-width: 960px;
    margin: 0 auto 1rem auto;
    border-radius: 22px;
    border: 1px solid var(--ds-border);
    box-shadow: var(--ds-shadow-lg);
    background: var(--ds-surface);
    overflow: hidden;
    aspect-ratio: 16 / 9;
    line-height: 0;
}
.ds-lp-video {
    width: 100%;
    height: 100%;
    display: block;
    object-fit: cover;
    background: var(--ds-surface);
}
.ds-lp-tagline {
    text-align: center;
    color: var(--ds-muted) !important;
    font-size: 0.98rem !important;
    font-weight: 500;
    letter-spacing: -0.01em;
    line-height: 1.5;
    margin: 0.6rem auto 2.8rem auto !important;
    max-width: 640px;
}

/* Section headings */
.ds-lp-section-head {
    text-align: center;
    margin: 0 auto 1.45rem auto;
    max-width: 620px;
}
.ds-lp-section-title {
    font-size: clamp(1.45rem, 2.5vw, 1.9rem) !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em !important;
    color: var(--ds-text) !important;
    margin: 0 0 0.35rem 0 !important;
}
.ds-lp-section-sub {
    color: var(--ds-muted) !important;
    font-size: 0.92rem !important;
    line-height: 1.55 !important;
    margin: 0 !important;
}

/* 4 Feature cards */
.ds-lp-features {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    margin: 0 0 3rem 0;
}
.ds-lp-card {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: 18px;
    padding: 1.35rem 1.2rem;
    box-shadow: var(--ds-shadow-sm);
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
    min-height: 168px;
    transition: transform var(--ds-dur-med) var(--ds-ease),
                box-shadow var(--ds-dur-med) var(--ds-ease),
                border-color var(--ds-dur-med) var(--ds-ease);
}
.ds-lp-card:hover {
    transform: translate3d(0, -3px, 0);
    box-shadow: var(--ds-shadow-md);
    border-color: var(--ds-accent-ring);
}
.ds-lp-card-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: var(--ds-accent-soft);
    color: var(--ds-accent-strong);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    font-weight: 800;
    margin-bottom: 0.35rem;
}
.ds-lp-card-title {
    font-size: 0.96rem;
    font-weight: 700;
    color: var(--ds-text);
    letter-spacing: -0.015em;
}
.ds-lp-card-desc {
    font-size: 0.83rem;
    line-height: 1.52;
    color: var(--ds-muted);
    margin: 0;
}

/* How it works — 4 connected stages */
.ds-lp-steps {
    position: relative;
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    margin: 0 0 3rem 0;
}
.ds-lp-steps::before {
    content: "";
    position: absolute;
    top: 34px;
    left: 12.5%;
    right: 12.5%;
    height: 2px;
    background: linear-gradient(90deg, rgba(0, 200, 83, 0.18), rgba(0, 200, 83, 0.55), rgba(0, 200, 83, 0.18));
    z-index: 0;
}
.ds-lp-step {
    position: relative;
    z-index: 1;
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: 18px;
    padding: 1.35rem 1.2rem;
    box-shadow: var(--ds-shadow-sm);
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.45rem;
    min-height: 180px;
}
.ds-lp-step-num {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: linear-gradient(135deg, #00E676 0%, #00B84D 100%);
    color: #06210F;
    font-size: 0.8rem;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(0, 200, 83, 0.28);
    margin-bottom: 0.35rem;
}
.ds-lp-step-title {
    font-size: 0.96rem;
    font-weight: 700;
    color: var(--ds-text);
}
.ds-lp-step-desc {
    font-size: 0.82rem;
    line-height: 1.5;
    color: var(--ds-muted);
    margin: 0;
}

/* Closing CTA card */
.ds-lp-closing,
.st-key-landing_closing_card {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: 24px;
    padding: 2.6rem 2rem 2.2rem 2rem;
    box-shadow: var(--ds-shadow-md);
    text-align: center;
    margin: 0 auto 0.6rem auto;
}
.st-key-landing_closing_card .ds-lp-closing {
    background: transparent;
    border: none;
    box-shadow: none;
    border-radius: 0;
    padding: 0;
    margin: 0 0 1.2rem 0;
}
.ds-lp-closing-title {
    font-size: clamp(1.45rem, 2.8vw, 2.05rem) !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em !important;
    color: var(--ds-text) !important;
    margin: 0 0 0.5rem 0 !important;
}
.ds-lp-closing-sub {
    color: var(--ds-muted) !important;
    font-size: 0.95rem !important;
    margin: 0 auto !important;
    max-width: 520px;
}
.ds-lp-footer {
    text-align: center;
    color: var(--ds-subtle) !important;
    font-size: 0.78rem !important;
    margin: 1.6rem 0 0 0 !important;
}

/* Responsive */
@media (max-width: 980px) {
    .ds-lp-highlights,
    .ds-lp-features,
    .ds-lp-steps {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .ds-lp-steps::before {
        display: none;
    }
}
@media (max-width: 640px) {
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
    .ds-lp-hero {
        padding: 2.1rem 1.2rem 1.75rem 1.2rem;
    }
    .ds-lp-highlights,
    .ds-lp-features,
    .ds-lp-steps {
        grid-template-columns: 1fr;
    }
    .ds-lp-closing {
        padding: 2rem 1.25rem 1.25rem 1.25rem;
    }
}
</style>
"""


def _trigger_launch(on_launch: Callable[[], None] | None) -> None:
    st.session_state["entered_workspace"] = True
    if on_launch is not None:
        on_launch()


def _render_video_section() -> None:
    video_b64 = theme._walkthrough_video_b64()
    st.markdown(
        '<div class="ds-lp-section-kicker">Product walkthrough · 15 seconds</div>',
        unsafe_allow_html=True,
    )
    if video_b64:
        st.markdown(
            f"""
            <div class="ds-lp-video-card">
                <video class="ds-lp-video" controls playsinline preload="metadata">
                    <source src="data:video/mp4;base64,{video_b64}" type="video/mp4" />
                    Your browser does not support embedded MP4 playback.
                </video>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="ds-lp-video-card" style="display:flex;align-items:center;justify-content:center;color:var(--ds-muted);font-size:0.9rem;">Walkthrough video asset not found.</div>',
            unsafe_allow_html=True,
        )


def render(on_launch: Callable[[], None] | None = None) -> None:
    """Render the redesigned DataScope SaaS landing page at /."""
    st.markdown(_LANDING_ONLY_CSS, unsafe_allow_html=True)

    # 1. Header: DataScope logo, subtitle, and light/dark toggle
    dark_mode = bool(st.session_state.get("dark_mode", False))
    hdr_left, _, hdr_right = st.columns([3.2, 4.4, 1.3], vertical_alignment="center")
    with hdr_left:
        theme.brand()
    with hdr_right:
        st.button(
            "☀️ Light" if dark_mode else "🌙 Dark",
            key="landing_theme_toggle",
            type="secondary",
            width="stretch",
            on_click=state.toggle_dark_mode,
        )

    # 2. Hero Card
    st.markdown(
        """
        <div class="ds-lp-hero">
            <div class="ds-lp-eyebrow"><span class="ds-live-dot"></span>DataScope 2.0 · AI Analytics Workspace</div>
            <h1 class="ds-lp-title">Spreadsheets meet <span class="ds-lp-accent">electric</span> SQL intelligence.</h1>
            <p class="ds-lp-desc">Go from raw CSV and Excel workbooks to cleaned pipelines, interactive visualizations, cross-dataset DuckDB JOINs, and inspectable AI-backed insights — all in one fast workspace.</p>
            <div class="ds-lp-highlights">
                <div class="ds-lp-highlight">
                    <div class="ds-lp-highlight-val">Multi-CSV</div>
                    <div class="ds-lp-highlight-lbl">JOIN &amp; Compare Tables</div>
                </div>
                <div class="ds-lp-highlight">
                    <div class="ds-lp-highlight-val">Live Prep</div>
                    <div class="ds-lp-highlight-lbl">Clean, Filter &amp; Transform</div>
                </div>
                <div class="ds-lp-highlight">
                    <div class="ds-lp-highlight-val">DuckDB Powered</div>
                    <div class="ds-lp-highlight-lbl">Fast Read-Only SQL</div>
                </div>
                <div class="ds-lp-highlight">
                    <div class="ds-lp-highlight-val">AI Insights</div>
                    <div class="ds-lp-highlight-lbl">Editable SQL &amp; Traces</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3. Launch Workspace Button (immediately below hero)
    _, cta_col, _ = st.columns([2.2, 2.2, 2.2])
    with cta_col:
        st.markdown('<div class="ds-lp-cta-wrap">', unsafe_allow_html=True)
        launch_top = st.button(
            "Launch Workspace →",
            key="landing_launch_workspace_btn",
            type="primary",
            width="stretch",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if launch_top:
        _trigger_launch(on_launch)

    # 4. Product Walkthrough (responsive 16:9 video with controls, no autoplay)
    _render_video_section()

    # 5. Tagline
    st.markdown(
        f'<p class="ds-lp-tagline">{theme.escape(TAGLINE)}</p>',
        unsafe_allow_html=True,
    )

    # 6. Four Feature Cards
    st.markdown(
        """
        <div class="ds-lp-section-head">
            <h2 class="ds-lp-section-title">Everything you need for modern analysis</h2>
            <p class="ds-lp-section-sub">Built for speed, clarity, and full SQL transparency from upload to export.</p>
        </div>
        <div class="ds-lp-features">
            <div class="ds-lp-card">
                <div class="ds-lp-card-icon" aria-hidden="true">⊞</div>
                <div class="ds-lp-card-title">Interactive Data Prep</div>
                <p class="ds-lp-card-desc">Select, rename, impute nulls, deduplicate, filter, cast types, and build computed columns with live preview.</p>
            </div>
            <div class="ds-lp-card">
                <div class="ds-lp-card-icon" aria-hidden="true">⌘</div>
                <div class="ds-lp-card-title">Transparent SQL Inspector</div>
                <p class="ds-lp-card-desc">Inspect reasoning traces and every query executed, edit SQL live, and re-run safely in read-only DuckDB.</p>
            </div>
            <div class="ds-lp-card">
                <div class="ds-lp-card-icon" aria-hidden="true">◈</div>
                <div class="ds-lp-card-title">Multi-Dataset Intelligence</div>
                <p class="ds-lp-card-desc">Load multiple CSV and Excel tables together and run cross-table SQL JOINs inside one isolated session.</p>
            </div>
            <div class="ds-lp-card">
                <div class="ds-lp-card-icon" aria-hidden="true">↗</div>
                <div class="ds-lp-card-title">One-Click Export</div>
                <p class="ds-lp-card-desc">Download cleaned tables, SQL results, and charts as CSV, interactive HTML, Vega-Lite JSON, SVG, or PNG.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 7. How It Works (four connected stages)
    st.markdown(
        """
        <div class="ds-lp-section-head">
            <h2 class="ds-lp-section-title">How it works</h2>
            <p class="ds-lp-section-sub">A transparent four-stage workflow from raw spreadsheets to verified insights.</p>
        </div>
        <div class="ds-lp-steps">
            <div class="ds-lp-step">
                <div class="ds-lp-step-num">1</div>
                <div class="ds-lp-step-title">Load Files</div>
                <p class="ds-lp-step-desc">Upload one or more CSV/XLSX files or jump straight into the bundled demo workspace.</p>
            </div>
            <div class="ds-lp-step">
                <div class="ds-lp-step-num">2</div>
                <div class="ds-lp-step-title">Profile &amp; Prepare</div>
                <p class="ds-lp-step-desc">Spot missing values and duplicates, clean columns, and sync transformations live to DuckDB.</p>
            </div>
            <div class="ds-lp-step">
                <div class="ds-lp-step-num">3</div>
                <div class="ds-lp-step-title">Visualize &amp; Export</div>
                <p class="ds-lp-step-desc">Build customizable charts with instant palette controls and export across five formats.</p>
            </div>
            <div class="ds-lp-step">
                <div class="ds-lp-step-num">4</div>
                <div class="ds-lp-step-title">AI SQL Analyst</div>
                <p class="ds-lp-step-desc">Ask plain-English questions, verify the SQL trace, edit queries directly, and export answers.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

            # 8. Closing CTA
    with st.container(key="landing_closing_card"):
        st.markdown(
            """
            <div class="ds-lp-closing">
                <h2 class="ds-lp-closing-title">Your next insight starts with your data.</h2>
                <p class="ds-lp-closing-sub">Open the workspace to upload your files, explore with SQL, and ship charts in minutes.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _, closing_col, _ = st.columns([2.2, 2.2, 2.2])
        with closing_col:
            launch_bottom = st.button(
                "Launch DataScope →",
                key="landing_closing_launch_btn",
                type="primary",
                width="stretch",
            )

    if launch_bottom:
        _trigger_launch(on_launch)

    st.markdown(
        '<p class="ds-lp-footer">DataScope · AI Spreadsheet &amp; SQL Studio</p>',
        unsafe_allow_html=True,
    )
