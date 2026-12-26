"""Visual theme (Electric Green & Off-White + Dark Mode), 120Hz motion, skeletons, and HTML helpers."""

from __future__ import annotations

import base64
import html
from pathlib import Path

import streamlit as st

_LIGHT_VARS = """
    --ds-bg: #F6F9F6;
    --ds-bg-grid: rgba(0, 200, 83, 0.045);
    --ds-surface: #FFFFFF;
    --ds-surface-subtle: #F0F5F1;
    --ds-surface-elevated: #FFFFFF;
    --ds-border: rgba(15, 31, 22, 0.09);
    --ds-border-strong: rgba(15, 31, 22, 0.16);
    --ds-text: #0C1A12;
    --ds-muted: #4B6053;
    --ds-subtle: #6F8577;
    --ds-accent: #00B84D;
    --ds-accent-bright: #00E676;
    --ds-accent-strong: #00943E;
    --ds-accent-soft: rgba(0, 200, 83, 0.11);
    --ds-accent-ring: rgba(0, 200, 83, 0.28);
    --ds-accent-contrast: #06210F;
    --ds-success: #0F8A3D;
    --ds-success-soft: rgba(15, 138, 61, 0.10);
    --ds-warning: #A16207;
    --ds-warning-soft: rgba(161, 98, 7, 0.11);
    --ds-danger: #B91C1C;
    --ds-danger-soft: rgba(185, 28, 28, 0.10);
    --ds-header-bg: rgba(246, 249, 246, 0.84);
    --ds-sidebar-bg: rgba(255, 255, 255, 0.94);
    --ds-code-bg: #0E1B14;
    --ds-code-text: #D7F5E3;
    --ds-shimmer-a: #EBF1EC;
    --ds-shimmer-b: #F7FBF8;
    --ds-shadow-sm: 0 1px 2px rgba(8, 28, 16, 0.045);
    --ds-shadow-md: 0 6px 24px rgba(8, 28, 16, 0.065), 0 1px 3px rgba(8, 28, 16, 0.04);
    --ds-shadow-lg: 0 16px 48px rgba(0, 200, 83, 0.10), 0 4px 12px rgba(8, 28, 16, 0.05);
"""

_DARK_VARS = """
    --ds-bg: #09110D;
    --ds-bg-grid: rgba(0, 230, 118, 0.04);
    --ds-surface: #101A14;
    --ds-surface-subtle: #16231B;
    --ds-surface-elevated: #142019;
    --ds-border: rgba(210, 245, 222, 0.10);
    --ds-border-strong: rgba(210, 245, 222, 0.20);
    --ds-text: #EBF6EF;
    --ds-muted: #9CB5A5;
    --ds-subtle: #73907D;
    --ds-accent: #00E676;
    --ds-accent-bright: #69F0AE;
    --ds-accent-strong: #00C853;
    --ds-accent-soft: rgba(0, 230, 118, 0.13);
    --ds-accent-ring: rgba(0, 230, 118, 0.34);
    --ds-accent-contrast: #06140C;
    --ds-success: #4ADE80;
    --ds-success-soft: rgba(74, 222, 128, 0.14);
    --ds-warning: #FBBF24;
    --ds-warning-soft: rgba(251, 191, 36, 0.14);
    --ds-danger: #F87171;
    --ds-danger-soft: rgba(248, 113, 113, 0.14);
    --ds-header-bg: rgba(9, 17, 13, 0.86);
    --ds-sidebar-bg: rgba(13, 22, 17, 0.96);
    --ds-code-bg: #060C09;
    --ds-code-text: #C8F7DC;
    --ds-shimmer-a: #15211A;
    --ds-shimmer-b: #1E3026;
    --ds-shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.35);
    --ds-shadow-md: 0 8px 28px rgba(0, 0, 0, 0.42);
    --ds-shadow-lg: 0 18px 54px rgba(0, 230, 118, 0.10), 0 6px 18px rgba(0, 0, 0, 0.45);
"""

_BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --ds-radius: 16px;
    --ds-radius-sm: 10px;
    --ds-ease: cubic-bezier(0.22, 1, 0.36, 1);
    --ds-dur-fast: 140ms;
    --ds-dur-med: 240ms;
    --ds-dur-page: 320ms;
    __VARS__
}

@keyframes ds-page-in {
    0% { opacity: 0.01; transform: translate3d(0, 8px, 0); }
    100% { opacity: 1; transform: translate3d(0, 0, 0); }
}

@keyframes ds-pulse-dot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.28); opacity: 0.72; }
}

@keyframes ds-shimmer {
    0% { background-position: -220% 0; }
    100% { background-position: 220% 0; }
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    color: var(--ds-text);
}

.stApp {
    background-color: var(--ds-bg);
    background-image:
        linear-gradient(to right, var(--ds-bg-grid) 1px, transparent 1px),
        linear-gradient(to bottom, var(--ds-bg-grid) 1px, transparent 1px);
    background-size: 40px 40px;
    color: var(--ds-text);
    transition: background-color 220ms var(--ds-ease), color 220ms var(--ds-ease);
}

.block-container {
    max-width: 1220px;
    padding-top: 2.35rem;
    padding-bottom: 4.5rem;
    padding-left: 2rem;
    padding-right: 2rem;
    animation: ds-page-in var(--ds-dur-page) var(--ds-ease);
    will-change: transform, opacity;
}

#MainMenu, footer { visibility: hidden; }
[data-testid="stAppDeployButton"] { display: none !important; }

[data-testid="stHeader"] {
    background: var(--ds-header-bg);
    backdrop-filter: saturate(180%) blur(18px);
    -webkit-backdrop-filter: saturate(180%) blur(18px);
    border-bottom: 1px solid var(--ds-border);
}

h1, h2, h3, h4, p, label, span {
    color: var(--ds-text);
}

/* Loading skeleton (prevents layout shift) */
.ds-skeleton-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    margin: 0.75rem 0;
}

.ds-skeleton-card {
    height: 112px;
    border-radius: var(--ds-radius);
    background: linear-gradient(
        90deg,
        var(--ds-shimmer-a) 25%,
        var(--ds-shimmer-b) 50%,
        var(--ds-shimmer-a) 75%
    );
    background-size: 200% 100%;
    animation: ds-shimmer 1.35s var(--ds-ease) infinite;
    border: 1px solid var(--ds-border);
}

/* Landing page (distinct spreadsheet-meets-command-center aesthetic) */
.ds-landing-shell,
.st-key-landing_hero_card {
    position: relative;
    padding: 3.1rem 2rem 2.4rem 2rem;
    border-radius: 26px;
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    box-shadow: var(--ds-shadow-lg);
    overflow: hidden;
    text-align: center;
    margin-bottom: 1.5rem;
}

.ds-landing-shell::before,
.st-key-landing_hero_card::before {
    content: "";
    position: absolute;
    inset: 0 0 auto 0;
    height: 4px;
    background: linear-gradient(90deg, #00C853 0%, #00E676 50%, #059669 100%);
}

.st-key-landing_hero_card .ds-landing-shell {
    padding: 0;
    border-radius: 0;
    background: transparent;
    border: none;
    box-shadow: none;
    overflow: visible;
    margin-bottom: 1.25rem;
}

.st-key-landing_hero_card .ds-landing-shell::before {
    display: none;
}

.ds-eyebrow-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.34rem 0.9rem;
    border-radius: 999px;
    background: var(--ds-accent-soft);
    border: 1px solid var(--ds-accent-ring);
    color: var(--ds-accent-strong);
    font-size: 0.73rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1.15rem;
}

.ds-live-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--ds-accent);
    box-shadow: 0 0 10px var(--ds-accent);
    animation: ds-pulse-dot 2s ease-in-out infinite;
}

