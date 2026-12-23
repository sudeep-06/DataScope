"""Visual theme, CSS, and small HTML helpers for DataScope."""

from __future__ import annotations

import html

import streamlit as st

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --ds-bg: #F5F6FA;
    --ds-surface: #FFFFFF;
    --ds-border: #E4E7EC;
    --ds-text: #111827;
    --ds-muted: #4B5563;
    --ds-accent: #4F46E5;
    --ds-accent-strong: #4338CA;
    --ds-accent-soft: #EEF2FF;
    --ds-violet: #7C3AED;
    --ds-success: #047857;
    --ds-warning: #B45309;
    --ds-danger: #B91C1C;
    --ds-radius: 12px;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.stApp {
    background: var(--ds-bg);
    color: var(--ds-text);
}

.block-container {
    max-width: 1240px;
    padding-top: 3.4rem;
    padding-bottom: 3.5rem;
    padding-left: 2rem;
    padding-right: 2rem;
}

#MainMenu, footer {
    visibility: hidden;
}

[data-testid="stAppDeployButton"] {
    display: none !important;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* Typography */
h1, h2, h3 {
    color: var(--ds-text);
    letter-spacing: -0.015em;
}

.ds-hero {
    padding: 0.4rem 0 1.15rem 0;
}

.ds-eyebrow {
    color: var(--ds-accent);
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

[data-testid="stMarkdownContainer"] h1.ds-hero-title,
h1.ds-hero-title,
.ds-hero-title {
    font-size: clamp(1.65rem, 2.2vw, 2.05rem) !important;
    font-weight: 700 !important;
    line-height: 1.15 !important;
    letter-spacing: -0.03em !important;
    margin: 0.35rem 0 0.45rem 0 !important;
    padding: 0 !important;
    color: var(--ds-text) !important;
}

[data-testid="stMarkdownContainer"] p.ds-hero-subtitle,
p.ds-hero-subtitle,
.ds-hero-subtitle {
    color: var(--ds-muted) !important;
    font-size: 0.98rem !important;
    line-height: 1.55 !important;
    max-width: 720px;
    margin: 0 !important;
    font-weight: 400 !important;
}

[data-testid="stMarkdownContainer"] h2.ds-section-title,
h2.ds-section-title,
.ds-section-title {
    font-size: 1.02rem !important;
    font-weight: 600 !important;
    line-height: 1.3 !important;
    letter-spacing: -0.01em !important;
    color: var(--ds-text) !important;
    margin: 0 !important;
    padding: 0 !important;
}

[data-testid="stMarkdownContainer"] p.ds-section-subtitle,
p.ds-section-subtitle,
.ds-section-subtitle {
    color: var(--ds-muted) !important;
    font-size: 0.83rem !important;
    line-height: 1.45 !important;
    margin: 0.25rem 0 0 0 !important;
    font-weight: 400 !important;
}

[data-testid="stMarkdownContainer"] p.ds-note,
p.ds-note,
.ds-note {
    color: var(--ds-muted) !important;
    font-size: 0.78rem !important;
    line-height: 1.5 !important;
    margin: 0.35rem 0 0 0 !important;
    font-weight: 400 !important;
}

[data-testid="stMarkdownContainer"] h2:not(.ds-section-title):not(.ds-hero-title) {
    font-size: 1.2rem;
}

.ds-mono {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.76rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--ds-surface);
    border-right: 1px solid var(--ds-border);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.35rem;
}

.ds-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.1rem 0 0.35rem 0;
}

.ds-brand-mark {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: var(--ds-accent);
    display: flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 38px;
    box-shadow: 0 1px 3px rgba(79, 70, 229, 0.28);
}

.ds-brand-name {
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ds-text);
    line-height: 1.2;
}

.ds-brand-sub {
    font-size: 0.7rem !important;
    color: var(--ds-muted) !important;
    line-height: 1.25;
    margin-top: 0.1rem;
}

.ds-sidebar-label {
    color: #6B7280;
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin: 0.75rem 0 0.25rem 0;
}

.ds-divider {
    height: 1px;
    background: var(--ds-border);
    margin: 0.8rem 0 0.35rem 0;
    border: 0;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 0.1rem;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.42rem 0.55rem;
    border-radius: 8px;
    width: 100%;
    margin: 0;
    transition: background 120ms ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #F5F3FF;
}

[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 0.88rem;
    font-weight: 500;
    color: #374151;
}

.ds-status-card {
    background: #F9FAFB;
    border: 1px solid var(--ds-border);
    border-radius: 10px;
    padding: 0.7rem 0.75rem;
    margin-bottom: 0.45rem;
}

