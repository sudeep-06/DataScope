"""Visual theme, CSS, and small HTML helpers for DataScope."""

from __future__ import annotations

import html

import streamlit as st

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --ds-bg: #F5F5F7;
    --ds-surface: #FFFFFF;
    --ds-surface-subtle: #FBFBFD;
    --ds-border: rgba(0, 0, 0, 0.08);
    --ds-border-strong: rgba(0, 0, 0, 0.14);
    --ds-text: #1D1D1F;
    --ds-muted: #6E6E73;
    --ds-subtle: #86868B;
    --ds-accent: #0071E3;
    --ds-accent-strong: #0062C4;
    --ds-accent-soft: rgba(0, 113, 227, 0.08);
    --ds-success: #15803D;
    --ds-success-soft: rgba(21, 128, 61, 0.09);
    --ds-warning: #A16207;
    --ds-warning-soft: rgba(161, 98, 7, 0.10);
    --ds-danger: #B91C1C;
    --ds-danger-soft: rgba(185, 28, 28, 0.09);
    --ds-radius: 16px;
    --ds-radius-sm: 10px;
    --ds-shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.04);
    --ds-shadow-md: 0 4px 20px rgba(0, 0, 0, 0.045), 0 1px 3px rgba(0, 0, 0, 0.03);
    --ds-shadow-lg: 0 12px 36px rgba(0, 0, 0, 0.06), 0 2px 6px rgba(0, 0, 0, 0.03);
}

html, body, [class*="css"] {
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text',
                 'Inter', 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

.stApp {
    background: var(--ds-bg);
    color: var(--ds-text);
}

.block-container {
    max-width: 1180px;
    padding-top: 2.8rem;
    padding-bottom: 4.5rem;
    padding-left: 2.25rem;
    padding-right: 2.25rem;
}

#MainMenu, footer {
    visibility: hidden;
}

[data-testid="stAppDeployButton"] {
    display: none !important;
}

[data-testid="stHeader"] {
    background: rgba(245, 245, 247, 0.78);
    backdrop-filter: saturate(180%) blur(20px);
    -webkit-backdrop-filter: saturate(180%) blur(20px);
}

/* Typography */
h1, h2, h3 {
    color: var(--ds-text);
    letter-spacing: -0.022em;
}

.ds-hero {
    padding: 0.75rem 0 1.6rem 0;
}

.ds-landing-hero {
    text-align: center;
    padding: 3.1rem 1.25rem 2.2rem 1.25rem;
    max-width: 780px;
    margin: 0 auto;
}

.ds-eyebrow-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.3rem 0.85rem;
    border-radius: 999px;
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    box-shadow: var(--ds-shadow-sm);
    color: var(--ds-accent);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}