.ds-landing-title {
    font-size: clamp(2.25rem, 4.6vw, 3.65rem) !important;
    font-weight: 800 !important;
    line-height: 1.05 !important;
    letter-spacing: -0.045em !important;
    margin: 0 auto 1rem auto !important;
    max-width: 820px;
    color: var(--ds-text) !important;
}

.ds-accent-word {
    color: var(--ds-accent) !important;
}

.ds-landing-subtitle {
    color: var(--ds-muted) !important;
    font-size: clamp(1rem, 1.45vw, 1.18rem) !important;
    line-height: 1.58 !important;
    max-width: 650px;
    margin: 0 auto !important;
    font-weight: 400 !important;
}

.ds-stat-strip {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.9rem;
    margin: 1.85rem auto 0.2rem auto;
    max-width: 840px;
}

.ds-stat-cell {
    background: transparent;
    border: none;
    border-radius: 0;
    box-shadow: none;
    padding: 0.45rem 0.75rem;
    text-align: center;
}

.ds-stat-val {
    font-size: 1.1rem;
    font-weight: 800;
    color: var(--ds-accent-strong);
    letter-spacing: -0.02em;
}

.ds-stat-lbl {
    font-size: 0.72rem;
    color: var(--ds-muted);
    font-weight: 500;
    margin-top: 0.12rem;
}

.ds-video-eyebrow {
    text-align: center;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ds-accent-strong);
    margin: 0.35rem 0 0.7rem 0;
}

.ds-video-shell {
    max-width: 960px;
    margin: 0 auto 1.6rem auto;
    border-radius: 24px;
    border: 1px solid var(--ds-border);
    box-shadow: var(--ds-shadow-lg);
    overflow: hidden;
    background: var(--ds-surface);
    line-height: 0;
}

.ds-walkthrough-video {
    width: 100%;
    height: auto;
    display: block;
    pointer-events: none;
}

/* Workspace Hero */
.ds-hero { padding: 0.5rem 0 1.25rem 0; }

.ds-eyebrow {
    color: var(--ds-accent);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

h1.ds-hero-title, .ds-hero-title {
    font-size: clamp(1.65rem, 2.5vw, 2.25rem) !important;
    font-weight: 800 !important;
    line-height: 1.12 !important;
    letter-spacing: -0.035em !important;
    margin: 0.3rem 0 0.45rem 0 !important;
    color: var(--ds-text) !important;
}

p.ds-hero-subtitle, .ds-hero-subtitle {
    color: var(--ds-muted) !important;
    font-size: 0.96rem !important;
    line-height: 1.55 !important;
    max-width: 680px;
    margin: 0 !important;
}

h2.ds-section-title, .ds-section-title {
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    line-height: 1.28 !important;
    letter-spacing: -0.02em !important;
    color: var(--ds-text) !important;
    margin: 0 !important;
}

p.ds-section-subtitle, .ds-section-subtitle {
    color: var(--ds-muted) !important;
    font-size: 0.87rem !important;
    line-height: 1.5 !important;
    margin: 0.26rem 0 0 0 !important;
}

p.ds-note, .ds-note {
    color: var(--ds-subtle) !important;
    font-size: 0.78rem !important;
    line-height: 1.5 !important;
    margin: 0.35rem 0 0 0 !important;
}

.ds-mono {
    font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.76rem;
}

.ds-spacer-sm { height: 0.65rem; }
.ds-spacer-md { height: 1.25rem; }
.ds-spacer-lg { height: 2rem; }

/* How it works workflow */
.ds-flow-shell {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: 22px;
    padding: 1.75rem;
    box-shadow: var(--ds-shadow-md);
    margin: 1rem 0 1.6rem 0;
    animation: ds-page-in var(--ds-dur-med) var(--ds-ease);
}

.ds-flow-header { text-align: center; margin-bottom: 1.4rem; }
.ds-flow-heading { font-size: 1.32rem !important; font-weight: 800 !important; letter-spacing: -0.025em; margin: 0; }
.ds-flow-subheading { font-size: 0.9rem !important; color: var(--ds-muted); margin: 0.35rem auto 0 auto; max-width: 560px; }

.ds-flow-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
}