.ds-status-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.45rem;
    flex-wrap: wrap;
}

.ds-status-title {
    font-size: 0.84rem !important;
    font-weight: 600;
    color: var(--ds-text);
    word-break: break-word;
    line-height: 1.3;
}

[data-testid="stMarkdownContainer"] .ds-meta,
div.ds-meta,
span.ds-meta,
.ds-meta {
    color: var(--ds-muted) !important;
    font-size: 0.75rem !important;
    line-height: 1.5 !important;
    word-break: break-word;
}

/* Badges and chips */
.ds-badge {
    display: inline-flex;
    align-items: center;
    padding: 0.14rem 0.48rem;
    border-radius: 999px;
    font-size: 0.66rem !important;
    font-weight: 600;
    line-height: 1.35;
    border: 1px solid transparent;
    white-space: nowrap;
}

.ds-badge--neutral {
    background: #F3F4F6;
    color: #374151;
    border-color: #E5E7EB;
}

.ds-badge--accent {
    background: var(--ds-accent-soft);
    color: var(--ds-accent-strong);
    border-color: #C7D2FE;
}

.ds-badge--good {
    background: #ECFDF5;
    color: var(--ds-success);
    border-color: #A7F3D0;
}

.ds-badge--warning {
    background: #FFFBEB;
    color: var(--ds-warning);
    border-color: #FDE68A;
}

.ds-badge--issue {
    background: #FEF2F2;
    color: var(--ds-danger);
    border-color: #FECACA;
}

.ds-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-top: 0.55rem;
}

.ds-chip {
    display: inline-flex;
    align-items: center;
    padding: 0.2rem 0.55rem;
    border-radius: 7px;
    background: #F9FAFB;
    border: 1px solid var(--ds-border);
    color: #374151;
    font-size: 0.72rem !important;
    font-weight: 500;
}

/* Dataset cards */
.ds-dataset-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem 0.7rem;
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 0.65rem 0.85rem;
    margin-bottom: 1.1rem;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.03);
}

.ds-dataset-name {
    font-weight: 600;
    font-size: 0.88rem !important;
    color: var(--ds-text);
    word-break: break-word;
}

.ds-dataset-meta {
    color: var(--ds-muted);
    font-size: 0.78rem !important;
}

.ds-detail-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 0.75rem 1rem;
}

.ds-detail-label {
    color: #6B7280;
    font-size: 0.68rem !important;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

.ds-detail-value {
    color: var(--ds-text);
    font-size: 0.86rem !important;
    font-weight: 500;
    word-break: break-word;
    margin-top: 0.12rem;
}

/* Banners and empty states */
.ds-banner {
    border-radius: 10px;
    padding: 0.7rem 0.85rem;
    margin: 0.65rem 0;
    border: 1px solid transparent;
}

.ds-banner--good {
    background: #ECFDF5;
    border-color: #A7F3D0;
}

.ds-banner--warning {
    background: #FFFBEB;
    border-color: #FDE68A;
}

.ds-banner--issue {
    background: #FEF2F2;
    border-color: #FECACA;
}

.ds-banner-title {
    font-size: 0.85rem !important;
    font-weight: 600;
    color: var(--ds-text);
}

.ds-banner-detail {
    font-size: 0.79rem !important;
    color: var(--ds-muted);
    margin-top: 0.12rem;
}

.ds-empty {
    text-align: center;
    padding: 1.5rem 1rem;
}

.ds-empty-title {
    font-size: 0.95rem !important;
    font-weight: 600;
    color: var(--ds-text);
}

.ds-empty-text {
    font-size: 0.82rem !important;
    color: var(--ds-muted);
    margin-top: 0.3rem;
    line-height: 1.5;
}

/* Quality cards */
.ds-quality-head {
    display: flex;
    align-items: center;
    gap: 0.45rem;
}

.ds-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex: 0 0 8px;
}

.ds-dot--good { background: #10B981; }
.ds-dot--warning { background: #F59E0B; }
.ds-dot--issue { background: #EF4444; }

.ds-quality-label {
    font-size: 0.84rem !important;
    font-weight: 600;
    color: var(--ds-text);
}

[data-testid="stMarkdownContainer"] p.ds-quality-detail,
p.ds-quality-detail,
.ds-quality-detail {
    color: var(--ds-muted) !important;
    font-size: 0.78rem !important;
    line-height: 1.4 !important;
    margin: 0.3rem 0 0 0 !important;
    font-weight: 400 !important;
}

/* Streamlit components */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--ds-surface);
    border-color: var(--ds-border) !important;
    border-radius: var(--ds-radius) !important;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.035);
}