.ds-eyebrow {
    color: var(--ds-accent);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

[data-testid="stMarkdownContainer"] h1.ds-landing-title,
h1.ds-landing-title,
.ds-landing-title {
    font-size: clamp(2.15rem, 4vw, 3.2rem) !important;
    font-weight: 700 !important;
    line-height: 1.08 !important;
    letter-spacing: -0.04em !important;
    margin: 0 0 1rem 0 !important;
    padding: 0 !important;
    color: var(--ds-text) !important;
}

[data-testid="stMarkdownContainer"] p.ds-landing-subtitle,
p.ds-landing-subtitle,
.ds-landing-subtitle {
    color: var(--ds-muted) !important;
    font-size: clamp(1rem, 1.4vw, 1.15rem) !important;
    line-height: 1.55 !important;
    letter-spacing: -0.01em !important;
    max-width: 600px;
    margin: 0 auto !important;
    font-weight: 400 !important;
}

[data-testid="stMarkdownContainer"] h1.ds-hero-title,
h1.ds-hero-title,
.ds-hero-title {
    font-size: clamp(1.7rem, 2.4vw, 2.15rem) !important;
    font-weight: 700 !important;
    line-height: 1.14 !important;
    letter-spacing: -0.032em !important;
    margin: 0.35rem 0 0.5rem 0 !important;
    padding: 0 !important;
    color: var(--ds-text) !important;
}

[data-testid="stMarkdownContainer"] p.ds-hero-subtitle,
p.ds-hero-subtitle,
.ds-hero-subtitle {
    color: var(--ds-muted) !important;
    font-size: 0.98rem !important;
    line-height: 1.55 !important;
    max-width: 680px;
    margin: 0 !important;
    font-weight: 400 !important;
}

[data-testid="stMarkdownContainer"] h2.ds-section-title,
h2.ds-section-title,
.ds-section-title {
    font-size: 1.12rem !important;
    font-weight: 600 !important;
    line-height: 1.3 !important;
    letter-spacing: -0.018em !important;
    color: var(--ds-text) !important;
    margin: 0 !important;
    padding: 0 !important;
}

[data-testid="stMarkdownContainer"] p.ds-section-subtitle,
p.ds-section-subtitle,
.ds-section-subtitle {
    color: var(--ds-muted) !important;
    font-size: 0.87rem !important;
    line-height: 1.5 !important;
    margin: 0.28rem 0 0 0 !important;
    font-weight: 400 !important;
}

[data-testid="stMarkdownContainer"] p.ds-note,
p.ds-note,
.ds-note {
    color: var(--ds-subtle) !important;
    font-size: 0.78rem !important;
    line-height: 1.5 !important;
    margin: 0.4rem 0 0 0 !important;
    font-weight: 400 !important;
}

[data-testid="stMarkdownContainer"] h2:not(.ds-section-title):not(.ds-hero-title):not(.ds-landing-title) {
    font-size: 1.25rem;
}

.ds-mono {
    font-family: ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.75rem;
}

.ds-spacer-sm { height: 0.65rem; }
.ds-spacer-md { height: 1.35rem; }
.ds-spacer-lg { height: 2.2rem; }

/* Landing flow & feature cards */
.ds-flow-shell {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: 20px;
    padding: 1.75rem 1.75rem 1.5rem 1.75rem;
    box-shadow: var(--ds-shadow-md);
    margin: 1rem 0 1.75rem 0;
}

.ds-flow-header {
    text-align: center;
    margin-bottom: 1.5rem;
}

.ds-flow-heading {
    font-size: 1.25rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em;
    color: var(--ds-text);
    margin: 0;
}

.ds-flow-subheading {
    font-size: 0.88rem !important;
    color: var(--ds-muted);
    margin: 0.35rem auto 0 auto;
    max-width: 520px;
    line-height: 1.5;
}

.ds-flow-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    align-items: stretch;
}

.ds-flow-step {
    position: relative;
    background: var(--ds-surface-subtle);
    border: 1px solid var(--ds-border);
    border-radius: 14px;
    padding: 1.2rem 1.1rem;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease;
}

.ds-flow-step:hover {
    transform: translateY(-2px);
    box-shadow: var(--ds-shadow-md);
    border-color: rgba(0, 113, 227, 0.28);
}

.ds-flow-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border-radius: 999px;
    background: var(--ds-accent-soft);
    color: var(--ds-accent);
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}

.ds-flow-title {
    font-size: 0.94rem !important;
    font-weight: 600;
    letter-spacing: -0.012em;
    color: var(--ds-text);
    margin: 0.15rem 0 0 0;
}

.ds-flow-desc {
    font-size: 0.8rem !important;
    line-height: 1.5;
    color: var(--ds-muted);
    margin: 0;
}

.ds-flow-tag {
    margin-top: auto;
    padding-top: 0.45rem;
    font-size: 0.7rem !important;
    font-weight: 600;
    color: var(--ds-accent);
    letter-spacing: 0.02em;
}

.ds-feature-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1.15rem;
    margin: 1.25rem 0 0.75rem 0;
}

.ds-feature-card {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 1.45rem 1.35rem;
    box-shadow: var(--ds-shadow-sm);
    transition: transform 180ms ease, box-shadow 180ms ease;
}

.ds-feature-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--ds-shadow-md);
}

.ds-feature-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: var(--ds-accent-soft);
    color: var(--ds-accent);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.85rem;
    font-size: 1rem;
}

.ds-feature-title {
    font-size: 0.98rem !important;
    font-weight: 600;
    letter-spacing: -0.015em;
    color: var(--ds-text);
    margin: 0 0 0.38rem 0;
}

.ds-feature-desc {
    font-size: 0.84rem !important;
    line-height: 1.55;
    color: var(--ds-muted);
    margin: 0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: saturate(180%) blur(20px);
    -webkit-backdrop-filter: saturate(180%) blur(20px);
    border-right: 1px solid var(--ds-border);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

.ds-brand {
    display: flex;
    align-items: center;
    gap: 0.72rem;
    padding: 0.1rem 0 0.55rem 0;
}

.ds-brand-mark {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(145deg, #1D1D1F 0%, #3A3A3C 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 36px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.18);
}

.ds-brand-name {
    font-size: 1.02rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ds-text);
    line-height: 1.2;
}

.ds-brand-sub {
    font-size: 0.71rem !important;
    color: var(--ds-subtle) !important;
    line-height: 1.25;
    margin-top: 0.08rem;
}

.ds-sidebar-label {
    color: var(--ds-subtle);
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin: 1rem 0 0.35rem 0;
}

.ds-divider {
    height: 1px;
    background: var(--ds-border);
    margin: 1.15rem 0 0.85rem 0;
    border: 0;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 0.18rem;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.5rem 0.65rem;
    border-radius: 10px;
    width: 100%;
    margin: 0;
    transition: background 140ms ease, color 140ms ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(0, 0, 0, 0.04);
}

[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: var(--ds-accent-soft);
}

[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 0.88rem;
    font-weight: 500;
    color: var(--ds-text);
}

.ds-status-card {
    background: var(--ds-surface-subtle);
    border: 1px solid var(--ds-border);
    border-radius: 12px;
    padding: 0.78rem 0.85rem;
    margin-bottom: 0.55rem;
}

.ds-status-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.45rem;
    flex-wrap: wrap;
}