.ds-flow-step {
    background: var(--ds-surface-subtle);
    border: 1px solid var(--ds-border);
    border-radius: 15px;
    padding: 1.25rem 1.15rem;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    min-height: 185px;
    transition: transform var(--ds-dur-med) var(--ds-ease), box-shadow var(--ds-dur-med) var(--ds-ease), border-color var(--ds-dur-med) var(--ds-ease);
    will-change: transform;
}

.ds-flow-step:hover {
    transform: translate3d(0, -4px, 0);
    box-shadow: var(--ds-shadow-md);
    border-color: var(--ds-accent);
}

.ds-flow-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    border-radius: 10px;
    background: var(--ds-accent);
    color: var(--ds-accent-contrast);
    font-size: 0.78rem;
    font-weight: 800;
}

.ds-flow-title { font-size: 0.96rem !important; font-weight: 700; color: var(--ds-text); }
.ds-flow-desc { font-size: 0.82rem !important; line-height: 1.5; color: var(--ds-muted); margin: 0; }
.ds-flow-tag { margin-top: auto; padding-top: 0.45rem; font-size: 0.7rem !important; font-weight: 700; color: var(--ds-accent-strong); }

.ds-feature-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1.1rem;
    margin: 1rem 0 0.75rem 0;
}

.ds-feature-card {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 1.4rem 1.3rem;
    box-shadow: var(--ds-shadow-sm);
    min-height: 158px;
    transition: transform var(--ds-dur-med) var(--ds-ease), box-shadow var(--ds-dur-med) var(--ds-ease), border-color var(--ds-dur-med) var(--ds-ease);
    will-change: transform;
}

.ds-feature-card:hover {
    transform: translate3d(0, -3px, 0);
    box-shadow: var(--ds-shadow-md);
    border-color: var(--ds-accent-ring);
}

.ds-feature-icon {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: var(--ds-accent-soft);
    color: var(--ds-accent-strong);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.8rem;
    font-size: 1.08rem;
    font-weight: 700;
}

.ds-feature-title { font-size: 0.98rem !important; font-weight: 700; color: var(--ds-text); margin-bottom: 0.35rem; }
.ds-feature-desc { font-size: 0.84rem !important; line-height: 1.52; color: var(--ds-muted); margin: 0; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--ds-sidebar-bg);
    backdrop-filter: saturate(180%) blur(20px);
    -webkit-backdrop-filter: saturate(180%) blur(20px);
    border-right: 1px solid var(--ds-border);
}

[data-testid="stSidebar"] > div:first-child { padding-top: 1.3rem; }

.ds-brand { display: flex; align-items: center; gap: 0.72rem; padding: 0.1rem 0 0.55rem 0; }

.ds-brand-mark {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: linear-gradient(145deg, #00C853 0%, #00943E 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 38px;
    box-shadow: 0 4px 14px rgba(0, 200, 83, 0.34);
}

.ds-brand-name { font-size: 1.05rem; font-weight: 800; letter-spacing: -0.03em; color: var(--ds-text); line-height: 1.15; }
.ds-brand-sub { font-size: 0.71rem !important; color: var(--ds-subtle) !important; margin-top: 0.08rem; }

.ds-sidebar-label {
    color: var(--ds-subtle);
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin: 0.9rem 0 0.3rem 0;
}

.ds-divider { height: 1px; background: var(--ds-border); margin: 1rem 0 0.75rem 0; border: 0; }

[data-testid="stSidebar"] [role="radiogroup"] { gap: 0.14rem; }

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.44rem 0.65rem;
    border-radius: 10px;
    width: 100%;
    margin: 0;
    transition: background var(--ds-dur-fast) var(--ds-ease), transform var(--ds-dur-fast) var(--ds-ease);
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: var(--ds-accent-soft);
    transform: translate3d(2px, 0, 0);
}

[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: var(--ds-accent-soft);
    border-left: 3px solid var(--ds-accent);
}

[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 0.87rem;
    font-weight: 600;
    color: var(--ds-text);
}