[data-testid="stMetric"] {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 0.85rem 0.9rem;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.035);
}

[data-testid="stMetricLabel"] p {
    color: var(--ds-muted);
    font-size: 0.7rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

[data-testid="stMetricValue"] {
    color: var(--ds-text);
    font-size: 1.45rem;
    font-weight: 700;
    letter-spacing: -0.02em;
}

.stButton > button,
.stButton button {
    border-radius: 8px;
    border: 1px solid var(--ds-border);
    background: var(--ds-surface);
    color: #374151;
    font-weight: 500;
    transition: border-color 120ms ease, color 120ms ease, background 120ms ease;
}

.stButton > button:hover,
.stButton button:hover {
    border-color: var(--ds-accent);
    color: var(--ds-accent);
    background: #F5F3FF;
}

.stButton > button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {
    background: var(--ds-accent);
    border-color: var(--ds-accent);
    color: #FFFFFF;
}

.stButton > button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {
    background: var(--ds-accent-strong);
    border-color: var(--ds-accent-strong);
    color: #FFFFFF;
}

[class*="st-key-suggest_"] button {
    white-space: normal;
    height: auto;
    min-height: 2.65rem;
    text-align: left;
    justify-content: flex-start;
    line-height: 1.35;
    padding: 0.55rem 0.75rem;
    font-size: 0.82rem;
}

[data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploader"] section {
    background: #F9FAFB;
    border: 1.5px dashed #C7D2FE;
    border-radius: var(--ds-radius);
    padding: 1rem;
}

[data-testid="stFileUploaderDropzone"]:hover,
[data-testid="stFileUploader"] section:hover {
    border-color: var(--ds-accent);
    background: #F5F3FF;
}

[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploader"] section button {
    background: var(--ds-accent) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    border-radius: 8px;
    border-color: var(--ds-border);
    background: var(--ds-surface);
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

[data-testid="stChatMessage"] {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 0.85rem 1rem;
    margin-bottom: 0.45rem;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.03);
}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: #F5F3FF;
    border-color: #DDD6FE;
}

[data-testid="stChatInput"] {
    border-radius: var(--ds-radius);
}

[data-testid="stChatInput"] > div {
    border-radius: var(--ds-radius);
    border-color: var(--ds-border);
    background: var(--ds-surface);
}

/* Accessibility */
button:focus-visible,
a:focus-visible,
input:focus-visible,
[role="radio"]:focus-visible {
    outline: 2px solid var(--ds-accent) !important;
    outline-offset: 2px !important;
}

/* Responsive */
@media (max-width: 900px) {
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-top: 3rem !important;
    }

    .ds-hero-title {
        font-size: 1.65rem;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.75rem !important;
    }

    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }
}
"""


def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def inject_theme() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def brand() -> None:
    st.markdown(
        """
        <div class="ds-brand">
            <div class="ds-brand-mark" aria-hidden="true">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="3" y="10" width="3" height="7" rx="1" fill="white"/>
                    <rect x="8.5" y="6" width="3" height="11" rx="1" fill="white"/>
                    <rect x="14" y="3" width="3" height="14" rx="1" fill="white"/>
                </svg>
            </div>
            <div>
                <div class="ds-brand-name">DataScope</div>
                <div class="ds-brand-sub">AI Data Analytics Workspace</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero() -> None:
    st.markdown(
        """
        <div class="ds-hero">
            <div class="ds-eyebrow">DataScope · AI Data Analytics Workspace</div>
            <h1 class="ds-hero-title">Understand your data. Ask better questions.</h1>
            <p class="ds-hero-subtitle">Explore datasets, uncover patterns, and generate insights using natural-language analytics.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str | None = None) -> None:
    subtitle_html = (
        f'<p class="ds-section-subtitle">{escape(subtitle)}</p>'
        if subtitle
        else ""
    )
    st.markdown(
        f'<div><h2 class="ds-section-title">{escape(title)}</h2>{subtitle_html}</div>',
        unsafe_allow_html=True,
    )


def badge(text: str, tone: str = "neutral") -> str:
    allowed = {"neutral", "accent", "good", "warning", "issue"}
    safe_tone = tone if tone in allowed else "neutral"
    return f'<span class="ds-badge ds-badge--{safe_tone}">{escape(text)}</span>'


def chip(text: str) -> str:
    return f'<span class="ds-chip">{escape(text)}</span>'


def small_note(text: str) -> None:
    st.markdown(f'<p class="ds-note">{escape(text)}</p>', unsafe_allow_html=True)


def divider() -> None:
    st.markdown('<div class="ds-divider"></div>', unsafe_allow_html=True)
