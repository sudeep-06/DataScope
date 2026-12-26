"""Minimal standalone landing page (/) for DataScope.

Displays only:
1. Primary "Launch Workspace →" button above the video.
2. Existing looping walkthrough video centered prominently.
3. Short subtle tagline immediately below the video.
"""

from __future__ import annotations

from collections.abc import Callable

import streamlit as st

from datascope import theme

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
.block-container {
    max-width: 1040px !important;
    padding-top: 2.2rem !important;
    padding-bottom: 2.2rem !important;
}
.ds-landing-cta-wrap {
    margin-bottom: 1.15rem;
}
.ds-landing-minimal-tagline {
    text-align: center;
    color: var(--ds-muted);
    font-size: 0.96rem;
    font-weight: 500;
    letter-spacing: -0.01em;
    line-height: 1.5;
    margin: -0.35rem auto 0 auto;
    max-width: 620px;
}
.ds-video-eyebrow {
    display: none !important;
}
.ds-video-shell {
    max-width: 960px;
    margin: 0 auto 1.15rem auto;
}
</style>
"""


def render(on_launch: Callable[[], None] | None = None) -> None:
    """Render the minimal landing page (button -> walkthrough video -> tagline)."""
    st.markdown(_LANDING_ONLY_CSS, unsafe_allow_html=True)

    _, cta_col, _ = st.columns([2.2, 2.0, 2.2])
    with cta_col:
        st.markdown('<div class="ds-landing-cta-wrap">', unsafe_allow_html=True)
        clicked = st.button(
            "Launch Workspace →",
            key="landing_launch_workspace_btn",
            type="primary",
            width="stretch",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if clicked:
        st.session_state["entered_workspace"] = True
        if on_launch is not None:
            on_launch()

    theme.walkthrough_video_section()

    st.markdown(
        f'<p class="ds-landing-minimal-tagline">{theme.escape(TAGLINE)}</p>',
        unsafe_allow_html=True,
    )