.ds-status-card {
    background: var(--ds-surface-subtle);
    border: 1px solid var(--ds-border);
    border-radius: 12px;
    padding: 0.72rem 0.82rem;
    margin-bottom: 0.5rem;
}

.ds-status-row { display: flex; align-items: center; justify-content: space-between; gap: 0.4rem; flex-wrap: wrap; }
.ds-status-title { font-size: 0.82rem !important; font-weight: 700; color: var(--ds-text); word-break: break-word; }
.ds-meta { color: var(--ds-muted) !important; font-size: 0.74rem !important; line-height: 1.48 !important; word-break: break-word; }

/* Badges & Chips */
.ds-badge {
    display: inline-flex;
    align-items: center;
    padding: 0.16rem 0.56rem;
    border-radius: 999px;
    font-size: 0.67rem !important;
    font-weight: 700;
    line-height: 1.35;
    border: 1px solid transparent;
    white-space: nowrap;
}

.ds-badge--neutral { background: var(--ds-surface-subtle); color: var(--ds-muted); border-color: var(--ds-border); }
.ds-badge--accent { background: var(--ds-accent-soft); color: var(--ds-accent-strong); border-color: var(--ds-accent-ring); }
.ds-badge--good { background: var(--ds-success-soft); color: var(--ds-success); border-color: rgba(15, 138, 61, 0.25); }
.ds-badge--warning { background: var(--ds-warning-soft); color: var(--ds-warning); border-color: rgba(161, 98, 7, 0.25); }
.ds-badge--issue { background: var(--ds-danger-soft); color: var(--ds-danger); border-color: rgba(185, 28, 28, 0.25); }

.ds-chip-row { display: flex; flex-wrap: wrap; gap: 0.42rem; margin: 0.65rem 0 0.35rem 0; }
.ds-chip {
    display: inline-flex;
    align-items: center;
    padding: 0.24rem 0.62rem;
    border-radius: 999px;
    background: var(--ds-surface-subtle);
    border: 1px solid var(--ds-border);
    color: var(--ds-muted);
    font-size: 0.72rem !important;
    font-weight: 600;
}

/* Dataset strip */
.ds-dataset-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.48rem 0.72rem;
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-left: 3px solid var(--ds-accent);
    border-radius: 12px;
    padding: 0.68rem 1rem;
    margin: 0.7rem 0 1.25rem 0;
    box-shadow: var(--ds-shadow-sm);
}

.ds-dataset-name { font-weight: 700; font-size: 0.88rem !important; color: var(--ds-text); }
.ds-dataset-meta { color: var(--ds-muted); font-size: 0.8rem !important; }

.ds-detail-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 0.9rem 1.2rem;
    margin: 0.8rem 0 0.45rem 0;
}

.ds-detail-label { color: var(--ds-subtle); font-size: 0.68rem !important; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; }
.ds-detail-value { color: var(--ds-text); font-size: 0.9rem !important; font-weight: 700; margin-top: 0.14rem; }

/* Banners & Quality */
.ds-banner { border-radius: 13px; padding: 0.82rem 1rem; margin: 0.7rem 0 0.95rem 0; border: 1px solid transparent; }
.ds-banner--good { background: var(--ds-success-soft); border-color: rgba(15, 138, 61, 0.25); }
.ds-banner--warning { background: var(--ds-warning-soft); border-color: rgba(161, 98, 7, 0.28); }
.ds-banner--issue { background: var(--ds-danger-soft); border-color: rgba(185, 28, 28, 0.25); }
.ds-banner-title { font-size: 0.88rem !important; font-weight: 700; color: var(--ds-text); }
.ds-banner-detail { font-size: 0.8rem !important; color: var(--ds-muted); margin-top: 0.15rem; }

