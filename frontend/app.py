"""Authenticated Streamlit recruiter dashboard for the ATS API."""

from datetime import date, datetime
import html
import json
import os
import re

import requests
import streamlit as st


st.set_page_config(
    page_title="Advanced Agentic ATS",
    page_icon=":material/track_changes:",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = os.environ.get("ATS_API_URL", "http://127.0.0.1:8000").rstrip("/")


class ApiRequestError(RuntimeError):
    """A sanitized API failure that retains its HTTP status for UI handling."""

    def __init__(self, status_code, message):
        super().__init__(message)
        self.status_code = status_code


def apply_workspace_style(active_nav_key=None):
    """Apply the white SaaS theme, interactive micro-motion, and reduced-motion rules."""
    active_nav_css = ""
    if active_nav_key:
        active_nav_css = f"""
    .st-key-{active_nav_key} button {{
        background: linear-gradient(90deg, #EFF6FF 0%, #F5F3FF 100%) !important;
        color: #1D4ED8 !important;
        border: 1px solid #BFDBFE !important;
        font-weight: 600 !important;
        box-shadow: 0 1px 4px rgba(37, 99, 235, 0.08) !important;
        position: relative;
    }}
    .st-key-{active_nav_key} button::before {{
        content: "";
        position: absolute;
        left: 0;
        top: 6px;
        bottom: 6px;
        width: 3px;
        border-radius: 0 3px 3px 0;
        background: linear-gradient(180deg, #2563EB 0%, #7C3AED 100%);
    }}
    .st-key-{active_nav_key} button:hover {{
        background: linear-gradient(90deg, #DBEAFE 0%, #EDE9FE 100%) !important;
        transform: none !important;
    }}
        """

    st.html(
        f"""<style>
    :root {{
        --ats-bg: #FFFFFF;
        --ats-bg-secondary: #F8FAFC;
        --ats-bg-soft: #F1F5F9;
        --ats-ink: #172033;
        --ats-muted: #64748B;
        --ats-faint: #94A3B8;
        --ats-border: #E2E8F0;
        --ats-blue: #2563EB;
        --ats-violet: #7C3AED;
        --ats-teal: #0D9488;
        --ats-emerald: #059669;
        --ats-amber: #F59E0B;
        --ats-coral: #F43F5E;
        --ats-sky: #0EA5E9;
        --ats-ease: cubic-bezier(0.16, 1, 0.3, 1);
    }}

    .stApp {{
        background: #FFFFFF;
        color: var(--ats-ink);
    }}

    [data-testid="stSidebar"] {{
        background: #FFFFFF;
        border-right: 1px solid var(--ats-border);
    }}

    .ats-ms-icon {{
        font-family: "Material Symbols Rounded", "Material Symbols Outlined", sans-serif;
        font-weight: 400;
        font-style: normal;
        font-size: 20px;
        line-height: 1;
        letter-spacing: normal;
        text-transform: none;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        white-space: nowrap;
        word-wrap: normal;
        direction: ltr;
        -webkit-font-smoothing: antialiased;
        font-variation-settings: "FILL" 0, "wght" 450, "GRAD" 0, "opsz" 24;
        user-select: none;
    }}

    /* Keyframes */
    @keyframes ats-fade-up {{
        from {{ opacity: 0; transform: translateY(10px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes ats-fill {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
    }}
    @keyframes ats-pulse-emerald {{
        0%, 100% {{ box-shadow: 0 0 0 0 rgba(5, 150, 105, 0.36); }}
        50% {{ box-shadow: 0 0 0 5px rgba(5, 150, 105, 0); }}
    }}
    @keyframes ats-shimmer {{
        0% {{ background-position: -200% 0; }}
        100% {{ background-position: 200% 0; }}
    }}

    /* Brand & Sidebar */
    .ats-brand-block {{
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 4px 2px 10px;
        animation: ats-fade-up 380ms var(--ats-ease) both;
    }}
    .ats-brand-emblem {{
        display: grid;
        place-items: center;
        flex: none;
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.22);
    }}
    .ats-brand-title {{
        color: var(--ats-ink);
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.03em;
        line-height: 1.25;
    }}
    .ats-brand-sub {{
        color: var(--ats-muted);
        font-size: 11px;
        font-weight: 500;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-top: 2px;
    }}
    .ats-nav-section-label {{
        color: var(--ats-faint);
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        padding: 8px 4px 4px;
    }}

    .st-key-nav_overview button,
    .st-key-nav_jobs button,
    .st-key-nav_intake button,
    .st-key-nav_candidates button,
    .st-key-nav_governance button {{
        justify-content: flex-start;
        min-height: 2.55rem;
        border-radius: 9px;
        font-size: 14px;
        font-weight: 500;
        color: #334155;
        border: 1px solid transparent;
        transition: background-color 170ms ease, color 170ms ease, transform 170ms ease, border-color 170ms ease, box-shadow 170ms ease;
    }}
    .st-key-nav_overview button:hover,
    .st-key-nav_jobs button:hover,
    .st-key-nav_intake button:hover,
    .st-key-nav_candidates button:hover,
    .st-key-nav_governance button:hover {{
        background: #F8FAFC;
        color: var(--ats-blue);
        border-color: #E2E8F0;
        transform: translateX(3px);
    }}
    {active_nav_css}

    .ats-api-pill {{
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 8px 11px;
        border-radius: 9px;
        border: 1px solid var(--ats-border);
        background: var(--ats-bg-secondary);
        font-size: 12.5px;
        font-weight: 550;
        color: var(--ats-ink);
        margin: 6px 0 10px;
    }}
    .ats-api-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        flex: none;
    }}
    .ats-api-dot--ok {{
        background: var(--ats-emerald);
        animation: ats-pulse-emerald 2.2s infinite;
    }}
    .ats-api-dot--down {{
        background: var(--ats-coral);
    }}

    .ats-user-card {{
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 11px;
        border: 1px solid var(--ats-border);
        border-radius: 11px;
        background: var(--ats-bg-secondary);
        margin-bottom: 10px;
    }}
    .ats-user-avatar {{
        display: grid;
        place-items: center;
        flex: none;
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: linear-gradient(135deg, #EFF6FF 0%, #EDE9FE 100%);
        border: 1px solid #C7D2FE;
        color: #1D4ED8;
        font-size: 12px;
        font-weight: 700;
    }}
    .ats-user-meta {{ min-width: 0; flex: 1; }}
    .ats-user-name {{
        color: var(--ats-ink);
        font-size: 13px;
        font-weight: 600;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .ats-user-email {{
        color: var(--ats-muted);
        font-size: 11.5px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .ats-role-chip {{
        display: inline-block;
        margin-top: 4px;
        padding: 1px 7px;
        border-radius: 999px;
        font-size: 10.5px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .ats-role-chip--admin {{ background: #F5F3FF; color: #6D28D9; border: 1px solid #DDD6FE; }}
    .ats-role-chip--recruiter {{ background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }}

    .st-key-sign_out button {{
        width: 100%;
        border-radius: 9px;
        border-color: var(--ats-border);
        color: #475569;
    }}
    .st-key-sign_out button:hover {{
        border-color: #FECDD3;
        background: #FFF1F2;
        color: #E11D48;
    }}

    /* Login Shell */
    .st-key-login_shell {{
        max-width: 1080px;
        margin: 4vh auto 0;
        animation: ats-fade-up 480ms var(--ats-ease) both;
    }}
    .st-key-login_intro {{
        padding: clamp(1.5rem, 3.2vw, 2.75rem);
        border: 1px solid #DBEAFE;
        border-radius: 14px;
        background: linear-gradient(145deg, #F8FBFF 0%, #FFFFFF 55%, #F5F3FF 100%);
        min-height: 468px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 8px 28px rgba(37, 99, 235, 0.05);
    }}
    .st-key-login_card {{
        padding: clamp(1.5rem, 3vw, 2.5rem);
        border: 1px solid var(--ats-border);
        border-radius: 14px;
        background: #FFFFFF;
        min-height: 468px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        box-shadow: 0 12px 32px rgba(23, 32, 51, 0.06);
    }}
    .ats-login-feature {{
        display: flex;
        align-items: flex-start;
        gap: 12px;
        padding: 11px 13px;
        border-radius: 11px;
        border: 1px solid #E2E8F0;
        background: rgba(255, 255, 255, 0.88);
        margin-bottom: 10px;
        transition: transform 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
    }}
    .ats-login-feature:hover {{
        transform: translateY(-2px);
        border-color: #BFDBFE;
        box-shadow: 0 6px 16px rgba(23, 32, 51, 0.05);
    }}
    .ats-login-feature__icon {{
        display: grid;
        place-items: center;
        flex: none;
        width: 34px;
        height: 34px;
        border-radius: 9px;
    }}
    .ats-login-feature__title {{
        color: var(--ats-ink);
        font-size: 13.5px;
        font-weight: 600;
    }}
    .ats-login-feature__desc {{
        color: var(--ats-muted);
        font-size: 12.5px;
        line-height: 1.45;
        margin-top: 2px;
    }}
    .ats-login-assurance {{
        margin-top: 14px;
        padding-top: 12px;
        border-top: 1px solid #E2E8F0;
        color: var(--ats-muted);
        font-size: 12px;
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
    }}
    .st-key-login_email input,
    .st-key-login_password input {{
        min-height: 2.8rem;
        border-radius: 8px;
        background: #FFFFFF;
    }}
    .st-key-login_submit button {{
        min-height: 2.85rem;
        font-weight: 600;
        border-radius: 8px;
    }}

    /* Page Header & Stage */
    .ats-page-header {{
        display: flex;
        flex-wrap: wrap;
        align-items: flex-end;
        justify-content: space-between;
        gap: 14px;
        padding: 4px 0 16px;
        margin-bottom: 18px;
        border-bottom: 1px solid var(--ats-border);
        animation: ats-fade-up 380ms var(--ats-ease) both;
    }}
    .ats-eyebrow {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 3px 9px;
        border-radius: 999px;
        background: #EFF6FF;
        color: #1D4ED8;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 6px;
    }}
    .ats-page-title {{
        margin: 0;
        color: var(--ats-ink);
        font-size: 26px;
        font-weight: 700;
        letter-spacing: -0.025em;
        line-height: 1.2;
    }}
    .ats-page-subtitle {{
        margin: 4px 0 0;
        color: var(--ats-muted);
        font-size: 14px;
        line-height: 1.45;
    }}
    .ats-header-meta {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px;
    }}
    .ats-meta-pill {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 11px;
        border-radius: 999px;
        border: 1px solid var(--ats-border);
        background: var(--ats-bg-secondary);
        color: #475569;
        font-size: 12.5px;
        font-weight: 500;
    }}
    .ats-meta-pill--accent {{
        background: #F5F3FF;
        border-color: #DDD6FE;
        color: #6D28D9;
    }}
    [class*="st-key-page_stage_"] {{
        animation: ats-fade-up 440ms var(--ats-ease) both;
    }}

    /* Global Button Micro-interactions */
    .stApp button {{
        transition: background-color 180ms ease, color 180ms ease, border-color 180ms ease, transform 180ms ease, box-shadow 180ms ease;
    }}
    .stApp button:hover:not(:disabled) {{
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(23, 32, 51, 0.08);
    }}
    .stApp button:active:not(:disabled) {{
        transform: translateY(0) scale(0.99);
    }}
    .stApp button:focus-visible,
    .stApp input:focus-visible,
    .stApp textarea:focus-visible {{
        outline: 2px solid #60A5FA;
        outline-offset: 2px;
    }}

    /* Responsive KPI Grid */
    .ats-kpi-grid {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 16px;
        margin-bottom: 4px;
    }}
    .ats-kpi-card {{
        --ats-accent: var(--ats-blue);
        position: relative;
        min-height: 142px;
        overflow: hidden;
        padding: 18px 20px 16px;
        border: 1px solid var(--ats-border);
        border-top: 3px solid var(--ats-accent);
        border-radius: 12px;
        background: #FFFFFF;
        box-shadow: 0 2px 10px rgba(23, 32, 51, 0.04);
        color: var(--ats-ink);
        animation: ats-fade-up 420ms var(--ats-ease) both;
        animation-delay: var(--ats-delay, 0ms);
        transition: transform 200ms ease, border-color 200ms ease, box-shadow 200ms ease;
    }}
    .ats-kpi-card:hover {{
        transform: translateY(-3px);
        border-color: color-mix(in srgb, var(--ats-accent) 42%, #E2E8F0);
        box-shadow: 0 12px 24px rgba(23, 32, 51, 0.08);
    }}
    .ats-kpi-card::after {{
        content: "";
        position: absolute;
        width: 112px;
        height: 112px;
        right: -44px;
        bottom: -62px;
        border-radius: 50%;
        background: color-mix(in srgb, var(--ats-accent) 8%, transparent);
        pointer-events: none;
    }}
    .ats-kpi-card--blue {{ --ats-accent: #2563EB; }}
    .ats-kpi-card--violet {{ --ats-accent: #7C3AED; }}
    .ats-kpi-card--teal {{ --ats-accent: #0D9488; }}
    .ats-kpi-card--amber {{ --ats-accent: #F59E0B; }}
    .ats-kpi-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
    }}
    .ats-kpi-label {{
        color: var(--ats-muted);
        font-size: 13px;
        font-weight: 600;
        min-width: 0;
    }}
    .ats-kpi-icon {{
        display: grid;
        place-items: center;
        flex: none;
        width: 38px;
        height: 38px;
        border-radius: 10px;
        color: var(--ats-accent);
        background: color-mix(in srgb, var(--ats-accent) 12%, #FFFFFF);
        transition: transform 200ms ease;
    }}
    .ats-kpi-card:hover .ats-kpi-icon {{
        transform: scale(1.07);
    }}
    .ats-kpi-value {{
        display: block;
        margin-top: 12px;
        color: var(--ats-ink);
        font-size: 31px;
        line-height: 1.05;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.03em;
    }}
    .ats-kpi-description {{
        display: block;
        margin-top: 7px;
        color: var(--ats-faint);
        font-size: 12.5px;
    }}

    /* Cards & Panels */
    .ats-section-card {{
        padding: 16px 18px;
        border: 1px solid var(--ats-border);
        border-radius: 12px;
        background: #FFFFFF;
        box-shadow: 0 2px 8px rgba(23, 32, 51, 0.03);
        animation: ats-fade-up 460ms var(--ats-ease) both;
        transition: border-color 180ms ease, box-shadow 180ms ease;
    }}
    .ats-section-card:hover {{
        border-color: #CBD5E1;
        box-shadow: 0 6px 18px rgba(23, 32, 51, 0.05);
    }}
    .ats-card-head {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        margin-bottom: 12px;
    }}
    .ats-card-title {{
        color: var(--ats-ink);
        font-size: 15px;
        font-weight: 650;
        margin: 0;
    }}
    .ats-card-sub {{
        color: var(--ats-muted);
        font-size: 12.5px;
        margin-top: 2px;
    }}

    /* Status & Category Badges */
    .ats-pill {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 3px 9px;
        border-radius: 999px;
        font-size: 11.5px;
        font-weight: 600;
        line-height: 1.3;
        white-space: nowrap;
    }}
    .ats-pill--blue {{ background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }}
    .ats-pill--violet {{ background: #F5F3FF; color: #6D28D9; border: 1px solid #DDD6FE; }}
    .ats-pill--teal {{ background: #F0FDFA; color: #0F766E; border: 1px solid #99F6E4; }}
    .ats-pill--emerald {{ background: #ECFDF5; color: #047857; border: 1px solid #A7F3D0; }}
    .ats-pill--amber {{ background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; }}
    .ats-pill--coral {{ background: #FFF1F2; color: #BE123C; border: 1px solid #FECDD3; }}
    .ats-pill--sky {{ background: #F0F9FF; color: #0369A1; border: 1px solid #BAE6FD; }}
    .ats-pill--slate {{ background: #F1F5F9; color: #475569; border: 1px solid #CBD5E1; }}

    /* Pipeline Progress Bars */
    .ats-pipeline-row {{
        display: grid;
        grid-template-columns: minmax(82px, 1fr) minmax(60px, 1.85fr) auto;
        align-items: center;
        gap: 10px;
        padding: 7px 6px;
        border-radius: 8px;
        transition: background-color 160ms ease;
    }}
    .ats-pipeline-row:hover {{
        background: #F8FAFC;
    }}
    .ats-pipeline-label-wrap {{
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
    }}
    .ats-pipeline-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        flex: none;
        background: var(--ats-progress-color, var(--ats-blue));
    }}
    .ats-pipeline-label {{
        color: var(--ats-ink);
        font-size: 13px;
        font-weight: 500;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }}
    .ats-pipeline-track {{
        height: 9px;
        overflow: hidden;
        border-radius: 999px;
        background: #F1F5F9;
        border: 1px solid #E2E8F0;
    }}
    .ats-pipeline-fill {{
        display: block;
        width: var(--ats-progress, 0%);
        height: 100%;
        border-radius: inherit;
        background: var(--ats-progress-color, var(--ats-blue));
        transform-origin: left center;
        animation: ats-fill 720ms var(--ats-ease) both;
    }}
    .ats-pipeline-count {{
        color: var(--ats-ink);
        text-align: right;
        font-size: 12.5px;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }}
    .ats-pipeline--completed {{ --ats-progress-color: #059669; }}
    .ats-pipeline--pending {{ --ats-progress-color: #F59E0B; }}
    .ats-pipeline--failed {{ --ats-progress-color: #F43F5E; }}
    .ats-pipeline--other {{ --ats-progress-color: #2563EB; }}

    /* Activity Timeline */
    .ats-timeline {{ padding: 2px 0; }}
    .ats-timeline__item {{
        display: grid;
        grid-template-columns: 30px minmax(0, 1fr);
        gap: 11px;
        min-height: 60px;
        padding: 4px 6px;
        border-radius: 9px;
        animation: ats-fade-up 380ms var(--ats-ease) both;
        animation-delay: calc(var(--ats-index, 0) * 75ms);
        transition: background-color 160ms ease;
    }}
    .ats-timeline__item:hover {{
        background: #F8FAFC;
    }}
    .ats-timeline__rail {{
        display: flex;
        align-items: center;
        flex-direction: column;
        height: 100%;
    }}
    .ats-timeline__node {{
        display: grid;
        place-items: center;
        flex: none;
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background: color-mix(in srgb, var(--ats-event-color, #2563EB) 12%, #FFFFFF);
        color: var(--ats-event-color, #2563EB);
        border: 1px solid color-mix(in srgb, var(--ats-event-color, #2563EB) 28%, #FFFFFF);
    }}
    .ats-timeline__node .ats-ms-icon {{ font-size: 14px; }}
    .ats-timeline__line {{
        width: 1.5px;
        flex: 1;
        min-height: 22px;
        margin-top: 4px;
        background: #E2E8F0;
    }}
    .ats-timeline__item:last-child .ats-timeline__line {{ visibility: hidden; }}
    .ats-timeline__body {{ min-width: 0; padding-bottom: 9px; }}
    .ats-timeline__head {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 7px;
    }}
    .ats-timeline__title {{
        color: var(--ats-ink);
        font-size: 13.5px;
        font-weight: 600;
        line-height: 1.35;
    }}
    .ats-timeline__meta {{
        margin-top: 3px;
        color: var(--ats-muted);
        font-size: 12px;
        line-height: 1.4;
    }}

    /* Ranking Run Feed Row */
    .ats-run-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding: 10px 12px;
        border: 1px solid var(--ats-border);
        border-radius: 10px;
        background: #FFFFFF;
        margin-bottom: 8px;
        transition: border-color 160ms ease, transform 160ms ease, box-shadow 160ms ease;
    }}
    .ats-run-row:hover {{
        border-color: #C7D2FE;
        transform: translateX(2px);
        box-shadow: 0 4px 12px rgba(23, 32, 51, 0.04);
    }}

    /* Upload Dropzone */
    .st-key-resume_upload_panel {{
        padding: 1.3rem 1.4rem;
        border: 2px dashed #93C5FD !important;
        border-radius: 14px !important;
        background: linear-gradient(180deg, #F8FBFF 0%, #FFFFFF 100%) !important;
        transition: border-color 180ms ease, background-color 180ms ease, box-shadow 180ms ease;
    }}
    .st-key-resume_upload_panel:hover {{
        border-color: var(--ats-blue) !important;
        background: #F0F7FF !important;
        box-shadow: 0 8px 22px rgba(37, 99, 235, 0.08);
    }}
    .ats-upload-hero {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 14px;
        margin-bottom: 10px;
    }}
    .ats-upload-icon {{
        display: grid;
        place-items: center;
        flex: none;
        width: 44px;
        height: 44px;
        border-radius: 12px;
        background: #EFF6FF;
        color: var(--ats-blue);
        border: 1px solid #BFDBFE;
    }}

    /* Candidate Screening Card & Score Bars */
    [class*="st-key-candidate_card_"] {{
        border-color: var(--ats-border) !important;
        border-radius: 13px !important;
        background: #FFFFFF;
        box-shadow: 0 3px 12px rgba(23, 32, 51, 0.04);
        animation: ats-fade-up 400ms var(--ats-ease) both;
        transition: transform 190ms ease, box-shadow 190ms ease, border-color 190ms ease;
    }}
    [class*="st-key-candidate_card_"]:hover {{
        transform: translateY(-2px);
        border-color: #CBD5E1 !important;
        box-shadow: 0 10px 24px rgba(23, 32, 51, 0.07);
    }}
    .ats-cand-header {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding-bottom: 10px;
        border-bottom: 1px solid #F1F5F9;
        margin-bottom: 10px;
    }}
    .ats-cand-identity {{
        display: flex;
        align-items: center;
        gap: 11px;
        min-width: 0;
    }}
    .ats-rank-badge {{
        display: grid;
        place-items: center;
        min-width: 36px;
        height: 36px;
        padding: 0 8px;
        border-radius: 10px;
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
        color: #FFFFFF;
        font-size: 13px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
    }}
    .ats-cand-name {{
        color: var(--ats-ink);
        font-size: 17px;
        font-weight: 700;
        line-height: 1.25;
    }}
    .ats-cand-sub {{
        color: var(--ats-muted);
        font-size: 12.5px;
        margin-top: 2px;
    }}
    .ats-score-summary {{
        display: flex;
        align-items: center;
        gap: 10px;
    }}
    .ats-score-box {{
        padding: 7px 13px;
        border-radius: 10px;
        border: 1px solid #DDD6FE;
        background: #F5F3FF;
        text-align: right;
    }}
    .ats-score-box__label {{
        color: #6D28D9;
        font-size: 10.5px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    .ats-score-box__val {{
        color: var(--ats-ink);
        font-size: 20px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        line-height: 1.15;
    }}

    .ats-dim-grid {{
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 10px;
        margin: 10px 0 12px;
    }}
    .ats-dim-card {{
        padding: 10px 11px;
        border: 1px solid var(--ats-border);
        border-radius: 10px;
        background: var(--ats-bg-secondary);
    }}
    .ats-dim-top {{
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 6px;
    }}
    .ats-dim-name {{
        color: var(--ats-muted);
        font-size: 11.5px;
        font-weight: 600;
    }}
    .ats-dim-val {{
        color: var(--ats-ink);
        font-size: 16px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
    }}
    .ats-dim-track {{
        height: 6px;
        border-radius: 999px;
        background: #E2E8F0;
        overflow: hidden;
        margin: 7px 0 5px;
    }}
    .ats-dim-fill {{
        display: block;
        height: 100%;
        border-radius: inherit;
        transform-origin: left center;
        animation: ats-fill 650ms var(--ats-ease) both;
    }}
    .ats-dim-meta {{
        color: var(--ats-faint);
        font-size: 11px;
        font-variant-numeric: tabular-nums;
    }}

    .ats-explanation-box {{
        padding: 10px 13px;
        border-radius: 9px;
        border: 1px solid #E2E8F0;
        border-left: 3px solid var(--ats-violet);
        background: #F8FAFC;
        color: var(--ats-ink);
        font-size: 13.5px;
        line-height: 1.5;
        margin: 8px 0 10px;
    }}

    .ats-evidence-item {{
        padding: 10px 12px;
        border: 1px solid var(--ats-border);
        border-radius: 9px;
        background: #FFFFFF;
        margin-bottom: 8px;
    }}
    .ats-evidence-quote {{
        margin-top: 5px;
        color: #334155;
        font-size: 13px;
        line-height: 1.5;
        white-space: pre-wrap;
        word-break: break-word;
    }}

    /* Job Detail Panel */
    .st-key-job_detail_panel {{
        padding: 1.2rem 1.35rem;
        border: 1px solid var(--ats-border) !important;
        border-radius: 13px !important;
        background: #FFFFFF;
        box-shadow: 0 3px 12px rgba(23, 32, 51, 0.035);
    }}
    .ats-job-desc {{
        padding: 12px 14px;
        border: 1px solid var(--ats-border);
        border-radius: 10px;
        background: #F8FAFC;
        color: #334155;
        font-size: 13.5px;
        line-height: 1.6;
        white-space: pre-wrap;
        margin: 10px 0 12px;
    }}
    .ats-list-box {{
        padding: 11px 14px;
        border: 1px solid var(--ats-border);
        border-radius: 10px;
        background: #FFFFFF;
        height: 100%;
    }}
    .ats-list-box ul {{
        margin: 6px 0 0;
        padding-left: 18px;
        color: #334155;
        font-size: 13.5px;
        line-height: 1.55;
    }}

    /* Trace Stage Strip */
    .ats-trace-strip {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 10px;
        margin-top: 8px;
    }}
    .ats-trace-card {{
        padding: 11px 13px;
        border: 1px solid var(--ats-border);
        border-radius: 10px;
        background: #FFFFFF;
        animation: ats-fade-up 380ms var(--ats-ease) both;
    }}

    /* Responsive Breakpoints */
    @media (max-width: 1180px) {{
        .ats-kpi-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
        .ats-dim-grid {{
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }}
        .ats-trace-strip {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}
    @media (max-width: 900px) {{
        .st-key-login_shell {{ margin-top: 1vh; }}
        .st-key-login_intro, .st-key-login_card {{ min-height: 0; }}
        .ats-kpi-card {{ min-height: 128px; padding: 15px; }}
        .ats-dim-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
    @media (max-width: 560px) {{
        .ats-kpi-grid {{ grid-template-columns: 1fr; }}
        .ats-page-title {{ font-size: 22px; }}
        .ats-kpi-value {{ font-size: 26px; }}
        .ats-pipeline-row {{ grid-template-columns: minmax(76px, 1fr) minmax(56px, 1.4fr) auto; gap: 8px; }}
        .ats-dim-grid {{ grid-template-columns: 1fr; }}
        .ats-trace-strip {{ grid-template-columns: 1fr; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{
            scroll-behavior: auto !important;
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }}
    }}
    </style>""",
        unsafe_allow_javascript=False,
    )


def page_heading(eyebrow, title, description, context_pill=None):
    """Render a refined enterprise SaaS page header."""
    pill_html = ""
    if context_pill:
        pill_html = f'<span class="ats-meta-pill ats-meta-pill--accent">{html.escape(str(context_pill))}</span>'
    today_label = date.today().strftime("%a, %b %d, %Y")
    st.html(
        f"""<header class="ats-page-header">
          <div>
            <div class="ats-eyebrow">{html.escape(eyebrow)}</div>
            <h1 class="ats-page-title">{html.escape(title)}</h1>
            <p class="ats-page-subtitle">{html.escape(description)}</p>
          </div>
          <div class="ats-header-meta">
            {pill_html}
            <span class="ats-meta-pill">{html.escape(today_label)}</span>
          </div>
        </header>"""
    )


def render_kpi_grid(metric_specs):
    """Render all four Overview KPI cards in a responsive grid with rerun-safe count-up."""
    cards_html = []
    for index, (key, label, value, description, tone, icon_name) in enumerate(metric_specs):
        numeric_value = max(0, int(value))
        previous = st.session_state.get(f"_kpi_value_{key}")
        start = 0 if previous is None else int(previous)
        st.session_state[f"_kpi_value_{key}"] = numeric_value
        if start == numeric_value:
            start = numeric_value
        card_id = f"ats-kpi-value-{key}"
        cards_html.append(
            f"""<article class="ats-kpi-card ats-kpi-card--{tone}" role="group"
                aria-label="{html.escape(label)}: {numeric_value}" style="--ats-delay:{index * 75}ms">
              <div class="ats-kpi-top">
                <span class="ats-kpi-label">{html.escape(label)}</span>
                <span class="ats-kpi-icon" aria-hidden="true"><span class="ats-ms-icon">{icon_name}</span></span>
              </div>
              <span class="ats-kpi-value" id="{card_id}" data-countup="1" data-start="{start}" data-end="{numeric_value}">{numeric_value:,}</span>
              <span class="ats-kpi-description">{html.escape(description)}</span>
            </article>"""
        )

    script = """<script>
    (() => {
      const nodes = document.querySelectorAll('.ats-kpi-value[data-countup="1"]');
      const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      nodes.forEach(node => {
        const from = Number(node.dataset.start);
        const to = Number(node.dataset.end);
        if (from === to || reduced) {
          node.textContent = to.toLocaleString();
          node.dataset.animated = "skipped";
          return;
        }
        const duration = 720;
        const began = performance.now();
        node.textContent = from.toLocaleString();
        const step = now => {
          const progress = Math.max(0, Math.min(1, (now - began) / duration));
          const eased = 1 - Math.pow(1 - progress, 3);
          const current = Math.round(from + (to - from) * eased) || 0;
          node.textContent = current.toLocaleString();
          if (progress < 1) {
            requestAnimationFrame(step);
          } else {
            node.textContent = to.toLocaleString();
            node.dataset.animated = "done";
          }
        };
        requestAnimationFrame(step);
      });
    })();
    </script>"""
    st.html(f'<section class="ats-kpi-grid">{"".join(cards_html)}</section>{script}', unsafe_allow_javascript=True)


@st.cache_data(ttl=15, show_spinner=False)
def api_health():
    try:
        response = requests.get(f"{API_URL}/health", timeout=(2, 3))
        return response.ok
    except requests.RequestException:
        return False


def format_timestamp(value):
    """Format API timestamps without failing on legacy or partial values."""
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.astimezone().strftime("%b %d, %Y · %I:%M %p")
    except (TypeError, ValueError):
        return str(value or "Time unavailable")


def format_audit_event(event):
    """Format raw audit action/entity fields into clean human-readable labels without raw IDs."""
    action_raw = str(event.get("action") or "").strip().lower()
    entity_raw = str(event.get("entity_type") or "").strip().lower()
    details = event.get("details") if isinstance(event.get("details"), dict) else {}

    mapping = {
        "ranking_created": ("Candidate ranking completed", "Ranking", "violet", "bar_chart"),
        "human_decision_recorded": ("Recruiter review recorded", "Review", "emerald", "check_circle"),
        "job_updated": ("Role details updated", "Jobs", "blue", "work_outline"),
        "job_requirements_updated": ("Role skill requirements updated", "Jobs", "blue", "checklist"),
        "resume_deleted": ("Candidate record erased", "Privacy", "coral", "security"),
    }
    if action_raw in mapping:
        title, category, tone, icon_name = mapping[action_raw]
    else:
        clean_action = re.sub(r"[^a-z0-9]+", " ", action_raw).strip().capitalize() or "Workspace activity"
        clean_entity = re.sub(r"[^a-z0-9]+", " ", entity_raw).strip().title()
        title = clean_action
        category = clean_entity or "Activity"
        if "rank" in entity_raw:
            tone, icon_name = "violet", "bar_chart"
        elif "job" in entity_raw:
            tone, icon_name = "blue", "work_outline"
        elif "resume" in entity_raw:
            tone, icon_name = "teal", "description"
        else:
            tone, icon_name = "amber", "history"

    summary_parts = []
    if action_raw == "ranking_created" and details.get("candidate_count") is not None:
        count = int(details["candidate_count"])
        summary_parts.append(f"{count} candidate{'s' if count != 1 else ''} scored")
    elif action_raw == "human_decision_recorded" and details.get("decision"):
        decision = str(details["decision"]).replace("_", " ").title()
        summary_parts.append(f"Decision: {decision}")
        if details.get("decision") == "rejected":
            tone, icon_name = "coral", "cancel"
        elif details.get("decision") == "needs_review":
            tone, icon_name = "amber", "schedule"
    elif action_raw == "job_updated" and isinstance(details.get("fields"), list) and details["fields"]:
        fields_text = ", ".join(str(f).replace("_", " ") for f in details["fields"][:4])
        summary_parts.append(f"Updated {fields_text}")
    elif action_raw == "job_requirements_updated" and isinstance(details.get("required_skills"), list):
        summary_parts.append(f"{len(details['required_skills'])} required skills saved")

    return {
        "title": title,
        "category": category,
        "tone": tone,
        "icon": icon_name,
        "detail": " · ".join(summary_parts),
        "timestamp": format_timestamp(event.get("created_at")),
    }


def render_badges(values, *, color):
    if values:
        with st.container(horizontal=True, horizontal_alignment="left", gap="small", wrap=True):
            for value in values:
                st.badge(str(value), color=color)
    else:
        st.caption("None detected" if color == "green" else "None specified")


def safe_model_metadata(value):
    """Redact credential-like registry metadata before it reaches the browser."""
    sensitive = ("token", "secret", "password", "credential", "authorization", "key", "apikey")
    if isinstance(value, dict):
        return {
            key: "[redacted]" if any(marker in str(key).casefold() for marker in sensitive)
            else safe_model_metadata(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [safe_model_metadata(item) for item in value]
    return value


def sanitize_evidence_quote(value):
    """Keep matching evidence useful while removing common contact details."""
    quote = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[email redacted]", str(value))
    return re.sub(r"(?<!\w)\+?\d[\d\s().-]{6,}\d(?!\w)", "[phone redacted]", quote)


def api_request(method, path, *, token=None, **kwargs):
    headers = kwargs.pop("headers", {})
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.request(
            method,
            f"{API_URL}{path}",
            headers=headers,
            timeout=(5, 60),
            **kwargs,
        )
    except requests.exceptions.Timeout as exc:
        raise RuntimeError("The ATS service timed out. Please try again.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError("The ATS API is unavailable. Check the connection and try again.") from exc
    if not response.ok:
        if response.status_code == 401:
            raise ApiRequestError(401, "Email or password is incorrect, or your session has expired.")
        if response.status_code == 403:
            raise ApiRequestError(403, "Your account does not have permission to perform this action.")
        if response.status_code >= 500:
            raise ApiRequestError(response.status_code, "The ATS service encountered an error. Please try again later.")
        try:
            detail = response.json().get("detail", "The request could not be completed.")
        except (ValueError, AttributeError):
            detail = "The request could not be completed."
        raise ApiRequestError(response.status_code, str(detail))
    if not response.content:
        return None
    try:
        return response.json()
    except ValueError as exc:
        raise RuntimeError("The ATS service returned an invalid response.") from exc


def login_panel():
    """Render the white-themed enterprise authentication workspace."""
    with st.container(key="login_shell"):
        brand_col, form_col = st.columns([1.08, 0.92], gap="large", vertical_alignment="center")
        with brand_col.container(key="login_intro"):
            st.html(
                """<div>
                  <div class="ats-brand-block" style="padding-bottom:14px;">
                    <div class="ats-brand-emblem" aria-hidden="true">
                      <span class="ats-ms-icon" style="color:#FFFFFF;font-size:20px;">track_changes</span>
                    </div>
                    <div>
                      <div class="ats-brand-title" style="font-size:15px;">ADVANCED AGENTIC ATS</div>
                      <div class="ats-brand-sub">Recruitment Intelligence Platform</div>
                    </div>
                  </div>
                  <h2 style="margin:6px 0 8px;color:#172033;font-size:23px;font-weight:700;letter-spacing:-0.02em;">
                    Evidence-first candidate evaluation
                  </h2>
                  <p style="margin:0 0 18px;color:#64748B;font-size:14px;line-height:1.55;">
                    Manage open roles, parse multi-format resumes locally, and review transparent candidate rankings with full human oversight.
                  </p>
                  <div class="ats-login-feature">
                    <div class="ats-login-feature__icon" style="background:#EFF6FF;color:#2563EB;">
                      <span class="ats-ms-icon" style="font-size:18px;">work_outline</span>
                    </div>
                    <div>
                      <div class="ats-login-feature__title">Structured role requirements</div>
                      <div class="ats-login-feature__desc">Define required and preferred skills, experience bands, and role status.</div>
                    </div>
                  </div>
                  <div class="ats-login-feature">
                    <div class="ats-login-feature__icon" style="background:#F5F3FF;color:#7C3AED;">
                      <span class="ats-ms-icon" style="font-size:18px;">analytics</span>
                    </div>
                    <div>
                      <div class="ats-login-feature__title">Hybrid retrieval &amp; explainable scoring</div>
                      <div class="ats-login-feature__desc">Inspect BM25, semantic relevance, experience, and resume evidence quotes.</div>
                    </div>
                  </div>
                  <div class="ats-login-feature" style="margin-bottom:0;">
                    <div class="ats-login-feature__icon" style="background:#F0FDFA;color:#0D9488;">
                      <span class="ats-ms-icon" style="font-size:18px;">verified_user</span>
                    </div>
                    <div>
                      <div class="ats-login-feature__title">Human-led governance &amp; audit trail</div>
                      <div class="ats-login-feature__desc">Every screening decision requires recruiter approval and records an audit event.</div>
                    </div>
                  </div>
                </div>
                <div class="ats-login-assurance">
                  <span>&#9679; Local-first parsing</span>
                  <span>&#9679; Deterministic scoring</span>
                  <span>&#9679; JWT protected</span>
                </div>"""
            )
        with form_col.container(key="login_card"):
            st.subheader("Welcome back")
            st.caption("Sign in with your recruiter or administrator credentials.")
            show_password = st.toggle("Show password", key="show_login_password")
            with st.form("login"):
                email = st.text_input("Work email", key="login_email", placeholder="name@company.com")
                password = st.text_input(
                    "Password",
                    type="default" if show_password else "password",
                    key="login_password",
                    placeholder="Enter your password",
                )
                submitted = st.form_submit_button(
                    "Sign in",
                    type="primary",
                    icon=":material/arrow_forward:",
                    width="stretch",
                    key="login_submit",
                )
            if submitted:
                if not email.strip() or not password:
                    st.error("Enter your email and password to continue.", icon=":material/error:")
                else:
                    try:
                        with st.spinner("Verifying your account…"):
                            payload = api_request(
                                "POST",
                                "/api/v1/auth/token",
                                data={"username": email.strip(), "password": password},
                            )
                            identity = api_request("GET", "/api/v1/auth/me", token=payload["access_token"])
                        st.session_state.token = payload["access_token"]
                        st.session_state.user = identity
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc), icon=":material/error:")
            st.caption("Authenticated by the local ATS API · Argon2 & JWT session")


def overview(token):
    identity = st.session_state.get("user") or {}
    full_name = str(identity.get("full_name") or "").strip()
    greeting = f"Welcome back, {full_name.split()[0]}" if full_name else "Hiring overview"
    page_heading(
        "Recruitment intelligence",
        greeting,
        "Live workspace metrics across open roles, resume intake, candidate screening, and audit activity.",
        context_pill="Live API telemetry",
    )
    try:
        summary = api_request("GET", "/api/v1/dashboard/summary", token=token)
        jobs = api_request("GET", "/api/v1/jobs", token=token) or []
        runs = api_request("GET", "/api/v1/rankings?limit=8", token=token) or []
    except Exception as exc:
        st.error(f"Workspace data could not be loaded. {exc}", icon=":material/error:")
        return

    total_candidates = int(summary.get("total_candidates", 0))
    parsed_resumes = int(summary.get("parsed_resumes", 0))
    parse_rate = f"{round((parsed_resumes / total_candidates) * 100)}%" if total_candidates else "0%"

    render_kpi_grid([
        ("kpi_roles", "Open jobs", summary["open_jobs"], f"{len(jobs)} total roles in workspace", "blue", "work_outline"),
        ("kpi_candidates", "Total candidates", total_candidates, "Candidates in searchable pool", "violet", "groups"),
        ("kpi_parsed", "Successfully parsed", parsed_resumes, f"{parse_rate} resume parse completion", "teal", "task_alt"),
        ("kpi_models", "Registered models", summary["registered_models"], "Tracked scoring & retrieval models", "amber", "shield"),
    ])

    st.space("medium")
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        with st.container(border=True, height="stretch", key="pipeline_card"):
            status_counts = summary.get("resume_status_counts", {})
            total_status_count = sum(int(value) for value in status_counts.values())
            st.html(
                f"""<div class="ats-card-head">
                  <div>
                    <div class="ats-card-title">Candidate &amp; resume pipeline</div>
                    <div class="ats-card-sub">Parsing stages across {total_status_count} candidate records</div>
                  </div>
                  <span class="ats-pill ats-pill--teal">{html.escape(parse_rate)} parsed</span>
                </div>"""
            )
            if total_status_count:
                counts = {
                    str(status or "unknown").replace("_", " ").title(): int(count)
                    for status, count in status_counts.items()
                }
                rows_html = []
                chart_items = []
                for label, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
                    status_key = label.casefold()
                    if any(word in status_key for word in ("complete", "parsed", "success")):
                        tone, chart_color = "completed", "#059669"
                    elif any(word in status_key for word in ("fail", "error")):
                        tone, chart_color = "failed", "#F43F5E"
                    elif any(word in status_key for word in ("pending", "process", "review")):
                        tone, chart_color = "pending", "#F59E0B"
                    else:
                        tone, chart_color = "other", "#2563EB"
                    percentage = round(count / total_status_count * 100, 1)
                    rows_html.append(
                        f'<div class="ats-pipeline-row ats-pipeline--{tone}" role="img" '
                        f'aria-label="{html.escape(label)}: {count} of {total_status_count} ({percentage}%)">'
                        f'<span class="ats-pipeline-label-wrap"><span class="ats-pipeline-dot"></span>'
                        f'<span class="ats-pipeline-label">{html.escape(label)}</span></span>'
                        f'<span class="ats-pipeline-track"><span class="ats-pipeline-fill" style="--ats-progress:{percentage}%"></span></span>'
                        f'<span class="ats-pipeline-count">{count} · {percentage:.0f}%</span></div>'
                    )
                    chart_items.append({"name": label, "value": count, "itemStyle": {"color": chart_color}})
                st.html("".join(rows_html))
                st.echarts_chart(
                    {
                        "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
                        "legend": {"bottom": 0, "icon": "circle", "itemWidth": 9, "itemHeight": 9, "textStyle": {"color": "#64748B", "fontSize": 12}},
                        "series": [
                            {
                                "name": "Pipeline status",
                                "type": "pie",
                                "radius": ["48%", "74%"],
                                "center": ["50%", "42%"],
                                "itemStyle": {"borderRadius": 5, "borderColor": "#FFFFFF", "borderWidth": 2},
                                "label": {"show": False},
                                "data": chart_items,
                            }
                        ],
                    },
                    height=175,
                    alt="Donut chart of candidate resume parsing status breakdown",
                )
            else:
                st.markdown(":material/inbox:  **No candidates in the pipeline**")
                st.caption("Upload resumes from Resume intake to track parsing stages and volume.")

    with right:
        with st.container(border=True, height="stretch", key="activity_card"):
            st.html(
                """<div class="ats-card-head">
                  <div>
                    <div class="ats-card-title">Recent activity</div>
                    <div class="ats-card-sub">Audited workspace operations in chronological order</div>
                  </div>
                  <span class="ats-pill ats-pill--violet">Audit feed</span>
                </div>"""
            )
            try:
                events = api_request("GET", "/api/v1/audit?limit=6", token=token) or []
                if events:
                    timeline_items = []
                    for index, event in enumerate(events):
                        formatted = format_audit_event(event)
                        tone = formatted["tone"]
                        detail_html = (
                            f" · {html.escape(formatted['detail'])}" if formatted["detail"] else ""
                        )
                        timeline_items.append(
                            f'<div class="ats-timeline__item" style="--ats-index:{index};--ats-event-color:var(--ats-{tone})">'
                            f'<div class="ats-timeline__rail">'
                            f'<span class="ats-timeline__node" aria-hidden="true"><span class="ats-ms-icon">{formatted["icon"]}</span></span>'
                            f'<span class="ats-timeline__line"></span></div>'
                            f'<div class="ats-timeline__body">'
                            f'<div class="ats-timeline__head">'
                            f'<span class="ats-timeline__title">{html.escape(formatted["title"])}</span>'
                            f'<span class="ats-pill ats-pill--{tone}">{html.escape(formatted["category"])}</span>'
                            f'</div>'
                            f'<div class="ats-timeline__meta">{html.escape(formatted["timestamp"])}{detail_html}</div>'
                            f'</div></div>'
                        )
                    st.html(f'<div class="ats-timeline">{"".join(timeline_items)}</div>')
                else:
                    st.markdown(":material/history:  **No recent activity**")
                    st.caption("Audit events will appear here as recruiters create jobs, rank candidates, and record reviews.")
            except ApiRequestError as exc:
                if exc.status_code == 403:
                    st.markdown(":material/lock:  **Administrator audit feed**")
                    st.caption("Detailed audit events are restricted to administrator accounts. Check Ranking activity below for recent screening runs.")
                else:
                    st.caption(f"Activity feed unavailable: {exc}")
            except Exception:
                st.caption("Activity feed is temporarily unavailable.")

    st.space("small")
    roles_col, runs_col = st.columns([1.15, 1], gap="large")
    with roles_col:
        with st.container(border=True, height="stretch", key="recruitment_overview_card"):
            open_count = sum(1 for j in jobs if j.get("status") == "open")
            draft_count = sum(1 for j in jobs if j.get("status") == "draft")
            closed_count = sum(1 for j in jobs if j.get("status") == "closed")
            st.html(
                f"""<div class="ats-card-head">
                  <div>
                    <div class="ats-card-title">Recruitment overview</div>
                    <div class="ats-card-sub">Role distribution and latest openings</div>
                  </div>
                  <span class="ats-pill ats-pill--blue">{len(jobs)} roles</span>
                </div>"""
            )
            if jobs:
                st.echarts_chart(
                    {
                        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
                        "grid": {"left": 14, "right": 18, "top": 10, "bottom": 22, "containLabel": True},
                        "xAxis": {"type": "value", "minInterval": 1, "splitLine": {"lineStyle": {"color": "#F1F5F9"}}},
                        "yAxis": {"type": "category", "data": ["Closed", "Draft", "Open"], "axisLine": {"lineStyle": {"color": "#E2E8F0"}}, "axisLabel": {"color": "#475569"}},
                        "series": [
                            {
                                "type": "bar",
                                "barWidth": 18,
                                "data": [
                                    {"value": closed_count, "itemStyle": {"color": "#94A3B8", "borderRadius": [0, 6, 6, 0]}},
                                    {"value": draft_count, "itemStyle": {"color": "#F59E0B", "borderRadius": [0, 6, 6, 0]}},
                                    {"value": open_count, "itemStyle": {"color": "#2563EB", "borderRadius": [0, 6, 6, 0]}},
                                ],
                            }
                        ],
                    },
                    height=135,
                    alt="Horizontal bar chart of job counts by open, draft, and closed status",
                )
                st.dataframe(
                    [
                        {
                            "Role": job["title"],
                            "Status": job["status"].title(),
                            "Key skills": ", ".join(job["required_skills"][:4]) or "—",
                        }
                        for job in jobs[:5]
                    ],
                    hide_index=True,
                    height="content",
                    alt="The five most recently created roles with status and key skills",
                )
            else:
                st.markdown(":material/work_outline:  **No roles yet**")
                st.caption("Create your first role from Job management to start building a candidate pipeline.")

    with runs_col:
        with st.container(border=True, height="stretch", key="ranking_activity_card"):
            st.html(
                f"""<div class="ats-card-head">
                  <div>
                    <div class="ats-card-title">Ranking activity</div>
                    <div class="ats-card-sub">Most recent candidate evaluation runs</div>
                  </div>
                  <span class="ats-pill ats-pill--sky">{len(runs)} recent</span>
                </div>"""
            )
            if runs:
                run_rows = []
                for item in runs[:6]:
                    status_text = str(item.get("status") or "unknown").lower()
                    pill_tone = (
                        "emerald"
                        if status_text == "completed"
                        else "coral"
                        if status_text == "failed"
                        else "amber"
                    )
                    run_rows.append(
                        f'<div class="ats-run-row">'
                        f'<div style="min-width:0;">'
                        f'<div style="color:#172033;font-size:13.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">'
                        f'{html.escape(str(item.get("job_title") or "Untitled role"))}</div>'
                        f'<div style="color:#64748B;font-size:12px;margin-top:2px;">{html.escape(format_timestamp(item.get("started_at")))}</div>'
                        f'</div>'
                        f'<span class="ats-pill ats-pill--{pill_tone}">{html.escape(status_text.title())}</span>'
                        f'</div>'
                    )
                st.html("".join(run_rows))
            else:
                st.markdown(":material/bolt:  **No ranking runs yet**")
                st.caption("Run candidate screening from the Candidates page to view evaluation runs here.")


def job_dashboard(token):
    try:
        jobs = api_request("GET", "/api/v1/jobs", token=token) or []
    except Exception as exc:
        st.error(f"Jobs could not be loaded. {exc}", icon=":material/error:")
        return

    open_count = sum(1 for j in jobs if j["status"] == "open")
    draft_count = sum(1 for j in jobs if j["status"] == "draft")
    closed_count = sum(1 for j in jobs if j["status"] == "closed")

    summary_cols = st.columns(4, gap="medium")
    for col, (label, val, tone) in zip(
        summary_cols,
        [
            ("Total roles", len(jobs), "blue"),
            ("Open roles", open_count, "emerald"),
            ("Draft roles", draft_count, "amber"),
            ("Closed roles", closed_count, "slate"),
        ],
    ):
        col.html(
            f'<div class="ats-section-card" style="padding:12px 15px;">'
            f'<div style="display:flex;align-items:center;justify-content:space-between;">'
            f'<span style="color:#64748B;font-size:12.5px;font-weight:600;">{label}</span>'
            f'<span class="ats-pill ats-pill--{tone}">{val}</span>'
            f'</div></div>'
        )

    st.space("small")
    with st.expander("Create a new role", expanded=not bool(jobs), icon=":material/add_circle:"):
        with st.form("create_job"):
            title = st.text_input("Job title", placeholder="Leave blank to extract automatically from description")
            description = st.text_area(
                "Job description",
                height=150,
                max_chars=20000,
                placeholder="Paste the full role summary, technical stack, and qualifications (minimum 30 characters).",
            )
            col_required, col_preferred = st.columns(2)
            required_skills = col_required.text_input(
                "Required skills",
                placeholder="Python, FastAPI, SQL",
                help="Comma-separated; leave blank to use heuristic extraction.",
            )
            preferred_skills = col_preferred.text_input(
                "Preferred skills",
                placeholder="Docker, AWS",
                help="Comma-separated optional criteria.",
            )
            exp_col, education_col = st.columns(2)
            min_experience = exp_col.text_input("Minimum experience (years)", placeholder="Optional, e.g. 2")
            max_experience = exp_col.text_input("Maximum experience (years)", placeholder="Optional, e.g. 5")
            education = education_col.text_area("Education requirements", height=94, help="One item per line.")
            responsibilities = st.text_area("Key responsibilities", height=90, help="One item per line.")
            create = st.form_submit_button("Create role", type="primary", icon=":material/add:")
        if create:
            try:
                payload = {"description": description}
                if title.strip():
                    payload["title"] = title.strip()
                if required_skills.strip():
                    payload["required_skills"] = [item.strip() for item in required_skills.split(",") if item.strip()]
                if preferred_skills.strip():
                    payload["preferred_skills"] = [item.strip() for item in preferred_skills.split(",") if item.strip()]
                if min_experience.strip():
                    payload["min_experience_years"] = float(min_experience)
                if max_experience.strip():
                    payload["max_experience_years"] = float(max_experience)
                for key, value in (("education_requirements", education), ("responsibilities", responsibilities)):
                    if value.strip():
                        payload[key] = [line.strip() for line in value.splitlines() if line.strip()]
                created = api_request("POST", "/api/v1/jobs", token=token, json=payload)
                st.success(f"Created {created['title']} as draft.", icon=":material/check_circle:")
                st.rerun()
            except ValueError:
                st.error("Experience values must be valid numbers of years.", icon=":material/error:")
            except Exception as exc:
                st.error(str(exc), icon=":material/error:")

    if not jobs:
        with st.container(border=True):
            st.markdown(":material/work_outline:  **No roles yet**")
            st.caption("Create a role above. Job requirements are extracted from the description and can be refined before ranking.")
        return

    search_col, filter_col = st.columns([1.6, 1], vertical_alignment="bottom")
    query = search_col.text_input("Search jobs", placeholder="Filter by title or skill…", key="job_search_input")
    status_choice = filter_col.segmented_control(
        "Filter by status",
        ["All", "Open", "Draft", "Closed"],
        default="All",
        key="job_status_segmented",
    )
    status_filter = (status_choice or "All").casefold()

    visible_jobs = [
        job
        for job in jobs
        if (
            not query
            or query.casefold() in job["title"].casefold()
            or any(query.casefold() in skill.casefold() for skill in job["required_skills"])
            or any(query.casefold() in skill.casefold() for skill in job["preferred_skills"])
        )
        and (status_filter == "all" or job["status"].casefold() == status_filter)
    ]

    st.dataframe(
        [
            {
                "ID": job["id"],
                "Title": job["title"],
                "Status": job["status"].title(),
                "Required skills": ", ".join(job["required_skills"][:5]) or "—",
                "Min exp": f"{job['min_experience_years']:g} yrs" if job["min_experience_years"] is not None else "—",
                "Created": format_timestamp(job["created_at"]),
            }
            for job in visible_jobs
        ],
        hide_index=True,
        alt="Saved roles with status, experience, and required skills",
    )
    if not visible_jobs:
        st.info("No roles match the active search or status filter.", icon=":material/filter_list_off:")
        return

    labels = {f"#{job['id']} · {job['title']} ({job['status'].title()})": job for job in visible_jobs}
    selected_job = labels[st.selectbox("Inspect & manage role", list(labels), key="job_details_selection")]
    status_tone = {"open": "emerald", "draft": "amber", "closed": "slate"}.get(selected_job["status"].casefold(), "blue")
    min_exp = selected_job["min_experience_years"]
    max_exp = selected_job["max_experience_years"]
    exp_text = (
        f"{min_exp:g}–{max_exp:g} years"
        if min_exp is not None and max_exp is not None
        else f"{min_exp:g}+ years"
        if min_exp is not None
        else f"Up to {max_exp:g} years"
        if max_exp is not None
        else "Experience not specified"
    )

    with st.container(border=True, key="job_detail_panel"):
        st.html(
            f"""<div class="ats-card-head" style="margin-bottom:8px;">
              <div>
                <h2 style="margin:0;color:#172033;font-size:20px;font-weight:700;">{html.escape(selected_job['title'])}</h2>
                <div style="color:#64748B;font-size:12.5px;margin-top:3px;">
                  Created {html.escape(format_timestamp(selected_job['created_at']))} · {html.escape(exp_text)}
                </div>
              </div>
              <span class="ats-pill ats-pill--{status_tone}">{html.escape(selected_job['status'].title())}</span>
            </div>
            <div class="ats-job-desc">{html.escape(selected_job['description'])}</div>"""
        )

        skill_col, preferred_col = st.columns(2, gap="medium")
        with skill_col:
            st.markdown("**Required skills**")
            render_badges(selected_job["required_skills"], color="blue")
        with preferred_col:
            st.markdown("**Preferred skills**")
            render_badges(selected_job["preferred_skills"], color="violet")

        edu_col, resp_col = st.columns(2, gap="medium")
        edu_items = selected_job.get("education_requirements") or []
        resp_items = selected_job.get("responsibilities") or []
        edu_list_html = (
            "<ul>" + "".join(f"<li>{html.escape(item)}</li>" for item in edu_items) + "</ul>"
            if edu_items
            else '<p style="color:#94A3B8;font-size:13px;margin:6px 0 0;">Not specified</p>'
        )
        resp_list_html = (
            "<ul>" + "".join(f"<li>{html.escape(item)}</li>" for item in resp_items) + "</ul>"
            if resp_items
            else '<p style="color:#94A3B8;font-size:13px;margin:6px 0 0;">Not specified</p>'
        )
        edu_col.html(
            f'<div class="ats-list-box"><strong style="color:#172033;font-size:13.5px;">Education requirements</strong>{edu_list_html}</div>'
        )
        resp_col.html(
            f'<div class="ats-list-box"><strong style="color:#172033;font-size:13.5px;">Key responsibilities</strong>{resp_list_html}</div>'
        )

    with st.expander("Edit role details", icon=":material/edit:"):
        with st.form(f"edit_job_{selected_job['id']}"):
            edit_title = st.text_input("Job title", value=selected_job["title"])
            edit_description = st.text_area("Job description", value=selected_job["description"], height=150)
            left, right = st.columns(2)
            edit_required = left.text_input("Required skills", value=", ".join(selected_job["required_skills"]))
            edit_preferred = right.text_input("Preferred skills", value=", ".join(selected_job["preferred_skills"]))
            exp_left, exp_right, status_box = st.columns(3)
            edit_min = exp_left.text_input(
                "Minimum experience (years)",
                value="" if selected_job["min_experience_years"] is None else str(selected_job["min_experience_years"]),
            )
            edit_max = exp_right.text_input(
                "Maximum experience (years)",
                value="" if selected_job["max_experience_years"] is None else str(selected_job["max_experience_years"]),
            )
            edit_status = status_box.selectbox(
                "Status",
                ["draft", "open", "closed"],
                index=["draft", "open", "closed"].index(selected_job["status"]),
                format_func=lambda s: s.title(),
            )
            edit_education = st.text_area(
                "Education requirements (one per line)",
                value="\n".join(selected_job["education_requirements"]),
                height=80,
            )
            edit_responsibilities = st.text_area(
                "Responsibilities (one per line)",
                value="\n".join(selected_job["responsibilities"]),
                height=90,
            )
            save = st.form_submit_button("Save changes", type="primary", icon=":material/save:")
        if save:
            try:
                payload = {
                    "title": edit_title,
                    "description": edit_description,
                    "required_skills": [item.strip() for item in edit_required.split(",") if item.strip()],
                    "preferred_skills": [item.strip() for item in edit_preferred.split(",") if item.strip()],
                    "education_requirements": [line.strip() for line in edit_education.splitlines() if line.strip()],
                    "responsibilities": [line.strip() for line in edit_responsibilities.splitlines() if line.strip()],
                    "status": edit_status,
                    "min_experience_years": float(edit_min) if edit_min.strip() else None,
                    "max_experience_years": float(edit_max) if edit_max.strip() else None,
                }
                api_request("PATCH", f"/api/v1/jobs/{selected_job['id']}", token=token, json=payload)
                st.success("Role details updated.", icon=":material/check_circle:")
                st.rerun()
            except ValueError:
                st.error("Experience values must be valid numbers of years.", icon=":material/error:")
            except Exception as exc:
                st.error(str(exc), icon=":material/error:")


def upload_panel(token):
    with st.container(border=True, key="resume_upload_panel"):
        st.html(
            """<div class="ats-upload-hero">
              <div class="ats-upload-icon" aria-hidden="true">
                <span class="ats-ms-icon" style="font-size:22px;">cloud_upload</span>
              </div>
              <div style="flex:1;min-width:220px;">
                <div style="color:#172033;font-size:15.5px;font-weight:700;">Upload PDF or DOCX candidate resumes</div>
                <div style="color:#64748B;font-size:13px;margin-top:2px;">
                  Documents are parsed locally with PyMuPDF, python-docx, and Tesseract OCR fallback. Duplicate files are detected by SHA-256 hash.
                </div>
              </div>
              <div style="display:flex;flex-wrap:wrap;gap:6px;">
                <span class="ats-pill ats-pill--blue">PDF &amp; DOCX</span>
                <span class="ats-pill ats-pill--teal">OCR enabled</span>
                <span class="ats-pill ats-pill--slate">Max 10 MB</span>
              </div>
            </div>"""
        )
        files = st.file_uploader(
            "Select resume files",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            help="PDF and DOCX up to 10 MB each. Duplicate content hashes are rejected automatically.",
            key="resume_files",
            label_visibility="collapsed",
        )

    if files:
        st.dataframe(
            [
                {
                    "File": item.name,
                    "Format": (item.name.rsplit(".", 1)[-1] if "." in item.name else "FILE").upper(),
                    "Size": f"{item.size / (1024 * 1024):.2f} MB",
                    "Validation": "Exceeds 10 MB limit" if item.size > 10 * 1024 * 1024 else "Ready to parse",
                }
                for item in files
            ],
            hide_index=True,
            alt="Selected resume filenames, formats, sizes, and upload limit validation status",
        )

    too_large = any(item.size > 10 * 1024 * 1024 for item in (files or []))
    if st.button(
        "Upload and parse resumes",
        disabled=not files or too_large,
        type="primary",
        icon=":material/upload_file:",
        key="upload_resumes",
    ):
        progress = st.progress(0, text="Starting local resume intake…")
        total_files = len(files or [])
        for idx, uploaded in enumerate(files or [], start=1):
            progress.progress((idx - 1) / total_files, text=f"Parsing {uploaded.name} ({idx}/{total_files})…")
            try:
                result = api_request(
                    "POST",
                    "/api/v1/resumes/upload",
                    token=token,
                    files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                )
                resume = result["resume"]
                methods = resume.get("source_methods") or ["local_parser"]
                ocr_used = any("ocr" in str(m).casefold() for m in methods)
                name = resume.get("candidate_name") or "Candidate name not identified"
                conf = float(resume.get("confidence") or 0.0)
                conf_pct = round(conf * 100)
                method_pills = "".join(
                    f'<span class="ats-pill ats-pill--{"violet" if "ocr" in str(m).casefold() else "teal"}">{html.escape(str(m))}</span>'
                    for m in methods
                )
                st.html(
                    f"""<div class="ats-section-card" style="margin-top:8px;border-left:3px solid #059669;">
                      <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;">
                        <div>
                          <div style="color:#172033;font-size:14.5px;font-weight:700;">{html.escape(name)}</div>
                          <div style="color:#64748B;font-size:12.5px;">{html.escape(uploaded.name)} · Resume #{resume['id']}</div>
                        </div>
                        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;">
                          {method_pills}
                          <span class="ats-pill ats-pill--emerald">Parsed · {conf_pct}% confidence</span>
                          {"<span class='ats-pill ats-pill--sky'>OCR fallback</span>" if ocr_used else ""}
                        </div>
                      </div>
                    </div>"""
                )
            except Exception as exc:
                st.error(f"{uploaded.name}: {exc}", icon=":material/error:")
        progress.progress(1.0, text="Intake processing finished.")
    elif too_large:
        st.error("One or more selected files exceed the 10 MB per-file limit.", icon=":material/error:")


def candidate_management(token, role):
    try:
        summary = api_request("GET", "/api/v1/dashboard/summary", token=token)
    except Exception as exc:
        st.error(f"Candidate totals are unavailable. {exc}", icon=":material/error:")
        return

    total = summary["total_candidates"]
    if not total:
        with st.container(border=True, key="candidate_empty_state"):
            st.markdown(":material/person_search:  **No candidate records yet**")
            st.caption("Upload candidate resumes on the Resume intake page to populate the directory.")
        return

    page_size = 100
    pages = max(1, (total + page_size - 1) // page_size)
    current_page = min(int(st.session_state.get("candidate_page", 1)), pages)
    st.session_state["candidate_page"] = max(1, current_page)

    search_col, status_col, page_col = st.columns([2, 1.1, 0.8], vertical_alignment="bottom")
    search = search_col.text_input(
        "Search candidate records",
        placeholder="Candidate name or file name",
        key="candidate_search",
    )
    page = page_col.number_input("Page", min_value=1, max_value=pages, value=current_page, step=1, key="candidate_page")

    try:
        resumes = api_request(
            "GET",
            f"/api/v1/resumes?limit={page_size}&offset={(int(page) - 1) * page_size}",
            token=token,
        )
    except Exception as exc:
        st.error(f"Candidate records could not be loaded. {exc}", icon=":material/error:")
        return

    status_filter = status_col.selectbox(
        "Parsing status",
        ["All statuses", *sorted({item["parsing_status"] for item in resumes})],
        key="candidate_status_filter",
    )
    resumes = [
        item
        for item in resumes
        if (
            not search
            or search.casefold() in (item.get("candidate_name") or "").casefold()
            or search.casefold() in item["file_name"].casefold()
        )
        and (status_filter == "All statuses" or item["parsing_status"] == status_filter)
    ]

    st.caption(
        f"Showing {len(resumes)} matching records on page {int(page)} of {pages} · {total} candidates total · Contact details and raw text omitted for privacy."
    )
    if not resumes:
        st.info("No candidates match these filters.", icon=":material/filter_list_off:")
        return

    st.dataframe(
        [
            {
                "Resume ID": item["id"],
                "Candidate": item["candidate_name"] or "Unidentified",
                "Format": item["file_type"].upper(),
                "Parse status": item["parsing_status"].replace("_", " ").title(),
                "Confidence": f"{float(item['confidence'] or 0.0):.0%}",
                "Received": format_timestamp(item["created_at"]),
            }
            for item in resumes
        ],
        hide_index=True,
        alt="Candidate resume intake records without contact details or resume text",
    )

    if role != "admin":
        st.caption("Permanent candidate deletion is restricted to administrator accounts.")
        return

    with st.expander("Privacy & data deletion (administrator)", icon=":material/delete_forever:"):
        st.warning(
            "Deleting a candidate permanently erases the source file, parsed sections, cached embeddings, and linked ranking results.",
            icon=":material/warning:",
        )
        candidate_map = {
            f"Resume #{item['id']} · {item['candidate_name'] or 'Unidentified candidate'}": item
            for item in resumes
        }
        selected = st.selectbox("Candidate record", list(candidate_map), key="delete_candidate_id")
        target = candidate_map[selected]
        confirm = st.checkbox(
            f"Permanently delete candidate #{target['id']} and associated resume data",
            key=f"confirm_candidate_delete_{target['id']}",
        )
        if st.button("Delete candidate data", disabled=not confirm, type="secondary", icon=":material/delete:"):
            try:
                with st.spinner("Deleting candidate data and linked ranking records…"):
                    deleted = api_request("DELETE", f"/api/v1/resumes/{target['id']}", token=token)
                st.success(
                    f"Candidate #{deleted['resume_id']} deleted. Source file: "
                    f"{deleted['source_file_status']}. Audit event #{deleted['audit_log_id']}.",
                    icon=":material/check_circle:",
                )
                st.rerun()
            except Exception as exc:
                st.error(str(exc), icon=":material/error:")


def candidate_review(token):
    try:
        jobs = api_request("GET", "/api/v1/jobs", token=token)
    except Exception as exc:
        st.error(str(exc), icon=":material/error:")
        return
    if not jobs:
        st.info("Create a job in Job management before ranking candidates.", icon=":material/info:")
        return

    job_by_label = {f"#{job['id']} · {job['title']}": job for job in jobs}
    with st.form("rank", border=True):
        job_col, retrieval_col, rerank_col = st.columns([2, 1, 1], vertical_alignment="bottom")
        selected_label = job_col.selectbox("Target role", list(job_by_label))
        selected_job = job_by_label[selected_label]
        required = selected_job["required_skills"]
        job_col.caption(
            "Required skills: " + (", ".join(required) if required else "none saved — edit this role first")
        )
        retrieval = retrieval_col.selectbox(
            "Retrieval mode",
            ["hybrid", "bm25"],
            help="Hybrid uses BM25 + MiniLM dense embeddings via RRF (requires local model weights). BM25 runs without external model files.",
        )
        rerank = rerank_col.checkbox(
            "Cross-encoder rerank",
            value=(retrieval == "hybrid"),
            help="Reranks top retrieved candidates with local cross-encoder weights.",
        )
        run = st.form_submit_button("Run ranking", type="primary", icon=":material/bolt:")
    if run:
        try:
            job = job_by_label[selected_label]
            with st.spinner("Retrieving and scoring candidates…"):
                payload = api_request(
                    "POST",
                    f"/api/v1/jobs/{job['id']}/rankings",
                    token=token,
                    json={"retrieval_mode": retrieval, "rerank": rerank},
                )
            st.session_state.last_run = payload["run_id"]
            st.session_state.last_results = payload["results"]
            st.success(f"Ranking run #{payload['run_id']} completed.", icon=":material/check_circle:")
        except Exception as exc:
            st.error(str(exc), icon=":material/error:")

    try:
        runs = api_request("GET", "/api/v1/rankings?limit=100", token=token) or []
    except Exception as exc:
        st.warning(f"Ranking history is unavailable. {exc}", icon=":material/warning:")
        runs = []

    results = st.session_state.get("last_results", [])
    selected_run = st.session_state.get("last_run")
    run_details = {}
    if runs:
        run_labels = {
            f"Run #{item['run_id']} · {item['job_title']} · {item['status'].title()} · {format_timestamp(item['started_at'])}": item
            for item in runs
        }
        run_keys = list(run_labels)
        default_index = next(
            (index for index, item in enumerate(run_labels.values()) if item["run_id"] == selected_run),
            0,
        )
        chosen = st.selectbox("Saved ranking run", run_keys, index=default_index, key="ranking_history_choice")
        selected_run = run_labels[chosen]["run_id"]
        try:
            run_details = api_request("GET", f"/api/v1/rankings/{selected_run}", token=token)
            results = run_details["results"]
            st.session_state.last_run = selected_run
            st.session_state.last_results = results
            for result in results:
                saved = result.get("breakdown", {})
                result["weights"] = saved.get("weights", {})
                result["breakdown"] = saved.get("scores", saved)
                result["retrieval_method"] = saved.get("retrieval_method", "recorded in run")
                result["reranker"] = saved.get("reranker")
        except Exception as exc:
            st.error(f"Ranking results could not be loaded. {exc}", icon=":material/error:")
            results = []

    traces = run_details.get("traces", []) if runs and results else []
    if traces:
        with st.expander("Workflow trace · deterministic Python components", icon=":material/account_tree:"):
            st.caption("These stages execute deterministic Python scoring and retrieval logic — not autonomous LLM agents.")
            st.dataframe(
                [
                    {
                        "Component": item["agent"],
                        "Stage": item["state"].replace("_", " ").title(),
                        "Status": item["status"].title(),
                        "Error": "Stage failed; check service logs." if item["status"] == "failed" else "—",
                        "Duration": f"{item['duration_ms']} ms" if item.get("duration_ms") is not None else "—",
                    }
                    for item in traces
                ],
                hide_index=True,
                alt="Execution status and duration for each deterministic ranking workflow component",
            )

    if results:
        st.html(
            f"""<div class="ats-section-card" style="padding:10px 14px;margin:6px 0 12px;background:#F8FAFC;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;">
              <div style="color:#172033;font-size:13px;font-weight:600;">
                Run #{int(st.session_state.last_run)} · {len(results)} ranked candidate{'s' if len(results) != 1 else ''}
              </div>
              <span class="ats-pill ats-pill--amber">Human review required — scores do not auto-reject candidates</span>
            </div>"""
        )

        dimension_meta = [
            ("required_skills", "Required skills", "#2563EB"),
            ("semantic_relevance", "Semantic relevance", "#7C3AED"),
            ("experience_relevance", "Experience", "#0D9488"),
            ("education", "Education", "#0EA5E9"),
            ("preferred_skills", "Preferred skills", "#F59E0B"),
        ]

        for candidate in results:
            with st.container(border=True, key=f"candidate_card_{candidate['result_id']}"):
                name = candidate["candidate_name"] or f"Resume #{candidate['resume_id']}"
                decision = candidate["human_decision"]
                decision_label = decision.replace("_", " ").title()
                decision_tone = {
                    "approved": "emerald",
                    "rejected": "coral",
                    "needs_review": "sky",
                }.get(decision, "amber")
                overall_pct = candidate["score"] * 100
                retrieval_txt = candidate.get("retrieval_method") or "recorded"
                reranker_txt = candidate.get("reranker") or "not used"

                st.html(
                    f"""<div class="ats-cand-header">
                      <div class="ats-cand-identity">
                        <span class="ats-rank-badge">#{candidate['rank']}</span>
                        <div style="min-width:0;">
                          <div class="ats-cand-name">{html.escape(name)}</div>
                          <div class="ats-cand-sub">Retrieval: {html.escape(str(retrieval_txt))} · Reranker: {html.escape(str(reranker_txt))}</div>
                        </div>
                      </div>
                      <div class="ats-score-summary">
                        <span class="ats-pill ats-pill--{decision_tone}">Review: {html.escape(decision_label)}</span>
                        <div class="ats-score-box">
                          <div class="ats-score-box__label">Weighted match</div>
                          <div class="ats-score-box__val">{overall_pct:.1f}%</div>
                        </div>
                      </div>
                    </div>"""
                )

                dim_cards = []
                for dim_key, dim_label, dim_color in dimension_meta:
                    val = candidate["breakdown"].get(dim_key)
                    weight = candidate.get("weights", {}).get(dim_key)
                    pct_num = 0.0 if val is None else round(float(val) * 100, 1)
                    pct_text = "—" if val is None else f"{pct_num:.0f}%"
                    meta_text = (
                        f"Weight {weight * 100:.0f}% · +{float(val) * float(weight) * 100:.1f} pts"
                        if val is not None and weight is not None
                        else f"Weight {weight * 100:.0f}%" if weight is not None else "Not scored"
                    )
                    dim_cards.append(
                        f'<div class="ats-dim-card">'
                        f'<div class="ats-dim-top"><span class="ats-dim-name">{html.escape(dim_label)}</span>'
                        f'<span class="ats-dim-val">{pct_text}</span></div>'
                        f'<div class="ats-dim-track"><span class="ats-dim-fill" style="width:{min(100.0, max(0.0, pct_num))}%;background:{dim_color};"></span></div>'
                        f'<div class="ats-dim-meta">{html.escape(meta_text)}</div>'
                        f'</div>'
                    )
                st.html(f'<div class="ats-dim-grid">{"".join(dim_cards)}</div>')

                matched = candidate.get("matched_required_skills", [])
                missing = candidate.get("missing_required_skills", [])
                skill_col, gap_col = st.columns(2, gap="medium")
                with skill_col:
                    st.markdown("**Matched required skills**")
                    render_badges(matched, color="green")
                with gap_col:
                    st.markdown("**Missing required skills**")
                    render_badges(missing, color="red")

                st.html(
                    f'<div class="ats-explanation-box"><strong>Screening explanation:</strong> {html.escape(str(candidate["explanation"]))}</div>'
                )

                with st.expander("Resume evidence", icon=":material/format_quote:"):
                    quotes = [item for item in candidate["evidence"] if item.get("quote")]
                    if not quotes:
                        st.caption("No matching text evidence was extracted.")
                    else:
                        evidence_html = []
                        for item in quotes:
                            source = item.get("source", {})
                            location = source.get("page_number")
                            section_type = str(item.get("type") or "evidence").replace("_", " ").title()
                            page_pill = (
                                f'<span class="ats-pill ats-pill--slate">Page {html.escape(str(location))}</span>'
                                if location
                                else ""
                            )
                            evidence_html.append(
                                f'<div class="ats-evidence-item">'
                                f'<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">'
                                f'<span class="ats-pill ats-pill--teal">{html.escape(section_type)}</span>{page_pill}'
                                f'</div>'
                                f'<div class="ats-evidence-quote">{html.escape(sanitize_evidence_quote(item["quote"]))}</div>'
                                f'</div>'
                            )
                        st.html("".join(evidence_html))

                with st.form(f"decision_{candidate['result_id']}"):
                    dec_col, comm_col, btn_col = st.columns([1.2, 2.2, 0.9], vertical_alignment="bottom")
                    new_decision = dec_col.selectbox(
                        "Recruiter decision",
                        ["needs_review", "approved", "rejected"],
                        format_func=lambda value: value.replace("_", " ").title(),
                        index={"pending": 0, "needs_review": 0, "approved": 1, "rejected": 2}.get(
                            candidate["human_decision"], 0
                        ),
                        key=f"decision_choice_{candidate['result_id']}",
                    )
                    comments = comm_col.text_input("Review comments", placeholder="Optional rationale for audit log")
                    submit = btn_col.form_submit_button("Record review", icon=":material/check:", type="primary", width="stretch")
                if submit:
                    try:
                        api_request(
                            "POST",
                            f"/api/v1/ranking-results/{candidate['result_id']}/decision",
                            token=token,
                            json={"decision": new_decision, "comments": comments or None},
                        )
                        candidate["human_decision"] = new_decision
                        st.success("Review saved to the audit trail.", icon=":material/check_circle:")
                    except Exception as exc:
                        st.error(str(exc), icon=":material/error:")


def candidates_workspace(token, role):
    subview = st.segmented_control(
        "Candidates workspace view",
        ["Screening & ranking", "Candidate directory"],
        default="Screening & ranking",
        key="candidates_subview",
        label_visibility="collapsed",
    )
    st.space("small")
    if subview == "Candidate directory":
        candidate_management(token, role)
    else:
        candidate_review(token)


def registry_and_audit(token):
    st.html(
        """<div class="ats-section-card" style="padding:11px 15px;margin-bottom:14px;background:#F8FAFC;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;">
          <div style="color:#172033;font-size:13px;font-weight:600;">
            Deterministic governance &amp; observability
          </div>
          <span class="ats-pill ats-pill--blue">Deterministic Python workflow · No autonomous LLM agents</span>
        </div>"""
    )

    st.subheader("Model registry")
    try:
        models = api_request("GET", "/api/v1/models", token=token) or []
        model_search = st.text_input(
            "Search registered models",
            placeholder="Search by name, task, provider, or version…",
            key="model_registry_search",
        )
        models = [
            item
            for item in models
            if not model_search
            or model_search.casefold()
            in " ".join(str(item.get(key, "")) for key in ("name", "version", "task", "provider", "status")).casefold()
        ]
        if models:
            st.dataframe(
                [
                    {
                        "Name": item["name"],
                        "Version": item["version"],
                        "Task": item["task"],
                        "Provider": item["provider"],
                        "Status": item["status"].title(),
                        "Metadata": json.dumps(safe_model_metadata(item["metadata"]), sort_keys=True),
                        "Registered": format_timestamp(item["created_at"]),
                    }
                    for item in models
                ],
                hide_index=True,
                alt="Registered model versions, tasks, status, and redacted metadata",
            )
        else:
            st.caption("No registered models match this search." if model_search else "No model versions have been registered yet.")
    except Exception as exc:
        st.error(f"Model registry could not be loaded. {exc}", icon=":material/error:")

    st.space("small")
    st.subheader("Recent audit events")
    try:
        events = api_request("GET", "/api/v1/audit?limit=500", token=token) or []
        action_options = ["All events", *sorted({item["action"] for item in events})]
        filter_col, search_col = st.columns([1, 2])
        selected_action = filter_col.selectbox(
            "Event type",
            action_options,
            format_func=lambda a: "All events" if a == "All events" else a.replace("_", " ").title(),
            key="audit_event_type_filter",
        )
        event_search = search_col.text_input("Search audit events", placeholder="Entity type or action", key="audit_event_search")
        events = [
            item
            for item in events
            if (selected_action == "All events" or item["action"] == selected_action)
            and (
                not event_search
                or event_search.casefold() in f"{item['action']} {item['entity_type']}".casefold()
            )
        ]
        if events:
            st.dataframe(
                [
                    {
                        "Time": format_timestamp(item["created_at"]),
                        "Event": format_audit_event(item)["title"],
                        "Category": format_audit_event(item)["category"],
                        "Summary": format_audit_event(item)["detail"] or "—",
                        "Entity": item["entity_type"].replace("_", " ").title(),
                    }
                    for item in events
                ],
                hide_index=True,
                alt="Filtered audit event timestamps, titles, categories, and summaries",
            )
        else:
            st.caption("No audit events match these filters.")
    except ApiRequestError as exc:
        if exc.status_code == 403:
            st.info("Audit logs are restricted to administrator accounts.", icon=":material/lock:")
        else:
            st.error(f"Audit logs could not be loaded. {exc}", icon=":material/error:")
    except Exception as exc:
        st.error(f"Audit logs could not be loaded. {exc}", icon=":material/error:")

    st.space("small")
    st.subheader("Ranking workflow traces")
    try:
        runs = api_request("GET", "/api/v1/rankings?limit=100", token=token) or []
        if runs:
            run_labels = {
                f"Run #{item['run_id']} · {item['job_title']} · {format_timestamp(item['started_at'])}": item
                for item in runs
            }
            chosen = st.selectbox("Workflow run", list(run_labels), key="audit_trace_run")
            details = api_request("GET", f"/api/v1/rankings/{run_labels[chosen]['run_id']}", token=token)
            traces = details.get("traces", [])
            st.caption("Each stage represents a deterministic Python pipeline component, not an autonomous LLM agent.")
            if traces:
                stage_cards = []
                for idx, item in enumerate(traces):
                    st_text = str(item.get("status") or "unknown").lower()
                    tone = "emerald" if st_text == "completed" else "coral" if st_text == "failed" else "amber"
                    dur = f"{item['duration_ms']} ms" if item.get("duration_ms") is not None else "—"
                    stage_cards.append(
                        f'<div class="ats-trace-card" style="animation-delay:{idx * 55}ms;">'
                        f'<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">'
                        f'<span style="color:#172033;font-size:13px;font-weight:650;">{html.escape(item["agent"])}</span>'
                        f'<span class="ats-pill ats-pill--{tone}">{html.escape(st_text.title())}</span>'
                        f'</div>'
                        f'<div style="color:#64748B;font-size:12px;margin-top:5px;">'
                        f'Stage: {html.escape(item["state"].replace("_", " ").title())} · {html.escape(dur)}'
                        f'</div></div>'
                    )
                st.html(f'<div class="ats-trace-strip">{"".join(stage_cards)}</div>')
                st.space("small")
                st.dataframe(
                    [
                        {
                            "Component": item["agent"],
                            "Stage": item["state"].replace("_", " ").title(),
                            "Status": item["status"].title(),
                            "Error": "Stage failed; check service logs." if item["status"] == "failed" else "—",
                            "Duration": f"{item['duration_ms']} ms" if item.get("duration_ms") is not None else "—",
                        }
                        for item in traces
                    ],
                    hide_index=True,
                    alt="Deterministic workflow component statuses and execution durations",
                )
            else:
                st.caption("No trace records are available for this run.")
        else:
            st.caption("Ranking execution traces will appear after a ranking run.")
    except Exception as exc:
        st.error(f"Workflow traces could not be loaded. {exc}", icon=":material/error:")


def main():
    pages = [
        ("Overview", "dashboard", "nav_overview", "overview"),
        ("Job management", "work_outline", "nav_jobs", "jobs"),
        ("Resume intake", "upload_file", "nav_intake", "intake"),
        ("Candidates", "groups", "nav_candidates", "candidates"),
        ("Models & audit", "policy", "nav_governance", "governance"),
    ]

    if not st.session_state.get("token"):
        apply_workspace_style(active_nav_key=None)
        login_panel()
        return

    current_page = st.session_state.get("workspace_page", "Overview")
    active_key = next((key for label, _icon, key, _slug in pages if label == current_page), "nav_overview")
    active_slug = next((slug for label, _icon, _key, slug in pages if label == current_page), "overview")
    apply_workspace_style(active_nav_key=active_key)

    identity = st.session_state.get("user", {})
    role = str(identity.get("role", "recruiter")).lower()
    full_name = str(identity.get("full_name") or "").strip()
    email = str(identity.get("email") or "Recruiter")
    display_name = full_name or email.split("@")[0].replace(".", " ").title()
    initials = "".join(part[0].upper() for part in display_name.split()[:2]) or "AT"

    with st.sidebar:
        st.html(
            """<div class="ats-brand-block">
              <div class="ats-brand-emblem" aria-hidden="true">
                <span class="ats-ms-icon" style="color:#FFFFFF;font-size:19px;">track_changes</span>
              </div>
              <div>
                <div class="ats-brand-title">ADVANCED AGENTIC ATS</div>
                <div class="ats-brand-sub">Recruitment Intelligence</div>
              </div>
            </div>
            <div class="ats-nav-section-label">Workspace</div>"""
        )

        for label, icon, key, _slug in pages:
            if st.button(
                label,
                icon=f":material/{icon}:",
                type="tertiary",
                width="stretch",
                key=key,
            ):
                st.session_state.workspace_page = label
                st.rerun()

        st.space("stretch")
        api_connected = api_health()
        dot_cls = "ats-api-dot--ok" if api_connected else "ats-api-dot--down"
        api_label = "API connected" if api_connected else "API unavailable"
        role_cls = "ats-role-chip--admin" if role == "admin" else "ats-role-chip--recruiter"
        st.html(
            f"""<div class="ats-api-pill" role="status" aria-label="API connection: {api_label}">
              <span class="ats-api-dot {dot_cls}" aria-hidden="true"></span>
              <span>{api_label}</span>
            </div>
            <div class="ats-user-card">
              <div class="ats-user-avatar" aria-hidden="true">{html.escape(initials)}</div>
              <div class="ats-user-meta">
                <div class="ats-user-name">{html.escape(display_name)}</div>
                <div class="ats-user-email">{html.escape(email)}</div>
                <span class="ats-role-chip {role_cls}">{html.escape(role.title())}</span>
              </div>
            </div>"""
        )
        if st.button("Sign out", icon=":material/logout:", type="secondary", width="stretch", key="sign_out"):
            st.session_state.clear()
            st.rerun()

    token = st.session_state.token
    with st.container(key=f"page_stage_{active_slug}"):
        if current_page == "Overview":
            overview(token)
        elif current_page == "Job management":
            page_heading(
                "Workspace / Roles",
                "Job management",
                "Create roles, edit structured requirements, and manage opening statuses.",
                context_pill="Role registry",
            )
            job_dashboard(token)
        elif current_page == "Resume intake":
            page_heading(
                "Workspace / Intake",
                "Resume intake",
                "Upload PDF or DOCX candidate resumes for local extraction, OCR fallback, and deduplication.",
                context_pill="Local parser",
            )
            upload_panel(token)
        elif current_page == "Candidates":
            page_heading(
                "Workspace / Screening",
                "Candidate screening & records",
                "Run explainable hybrid retrieval rankings, inspect evidence quotes, and record human review decisions.",
                context_pill="Human-in-the-loop",
            )
            candidates_workspace(token, role)
        elif current_page == "Models & audit":
            page_heading(
                "Workspace / Governance",
                "Models & audit",
                "Inspect registered model versions, filtered audit events, and deterministic workflow traces.",
                context_pill="Governance",
            )
            registry_and_audit(token)


if __name__ == "__main__":
    main()