.ds-status-title {
    font-size: 0.83rem !important;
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
    padding: 0.16rem 0.54rem;
    border-radius: 999px;
    font-size: 0.66rem !important;
    font-weight: 600;
    line-height: 1.35;
    border: 1px solid transparent;
    white-space: nowrap;
}

.ds-badge--neutral {
    background: rgba(0, 0, 0, 0.045);
    color: #3A3A3C;
    border-color: rgba(0, 0, 0, 0.06);
}

.ds-badge--accent {
    background: var(--ds-accent-soft);
    color: var(--ds-accent);
    border-color: rgba(0, 113, 227, 0.18);
}

.ds-badge--good {
    background: var(--ds-success-soft);
    color: var(--ds-success);
    border-color: rgba(21, 128, 61, 0.18);
}

.ds-badge--warning {
    background: var(--ds-warning-soft);
    color: var(--ds-warning);
    border-color: rgba(161, 98, 7, 0.22);
}

.ds-badge--issue {
    background: var(--ds-danger-soft);
    color: var(--ds-danger);
    border-color: rgba(185, 28, 28, 0.18);
}

.ds-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.7rem;
    margin-bottom: 0.35rem;
}

.ds-chip {
    display: inline-flex;
    align-items: center;
    padding: 0.24rem 0.62rem;
    border-radius: 999px;
    background: var(--ds-bg);
    border: 1px solid var(--ds-border);
    color: var(--ds-muted);
    font-size: 0.72rem !important;
    font-weight: 500;
}

/* Dataset cards */
.ds-dataset-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem 0.75rem;
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: 14px;
    padding: 0.72rem 1rem;
    margin: 0.75rem 0 1.4rem 0;
    box-shadow: var(--ds-shadow-sm);
}

.ds-dataset-name {
    font-weight: 600;
    font-size: 0.88rem !important;
    color: var(--ds-text);
    word-break: break-word;
}

.ds-dataset-meta {
    color: var(--ds-muted);
    font-size: 0.8rem !important;
}

.ds-detail-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 1rem 1.25rem;
    margin-top: 0.9rem;
    margin-bottom: 0.45rem;
}