.ds-quality-head { display: flex; align-items: center; gap: 0.48rem; }
.ds-dot { width: 8px; height: 8px; border-radius: 50%; flex: 0 0 8px; }
.ds-dot--good { background: #00C853; }
.ds-dot--warning { background: #D97706; }
.ds-dot--issue { background: #DC2626; }
.ds-quality-label { font-size: 0.87rem !important; font-weight: 700; color: var(--ds-text); }
.ds-quality-detail { color: var(--ds-muted) !important; font-size: 0.8rem !important; line-height: 1.48 !important; margin: 0.3rem 0 0 0 !important; }

/* Tabs */
[data-baseweb="tab-list"] {
    gap: 0.32rem;
    background: var(--ds-surface-subtle);
    padding: 0.25rem;
    border-radius: 12px;
    width: fit-content;
    margin-bottom: 1.15rem;
    border: 1px solid var(--ds-border);
}

[data-baseweb="tab"] {
    border-radius: 9px !important;
    padding: 0.4rem 0.9rem !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
    color: var(--ds-muted) !important;
    background: transparent !important;
    border: none !important;
    transition: background var(--ds-dur-fast) var(--ds-ease), color var(--ds-dur-fast) var(--ds-ease);
}

[data-baseweb="tab"][aria-selected="true"] {
    background: var(--ds-surface) !important;
    color: var(--ds-accent-strong) !important;
    box-shadow: var(--ds-shadow-sm) !important;
}

[data-baseweb="tab-highlight"] { display: none !important; }

/* Containers & Metrics */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--ds-surface);
    border-color: var(--ds-border) !important;
    border-radius: var(--ds-radius) !important;
    box-shadow: var(--ds-shadow-sm);
    transition: border-color var(--ds-dur-med) var(--ds-ease), box-shadow var(--ds-dur-med) var(--ds-ease);
}

[data-testid="stMetric"] {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 0.95rem 1rem;
    box-shadow: var(--ds-shadow-sm);
    min-height: 92px;
    transition: transform var(--ds-dur-fast) var(--ds-ease), border-color var(--ds-dur-fast) var(--ds-ease);
}

[data-testid="stMetric"]:hover {
    transform: translate3d(0, -2px, 0);
    border-color: var(--ds-accent-ring);
}

[data-testid="stMetricLabel"] p {
    color: var(--ds-subtle) !important;
    font-size: 0.69rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}

[data-testid="stMetricValue"] {
    color: var(--ds-text) !important;
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.025em;
}

/* Buttons (120Hz buttery micro-interactions) */
.stButton > button, .stDownloadButton > button {
    border-radius: 999px;
    border: 1px solid var(--ds-border-strong);
    background: var(--ds-surface);
    color: var(--ds-text);
    font-weight: 600;
    font-size: 0.86rem;
    padding: 0.45rem 1.15rem;
    box-shadow: var(--ds-shadow-sm);
    transition: transform var(--ds-dur-fast) var(--ds-ease), background var(--ds-dur-fast) var(--ds-ease), border-color var(--ds-dur-fast) var(--ds-ease), box-shadow var(--ds-dur-fast) var(--ds-ease);
    will-change: transform;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: var(--ds-accent);
    color: var(--ds-accent-strong);
    background: var(--ds-accent-soft);
    transform: translate3d(0, -1px, 0);
}

.stButton > button:active, .stDownloadButton > button:active {
    transform: translate3d(0, 0, 0) scale(0.985);
}

.stButton > button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #00C853 0%, #00A846 100%) !important;
    border-color: #00B84D !important;
    color: #06210F !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 16px rgba(0, 200, 83, 0.30) !important;
}

.stButton > button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #00E676 0%, #00C853 100%) !important;
    border-color: #00E676 !important;
    color: #04190B !important;
    box-shadow: 0 6px 22px rgba(0, 200, 83, 0.40) !important;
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

/* File Uploader */
[data-testid="stFileUploaderDropzone"], [data-testid="stFileUploader"] section {
    background: var(--ds-surface-subtle);
    border: 1.5px dashed var(--ds-accent-ring);
    border-radius: 14px;
    padding: 1.25rem 1.1rem;
    transition: border-color var(--ds-dur-fast) var(--ds-ease), background var(--ds-dur-fast) var(--ds-ease);
}

[data-testid="stFileUploaderDropzone"]:hover, [data-testid="stFileUploader"] section:hover {
    border-color: var(--ds-accent);
    background: var(--ds-accent-soft);
}

/* Inputs */
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
    border-radius: 10px;
    border-color: var(--ds-border-strong);
    background: var(--ds-surface);
    color: var(--ds-text);
}

/* Chat */
[data-testid="stChatMessage"] {
    background: var(--ds-surface);
    border: 1px solid var(--ds-border);
    border-radius: var(--ds-radius);
    padding: 1rem 1.15rem;
    margin-bottom: 0.6rem;
    box-shadow: var(--ds-shadow-sm);
    animation: ds-page-in var(--ds-dur-med) var(--ds-ease);
}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: var(--ds-accent-soft);
    border-color: var(--ds-accent-ring);
}

/* Focus */
button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible, [role="radio"]:focus-visible {
    outline: 2px solid var(--ds-accent) !important;
    outline-offset: 2px !important;
}

@media (max-width: 1024px) {
    .ds-flow-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ds-feature-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ds-stat-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 760px) {
    .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
    .ds-landing-shell, .st-key-landing_hero_card { padding: 2rem 1.1rem 1.6rem 1.1rem; }
    .st-key-landing_hero_card .ds-landing-shell { padding: 0; }
    .ds-flow-grid, .ds-feature-grid, .ds-stat-strip, .ds-skeleton-grid { grid-template-columns: 1fr; }
    [data-baseweb="tab-list"] { width: 100%; flex-wrap: wrap; }
}
"""


def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def inject_theme(dark_mode: bool = False) -> None:
    vars_css = _DARK_VARS if dark_mode else _LIGHT_VARS
    css = _BASE_CSS.replace("__VARS__", vars_css)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_skeleton(cards: int = 3) -> None:
    """Render shimmer placeholder cards to prevent layout shifts during loads."""
    items = "".join('<div class="ds-skeleton-card"></div>' for _ in range(cards))
    st.markdown(f'<div class="ds-skeleton-grid">{items}</div>', unsafe_allow_html=True)


def brand() -> None:
    st.markdown(
        """
        <div class="ds-brand">
            <div class="ds-brand-mark" aria-hidden="true">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="3" y="13" width="4" height="8" rx="1.4" fill="#06210F"/>
                    <rect x="10" y="8" width="4" height="13" rx="1.4" fill="#06210F"/>
                    <rect x="17" y="3" width="4" height="18" rx="1.4" fill="#06210F"/>
                </svg>
            </div>
            <div>
                <div class="ds-brand-name">DataScope</div>
                <div class="ds-brand-sub">AI Spreadsheet &amp; SQL Studio</div>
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
            <h1 class="ds-hero-title">Command your data with spreadsheet speed &amp; SQL rigor.</h1>
            <p class="ds-hero-subtitle">Profile multiple datasets, clean and transform columns live, build customizable charts, and inspect every SQL query the AI analyst executes.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def landing_hero() -> None:
    st.markdown(
        """
        <div class="ds-landing-shell">
            <div class="ds-eyebrow-pill"><span class="ds-live-dot"></span>DataScope 2.0 · AI Analytics Workspace</div>
            <h1 class="ds-landing-title">Spreadsheets meet <span class="ds-accent-word">electric</span> SQL intelligence.</h1>
            <p class="ds-landing-subtitle">Go from raw CSV and Excel workbooks to cleaned pipelines, interactive visualizations, cross-dataset DuckDB JOINs, and transparent AI-backed insights — all in one ultra-smooth workspace.</p>
            <div class="ds-stat-strip">
                <div class="ds-stat-cell"><div class="ds-stat-val">Multi-CSV</div><div class="ds-stat-lbl">JOIN &amp; Compare Tables</div></div>
                <div class="ds-stat-cell"><div class="ds-stat-val">Live Prep</div><div class="ds-stat-lbl">Clean, Filter &amp; Transform</div></div>
                <div class="ds-stat-cell"><div class="ds-stat-val">100% Open</div><div class="ds-stat-lbl">Editable SQL &amp; Traces</div></div>
                <div class="ds-stat-cell"><div class="ds-stat-val">1-Click Export</div><div class="ds-stat-lbl">CSV, HTML, JSON, SVG/PNG</div></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def _walkthrough_video_b64() -> str:
    video_path = Path(__file__).resolve().parent / "assets" / "walkthrough.mp4"
    if not video_path.is_file():
        return ""
    return base64.b64encode(video_path.read_bytes()).decode("ascii")


def walkthrough_video_section() -> None:
    """Render the centered, endlessly looping 15s how-it-works walkthrough video."""
    video_b64 = _walkthrough_video_b64()
    if not video_b64:
        return
    st.markdown(
        f"""
        <div class="ds-video-eyebrow">See DataScope in action · 15s walkthrough</div>
        <div class="ds-video-shell">
            <video class="ds-walkthrough-video" autoplay loop muted playsinline preload="auto" disablepictureinpicture>
                <source src="data:video/mp4;base64,{video_b64}" type="video/mp4" />
            </video>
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
                <p class="ds-flow-subheading">A transparent 4-stage pipeline from raw files to verified, exportable insights.</p>
            </div>
            <div class="ds-flow-grid">
                <div class="ds-flow-step">
                    <span class="ds-flow-num">01</span>
                    <div class="ds-flow-title">Load one or more files</div>
                    <p class="ds-flow-desc">Upload CSV/XLSX workbooks or start instantly with the bundled multi-table demo dataset (Orders + Customers).</p>
                    <div class="ds-flow-tag">CSV &amp; XLSX · Multi-Dataset</div>
                </div>
                <div class="ds-flow-step">
                    <span class="ds-flow-num">02</span>
                    <div class="ds-flow-title">Profile &amp; prep live</div>
                    <p class="ds-flow-desc">Spot missing cells and duplicates, impute nulls, filter rows, cast types, and engineer computed columns in real time.</p>
                    <div class="ds-flow-tag">Data Prep · Real-time Preview</div>
                </div>
                <div class="ds-flow-step">
                    <span class="ds-flow-num">03</span>
                    <div class="ds-flow-title">Visualize &amp; export</div>
                    <p class="ds-flow-desc">Customize palettes, sort order, aggregations, and labels. Export charts as interactive HTML, JSON, SVG, PNG, or CSV.</p>
                    <div class="ds-flow-tag">Altair · Export Suite</div>
                </div>
                <div class="ds-flow-step">
                    <span class="ds-flow-num">04</span>
                    <div class="ds-flow-title">Inspectable AI Analyst</div>
                    <p class="ds-flow-desc">Ask plain-English questions backed by read-only DuckDB SQL. Inspect the reasoning trace, edit SQL live, and re-run safely.</p>
                    <div class="ds-flow-tag">Read-only SQL · Full Transparency</div>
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
                <div class="ds-feature-icon" aria-hidden="true">⊞</div>
                <div class="ds-feature-title">Interactive Data Prep</div>
                <p class="ds-feature-desc">Select, rename, impute, deduplicate, filter, type-cast, and create computed features with live preview before syncing to DuckDB.</p>
            </div>
            <div class="ds-feature-card">
                <div class="ds-feature-icon" aria-hidden="true">⌘</div>
                <div class="ds-feature-title">Transparent SQL Inspector</div>
                <p class="ds-feature-desc">Toggle SQL &amp; thought process on every answer, edit queries right inside the workspace, execute read-only SQL, and export CSVs.</p>
            </div>
            <div class="ds-feature-card">
                <div class="ds-feature-icon" aria-hidden="true">◈</div>
                <div class="ds-feature-title">Saveable Workspaces</div>
                <p class="ds-feature-desc">Bundle datasets, conversation history, chart preferences, and theme into portable workspace files to resume anytime.</p>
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