.ds-detail-label {
    color: var(--ds-subtle);
    font-size: 0.68rem !important;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

.ds-detail-value {
    color: var(--ds-text);
    font-size: 0.9rem !important;
    font-weight: 600;
    word-break: break-word;
    margin-top: 0.16rem;
}

/* Banners and empty states */
.ds-banner {
    border-radius: 14px;
    padding: 0.85rem 1rem;
    margin: 0.75rem 0 1rem 0;
    border: 1px solid transparent;
}

.ds-banner--good {
    background: var(--ds-success-soft);
    border-color: rgba(21, 128, 61, 0.18);
}

.ds-banner--warning {
    background: var(--ds-warning-soft);
    border-color: rgba(161, 98, 7, 0.22);
}

.ds-banner--issue {
    background: var(--ds-danger-soft);
    border-color: rgba(185, 28, 28, 0.18);
}

.ds-banner-title {
    font-size: 0.88rem !important;
    font-weight: 600;
    color: var(--ds-text);
}

.ds-banner-detail {
    font-size: 0.8rem !important;
    color: var(--ds-muted);
    margin-top: 0.16rem;
}

.ds-empty {
    text-align: center;
    padding: 2rem 1.25rem;
}

.ds-empty-title {
    font-size: 1rem !important;
    font-weight: 600;
    color: var(--ds-text);
}

.ds-empty-text {
    font-size: 0.85rem !important;
    color: var(--ds-muted);
    margin-top: 0.35rem;
    line-height: 1.55;
    max-width: 480px;
    margin-left: auto;
    margin-right: auto;
}

/* Quality cards */
.ds-quality-head {
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.ds-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex: 0 0 8px;
}

.ds-dot--good { background: #16A34A; }
.ds-dot--warning { background: #D97706; }
.ds-dot--issue { background: #DC2626; }

.ds-quality-label {
    font-size: 0.87rem !important;
    font-weight: 600;
    color: var(--ds-text);
}

[data-testid="stMarkdownContainer"] p.ds-quality-detail,
p.ds-quality-detail,
.ds-quality-detail {
    color: var(--ds-muted) !important;
    font-size: 0.8rem !important;
    line-height: 1.48 !important;
    margin: 0.35rem 0 0 0 !important;
    font-weight: 400 !important;
}

/* Tabs */
[data-baseweb="tab-list"] {
    gap: 0.35rem;
    background: rgba(0, 0, 0, 0.04);
    padding: 0.25rem;
    border-radius: 12px;
    width: fit-content;
    margin-bottom: 1.25rem;
    border-bottom: none !important;
}

[data-baseweb="tab"] {
    border-radius: 9px !important;
    padding: 0.42rem 0.95rem !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    color: var(--ds-muted) !important;
    background: transparent !important;
    border: none !important;
}

[data-baseweb="tab"][aria-selected="true"] {
    background: var(--ds-surface) !important;
    color: var(--ds-text) !important;
    font-weight: 600 !important;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08) !important;
}

[data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Streamlit containers & metrics */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--ds-surface);
    border-color: var(--ds-border) !important;
    border-radius: var(--ds-radius) !important;
    box-shadow: var(--ds-shadow-sm);
    padding: 0.25rem 0.35rem;
}

[data-testid="stMetric"] {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 1rem 1.05rem;
    box-shadow: var(--ds-shadow-sm);
}

[data-testid="stMetricLabel"] p {
    color: var(--ds-subtle);
    font-size: 0.7rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

[data-testid="stMetricValue"] {
    color: var(--ds-text);
    font-size: 1.55rem;
    font-weight: 700;
    letter-spacing: -0.025em;
}

/* Buttons */
.stButton > button,
.stButton button {
    border-radius: 999px;
    border: 1px solid var(--ds-border-strong);
    background: var(--ds-surface);
    color: var(--ds-text);
    font-weight: 500;
    font-size: 0.87rem;
    padding: 0.45rem 1.15rem;
    box-shadow: var(--ds-shadow-sm);
    transition: all 150ms ease;
}

.stButton > button:hover,
.stButton button:hover {
    border-color: var(--ds-accent);
    color: var(--ds-accent);
    background: var(--ds-accent-soft);
}

.stButton > button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {
    background: var(--ds-accent);
    border-color: var(--ds-accent);
    color: #FFFFFF;
    font-weight: 600;
    box-shadow: 0 2px 8px rgba(0, 113, 227, 0.25);
}

.stButton > button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {
    background: var(--ds-accent-strong);
    border-color: var(--ds-accent-strong);
    color: #FFFFFF;
    box-shadow: 0 4px 14px rgba(0, 113, 227, 0.32);
}

[class*="st-key-suggest_"] button {
    border-radius: 12px;
    white-space: normal;
    height: auto;
    min-height: 3rem;
    text-align: left;
    justify-content: flex-start;
    line-height: 1.4;
    padding: 0.65rem 0.9rem;
    font-size: 0.84rem;
}

/* File uploader */
[data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploader"] section {
    background: var(--ds-surface-subtle);
    border: 1.5px dashed rgba(0, 113, 227, 0.30);
    border-radius: 14px;
    padding: 1.35rem 1.15rem;
    transition: border-color 150ms ease, background 150ms ease;
}

[data-testid="stFileUploaderDropzone"]:hover,
[data-testid="stFileUploader"] section:hover {
    border-color: var(--ds-accent);
    background: var(--ds-accent-soft);
}

[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploader"] section button {
    background: var(--ds-accent) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 999px !important;
    font-weight: 600;
    padding: 0.35rem 1rem !important;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    border-radius: 10px;
    border-color: var(--ds-border-strong);
    background: var(--ds-surface);
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Chat */
[data-testid="stChatMessage"] {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 1rem 1.15rem;
    margin-bottom: 0.6rem;
    box-shadow: var(--ds-shadow-sm);
}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: var(--ds-accent-soft);
    border-color: rgba(0, 113, 227, 0.16);
}

[data-testid="stChatInput"] > div {
    border-radius: 14px;
    border-color: var(--ds-border-strong);
    background: var(--ds-surface);
    box-shadow: var(--ds-shadow-sm);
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
@media (max-width: 1024px) {
    .ds-flow-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .ds-feature-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 760px) {
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-top: 2.5rem !important;
    }

    .ds-landing-hero {
        padding: 2rem 0.5rem 1.4rem 0.5rem;
    }

    .ds-flow-grid,
    .ds-feature-grid {
        grid-template-columns: 1fr;
    }

    [data-baseweb="tab-list"] {
        width: 100%;
        flex-wrap: wrap;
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
                <svg width="18" height="18" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="3" y="10" width="3" height="7" rx="1.2" fill="white"/>
                    <rect x="8.5" y="6" width="3" height="11" rx="1.2" fill="white"/>
                    <rect x="14" y="3" width="3" height="14" rx="1.2" fill="white"/>
                </svg>
            </div>
            <div>
                <div class="ds-brand-name">DataScope</div>
                <div class="ds-brand-sub">Analytics Workspace</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero() -> None:
    st.markdown(
        """
        <div class="ds-hero">
            <div class="ds-eyebrow">DataScope Workspace</div>
            <h1 class="ds-hero-title">Understand your data. Ask better questions.</h1>
            <p class="ds-hero-subtitle">Upload a dataset to inspect quality, create clean interactive visualizations, and run grounded natural-language analysis.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def landing_hero() -> None:
    st.markdown(
        """
        <div class="ds-landing-hero">
            <div class="ds-eyebrow-pill">DataScope · AI Data Analytics</div>
            <h1 class="ds-landing-title">Clarity for every dataset.</h1>
            <p class="ds-landing-subtitle">A calm, focused workspace to profile spreadsheets, explore interactive charts, and ask analytical questions in plain English.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def how_it_works_flow() -> None:
    st.markdown(
        """
        <div class="ds-flow-shell" id="how-it-works">
            <div class="ds-flow-header">
                <h2 class="ds-flow-heading">How DataScope works</h2>
                <p class="ds-flow-subheading">Four clear steps from a raw spreadsheet to verified insights — without juggling disconnected tools.</p>
            </div>
            <div class="ds-flow-grid">
                <div class="ds-flow-step">
                    <span class="ds-flow-num">01</span>
                    <div class="ds-flow-title">Upload your file</div>
                    <p class="ds-flow-desc">Drop in a CSV or Excel workbook (up to 25 MB). Multi-sheet workbooks let you pick the exact worksheet you need.</p>
                    <div class="ds-flow-tag">CSV &amp; XLSX · Session isolated</div>
                </div>
                <div class="ds-flow-step">
                    <span class="ds-flow-num">02</span>
                    <div class="ds-flow-title">Auto-profile &amp; store</div>
                    <p class="ds-flow-desc">Columns are cleaned, quality checks run automatically, and your data loads into a temporary read-only DuckDB database.</p>
                    <div class="ds-flow-tag">DuckDB · Quality checks</div>
                </div>
                <div class="ds-flow-step">
                    <span class="ds-flow-num">03</span>
                    <div class="ds-flow-title">Visualize patterns</div>
                    <p class="ds-flow-desc">Switch between bars, lines, scatter plots, histograms, heatmaps, and distributions with validated axes and aggregations.</p>
                    <div class="ds-flow-tag">Altair · Interactive charts</div>
                </div>
                <div class="ds-flow-step">
                    <span class="ds-flow-num">04</span>
                    <div class="ds-flow-title">Ask the AI analyst</div>
                    <p class="ds-flow-desc">Ask questions in natural language. The analyst inspects your schema, executes read-only SQL, and grounds every number in results.</p>
                    <div class="ds-flow-tag">Read-only SQL · Verified answers</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def feature_highlights() -> None:
    st.markdown(
        """
        <div class="ds-feature-grid">
            <div class="ds-feature-card">
                <div class="ds-feature-icon" aria-hidden="true">◎</div>
                <div class="ds-feature-title">Structured Profiling</div>
                <p class="ds-feature-desc">Instant row counts, missing-value gaps, duplicates, column types, and quality indicators neatly separated by tab.</p>
            </div>
            <div class="ds-feature-card">
                <div class="ds-feature-icon" aria-hidden="true">◔</div>
                <div class="ds-feature-title">Focused Visualizations</div>
                <p class="ds-feature-desc">Clean Altair charts with smart grouping, aggregations, and automatic safeguards against overcrowded axes.</p>
            </div>
            <div class="ds-feature-card">
                <div class="ds-feature-icon" aria-hidden="true">✦</div>
                <div class="ds-feature-title">Grounded AI Analysis</div>
                <p class="ds-feature-desc">Every answer comes from read-only DuckDB SQL queries inside your isolated session database — no made-up numbers.</p>
            </div>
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
