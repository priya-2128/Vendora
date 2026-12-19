"""
ui_components.py
Design system & reusable UI components for the Smart Sales Insight System.

60:30:10 Editorial Executive Colour System:
  - 60% Off-White (#F5F2ED)     : Primary backgrounds, dashboard canvas & content surfaces
  - 30% Charcoal Black (#18191A): Navigation rail, headings, typography & structured sections
  - 10% Earthy Brown (#87482D)  : Primary CTAs, active states, highlights & important alerts
"""

from __future__ import annotations

import html
import streamlit as st

# ── 60:30:10 Core Palette Tokens ──────────────────────────────────────────────
CANVAS_BG         = "#F5F2ED"   # 60% — Warm off-white primary canvas
SURFACE           = "#FFFFFF"   # Elevated card surface on off-white canvas
SURFACE_ALT       = "#FAF8F5"   # Secondary plot/card interior
SURFACE_STONE     = "#EAE4DB"   # Subtle warm stone tint for chips/wells
BORDER            = "#DDD6CA"   # Hairline card & divider border
BORDER_STRONG     = "#C5BCB0"   # Hover / focus border

CHARCOAL          = "#18191A"   # 30% — Navigation, headings, structured dark panels
CHARCOAL_ALT      = "#222426"   # Elevated inner panel inside charcoal sections
CHARCOAL_BORDER   = "#303236"   # Subtle border inside dark charcoal sections

ACCENT            = "#87482D"   # 10% — Earthy Brown CTAs, active states, highlights, alerts
ACCENT_HOVER      = "#6E3821"   # Darker earthy brown for button hover
ACCENT_LT         = "#B86B49"   # Soft terracotta accent for dark-surface readability
ACCENT_TINT       = "#F4E8E2"   # Light warm tint wash for highlights & important alerts

TEXT              = "#18191A"   # Primary copy & headings on off-white
TEXT_SUB          = "#494640"   # Secondary readable copy on off-white
TEXT_MUTE         = "#6B665F"   # Muted captions & metadata (WCAG AA on #F5F2ED)
TEXT_ON_DARK      = "#F5F2ED"   # Primary text on charcoal sections
TEXT_ON_DARK_MUTE = "#ABA49A"   # Muted label text on charcoal sections

# ── Harmonized Semantic Tokens ────────────────────────────────────────────────
CRITICAL          = "#87482D"   # Earthy Brown signature for important/critical alerts
DANGER            = "#9A3423"   # Deep terracotta crimson for negative metric deltas
WARNING           = "#B3741E"   # Warm amber ochre for warning alerts
WARNING_TINT      = "#FBF3E4"
SUCCESS           = "#2D6A4F"   # Deep botanical sage for positive indicators
SUCCESS_TINT      = "#EAF3EE"
INFO_COL          = "#3D5A80"   # Muted slate blue for neutral info

# ── Legacy Constant Aliases (backwards compatibility) ─────────────────────────
BG        = CANVAS_BG
OFF_WHITE = CANVAS_BG
GREY1     = SURFACE
GREY2     = BORDER
GREY3     = BORDER_STRONG


def _esc(val: object) -> str:
    return html.escape(str(val))


def _html(markup: str) -> str:
    """Strip leading whitespace per line so Streamlit Markdown never parses HTML as a code block."""
    return "\n".join(line.strip() for line in markup.strip().splitlines() if line.strip())


def inject_global_css() -> None:
    """Inject cohesive global typography, 60:30:10 palette, and component styling."""
    st.markdown(
        _html(
            f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

    :root {{
        --ssi-canvas: {CANVAS_BG};
        --ssi-surface: {SURFACE};
        --ssi-surface-alt: {SURFACE_ALT};
        --ssi-stone: {SURFACE_STONE};
        --ssi-border: {BORDER};
        --ssi-charcoal: {CHARCOAL};
        --ssi-charcoal-alt: {CHARCOAL_ALT};
        --ssi-accent: {ACCENT};
        --ssi-accent-hover: {ACCENT_HOVER};
        --ssi-accent-lt: {ACCENT_LT};
        --ssi-accent-tint: {ACCENT_TINT};
        --ssi-text: {TEXT};
        --ssi-text-mute: {TEXT_MUTE};
    }}

    /* ── 60% Primary Off-White Canvas ───────────────────────────── */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
        background-color: {CANVAS_BG};
        color: {TEXT};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    [data-testid="stMain"] .block-container {{
        max-width: 1400px;
        padding-top: 3.8rem !important;
        padding-bottom: 3rem;
        padding-left: 2.25rem;
        padding-right: 2.25rem;
    }}

    /* ── Top Toolbar ────────────────────────────────────────────── */
    header[data-testid="stHeader"] {{
        background-color: rgba(245, 242, 237, 0.92);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid {BORDER};
    }}

    [data-testid="stSidebarCollapsedControl"] button {{
        background-color: {CHARCOAL} !important;
        color: {TEXT_ON_DARK} !important;
        border-radius: 8px !important;
    }}

    /* ── 30% Charcoal Black Sidebar Navigation Rail ─────────────── */
    section[data-testid="stSidebar"] {{
        background-color: {CHARCOAL} !important;
        border-right: 1px solid {CHARCOAL_BORDER};
    }}

    section[data-testid="stSidebar"] > div:first-child {{
        background-color: {CHARCOAL} !important;
        padding-top: 0.5rem;
    }}

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {{
        color: {TEXT_ON_DARK};
    }}

    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label,
    section[data-testid="stSidebar"] .stFileUploader label {{
        color: {TEXT_ON_DARK_MUTE} !important;
        font-size: 0.69rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }}

    section[data-testid="stSidebar"] hr {{
        border-color: {CHARCOAL_BORDER} !important;
        margin: 0.95rem 0 !important;
    }}

    /* Sidebar Navigation Items (st-key-nav_*) */
    section[data-testid="stSidebar"] [class*="st-key-nav_"] {{
        margin-bottom: 2px;
    }}

    section[data-testid="stSidebar"] [class*="st-key-nav_"] button {{
        justify-content: flex-start !important;
        text-align: left !important;
        width: 100% !important;
        padding: 0.54rem 0.85rem !important;
        border-radius: 8px !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.86rem !important;
        line-height: 1.25 !important;
        transition: all 0.16s ease !important;
        box-shadow: none !important;
    }}

    section[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="tertiary"] {{
        background: transparent !important;
        color: #CBC4BA !important;
        border: 1px solid transparent !important;
        border-left: 3px solid transparent !important;
        font-weight: 500 !important;
    }}

    section[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="tertiary"]:hover {{
        background-color: {CHARCOAL_ALT} !important;
        color: {TEXT_ON_DARK} !important;
    }}

    section[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] {{
        background: linear-gradient(90deg, rgba(135, 72, 45, 0.30) 0%, rgba(135, 72, 45, 0.10) 100%) !important;
        color: {TEXT_ON_DARK} !important;
        border: 1px solid rgba(135, 72, 45, 0.48) !important;
        border-left: 3.5px solid {ACCENT} !important;
        font-weight: 600 !important;
    }}

    section[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] [data-testid="stIconMaterial"] {{
        color: {ACCENT_LT} !important;
    }}

    /* Sidebar secondary buttons */
    section[data-testid="stSidebar"] button[kind="secondary"] {{
        background-color: {CHARCOAL_ALT} !important;
        color: {TEXT_ON_DARK} !important;
        border: 1px solid {CHARCOAL_BORDER} !important;
        border-radius: 8px !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
    }}

    section[data-testid="stSidebar"] button[kind="secondary"]:hover {{
        border-color: {ACCENT_LT} !important;
        background-color: #2A2C2F !important;
    }}

    /* Sidebar file uploader */
    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
        background-color: {CHARCOAL_ALT} !important;
        border: 1.5px dashed #3E4045 !important;
        border-radius: 10px !important;
        padding: 0.85rem !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]:hover {{
        border-color: {ACCENT_LT} !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small,
    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] span {{
        color: {TEXT_ON_DARK_MUTE} !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {{
        background-color: #2D3033 !important;
        color: {TEXT_ON_DARK} !important;
        border: 1px solid #44474C !important;
    }}

    /* ── Headings & Typography (30% Charcoal Black) ─────────────── */
    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4 {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: {CHARCOAL} !important;
        letter-spacing: -0.02em;
    }}

    /* ── 10% Earthy Brown Primary CTA Buttons ───────────────────── */
    .stButton > button[kind="primary"] {{
        background-color: {ACCENT} !important;
        color: {TEXT_ON_DARK} !important;
        border: 1px solid {ACCENT} !important;
        border-radius: 8px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        letter-spacing: 0.02em;
        padding: 0.55rem 1.15rem !important;
        box-shadow: 0 2px 6px rgba(135, 72, 45, 0.20) !important;
        transition: all 0.16s ease !important;
    }}

    .stButton > button[kind="primary"]:hover {{
        background-color: {ACCENT_HOVER} !important;
        border-color: {ACCENT_HOVER} !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(135, 72, 45, 0.26) !important;
    }}

    .stButton > button[kind="primary"]:active {{
        transform: translateY(0px);
    }}

    [data-testid="stMain"] .stButton > button[kind="secondary"] {{
        background-color: {SURFACE} !important;
        color: {CHARCOAL} !important;
        border: 1px solid {BORDER_STRONG} !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.84rem !important;
        padding: 0.52rem 1.1rem !important;
        transition: all 0.16s ease !important;
    }}

    [data-testid="stMain"] .stButton > button[kind="secondary"]:hover {{
        border-color: {ACCENT} !important;
        color: {ACCENT} !important;
        background-color: {ACCENT_TINT} !important;
    }}

    /* Download buttons */
    .stDownloadButton > button {{
        background-color: {SURFACE} !important;
        color: {ACCENT} !important;
        border: 1.5px solid {ACCENT} !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.84rem !important;
        padding: 0.52rem 1.15rem !important;
        transition: all 0.16s ease !important;
    }}

    .stDownloadButton > button:hover {{
        background-color: {ACCENT} !important;
        color: {TEXT_ON_DARK} !important;
    }}

    /* ── Elevated Dashboard Containers ──────────────────────────── */
    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {SURFACE};
        border: 1px solid {BORDER} !important;
        border-radius: 12px !important;
        box-shadow: 0 1px 4px rgba(24, 25, 26, 0.04);
    }}

    /* Native st.metric refinement */
    [data-testid="metric-container"] {{
        background-color: {SURFACE};
        border: 1px solid {BORDER};
        border-top: 3px solid {CHARCOAL};
        border-radius: 11px;
        padding: 15px 18px;
        box-shadow: 0 1px 3px rgba(24, 25, 26, 0.03);
    }}

    [data-testid="metric-container"] label {{
        color: {TEXT_MUTE} !important;
        font-size: 0.70rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }}

    [data-testid="metric-container"] [data-testid="stMetricValue"] {{
        color: {CHARCOAL} !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-variant-numeric: tabular-nums;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
    }}

    /* ── Tabs ───────────────────────────────────────────────────── */
    [data-testid="stTabs"] [role="tablist"] {{
        gap: 6px;
        border-bottom: 1px solid {BORDER};
        margin-bottom: 0.75rem;
    }}

    [data-testid="stTabs"] button[role="tab"] {{
        background: transparent !important;
        color: {TEXT_MUTE} !important;
        border: none !important;
        border-bottom: 2.5px solid transparent !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.87rem !important;
        font-weight: 500 !important;
        padding: 10px 18px !important;
        border-radius: 0 !important;
        transition: color 0.16s, border-color 0.16s;
    }}

    [data-testid="stTabs"] button[role="tab"]:hover {{
        color: {CHARCOAL} !important;
    }}

    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
        color: {ACCENT} !important;
        border-bottom: 2.5px solid {ACCENT} !important;
        font-weight: 600 !important;
    }}

    /* ── DataFrames / Tables ────────────────────────────────────── */
    [data-testid="stDataFrame"] {{
        border: 1px solid {BORDER};
        border-radius: 10px;
        overflow: hidden;
        background-color: {SURFACE};
    }}

    /* ── Main Canvas File Uploader ──────────────────────────────── */
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] {{
        background-color: {SURFACE_ALT} !important;
        border: 1.5px dashed {BORDER_STRONG} !important;
        border-radius: 12px !important;
        padding: 1.4rem !important;
    }}

    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"]:hover {{
        border-color: {ACCENT} !important;
        background-color: {SURFACE} !important;
    }}

    /* ── Expanders ──────────────────────────────────────────────── */
    [data-testid="stMain"] details {{
        background-color: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 4px 14px;
    }}

    [data-testid="stMain"] summary {{
        color: {CHARCOAL};
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 600;
        font-size: 0.92rem;
    }}

    hr {{
        border-color: {BORDER};
        margin: 1.35rem 0;
    }}

    /* ── Scrollbar ──────────────────────────────────────────────── */
    ::-webkit-scrollbar {{ width: 7px; height: 7px; }}
    ::-webkit-scrollbar-track {{ background: {CANVAS_BG}; }}
    ::-webkit-scrollbar-thumb {{ background: {BORDER_STRONG}; border-radius: 4px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: {ACCENT}; }}

    /* Top Context Bar */
    .ssi-context-bar {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        background-color: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 9px 16px;
        margin-bottom: 14px;
        font-size: 0.78rem;
        color: {TEXT_SUB};
    }}
    .ssi-ctx-left {{
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
    }}
    .ssi-ctx-crumb {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        color: {CHARCOAL};
        letter-spacing: -0.01em;
    }}
    .ssi-ctx-sep {{ color: {BORDER_STRONG}; }}
    .ssi-ctx-pill {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        background-color: {SURFACE_STONE};
        color: {CHARCOAL};
        border-radius: 999px;
        padding: 3px 10px;
        font-weight: 500;
        font-size: 0.73rem;
        font-variant-numeric: tabular-nums;
    }}
    .ssi-ctx-pill-accent {{
        background-color: {ACCENT_TINT};
        color: {ACCENT};
        border: 1px solid rgba(135, 72, 45, 0.25);
        font-weight: 600;
    }}
    .ssi-ctx-pill-dark {{
        background-color: {CHARCOAL};
        color: {TEXT_ON_DARK};
        font-weight: 600;
    }}

    /* Charcoal Black Executive Hero (30% Structural Anchor) */
    .ssi-hero {{
        background: linear-gradient(135deg, {CHARCOAL} 0%, #222325 100%);
        border: 1px solid {CHARCOAL_BORDER};
        border-radius: 14px;
        padding: 24px 28px;
        margin-bottom: 22px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 18px;
        box-shadow: 0 8px 24px rgba(24, 25, 26, 0.10);
    }}
    .ssi-hero-eyebrow {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.69rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: {ACCENT_LT};
        margin-bottom: 6px;
    }}
    .ssi-hero-dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: {ACCENT};
        display: inline-block;
    }}
    .ssi-hero h1 {{
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: {TEXT_ON_DARK} !important;
        font-size: 1.72rem !important;
        font-weight: 700 !important;
        margin: 0 0 5px 0 !important;
        padding: 0 !important;
        line-height: 1.2 !important;
        letter-spacing: -0.025em !important;
    }}
    .ssi-hero p {{
        color: {TEXT_ON_DARK_MUTE};
        font-size: 0.89rem;
        margin: 0;
        line-height: 1.5;
    }}
    .ssi-hero-meta {{
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
    }}
    .ssi-hero-stat {{
        background-color: {CHARCOAL_ALT};
        border: 1px solid {CHARCOAL_BORDER};
        border-top: 2px solid {ACCENT};
        border-radius: 10px;
        padding: 10px 14px;
        min-width: 112px;
    }}
    .ssi-hero-stat-lbl {{
        font-size: 0.65rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {TEXT_ON_DARK_MUTE};
    }}
    .ssi-hero-stat-val {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.05rem;
        font-weight: 700;
        color: {TEXT_ON_DARK};
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
    }}

    /* Editorial Section Header */
    .ssi-sec-hdr {{
        margin: 18px 0 12px 0;
        padding-bottom: 8px;
        border-bottom: 1px solid {BORDER};
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
    }}
    .ssi-sec-eyebrow {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.66rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.11em;
        color: {ACCENT};
        margin-bottom: 2px;
    }}
    .ssi-sec-title {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.08rem;
        font-weight: 700;
        color: {CHARCOAL};
        letter-spacing: -0.015em;
    }}
    .ssi-sec-sub {{
        font-size: 0.80rem;
        color: {TEXT_MUTE};
        margin-top: 2px;
    }}

    /* KPI Card Grid */
    .ssi-kpi-grid {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 14px;
        margin-bottom: 14px;
    }}
    @media (max-width: 980px) {{
        .ssi-kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
    .ssi-kpi-card {{
        background-color: {SURFACE};
        border: 1px solid {BORDER};
        border-top: 3px solid {CHARCOAL};
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 1px 4px rgba(24, 25, 26, 0.04);
        transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    .ssi-kpi-card:hover {{
        transform: translateY(-1px);
        border-color: {BORDER_STRONG};
    }}
    .ssi-kpi-featured {{
        border-top: 3px solid {ACCENT};
        background: linear-gradient(180deg, #FFFFFF 0%, #FBF8F4 100%);
    }}
    .ssi-kpi-label {{
        font-size: 0.70rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {TEXT_MUTE};
        margin-bottom: 6px;
    }}
    .ssi-kpi-value {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.55rem;
        font-weight: 700;
        color: {CHARCOAL};
        font-variant-numeric: tabular-nums;
        line-height: 1.15;
    }}
    .ssi-kpi-sub {{
        margin-top: 8px;
        font-size: 0.75rem;
        color: {TEXT_SUB};
        display: flex;
        align-items: center;
        gap: 6px;
    }}
    .ssi-delta-pill {{
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.70rem;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
    }}
    .ssi-delta-pos {{ background: {SUCCESS_TINT}; color: {SUCCESS}; }}
    .ssi-delta-neg {{ background: {ACCENT_TINT}; color: {ACCENT}; }}
    .ssi-delta-neu {{ background: {SURFACE_STONE}; color: {CHARCOAL}; }}

    /* Structured Charcoal Section Panel (30% visual anchor) */
    .ssi-dark-panel {{
        background-color: {CHARCOAL};
        color: {TEXT_ON_DARK};
        border: 1px solid {CHARCOAL_BORDER};
        border-radius: 12px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }}
    .ssi-dark-panel-hdr {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding-bottom: 10px;
        margin-bottom: 12px;
        border-bottom: 1px solid {CHARCOAL_BORDER};
    }}
    .ssi-dark-panel-title {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.96rem;
        font-weight: 700;
        color: {TEXT_ON_DARK};
    }}
    .ssi-dark-badge {{
        background-color: {ACCENT};
        color: {TEXT_ON_DARK};
        font-size: 0.66rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        padding: 3px 9px;
        border-radius: 999px;
    }}

    /* Alert Banners & Cards (Important Alerts highlighted in #87482D Earthy Brown) */
    .alert-critical {{
        background-color: {ACCENT_TINT};
        border: 1px solid rgba(135, 72, 45, 0.28);
        border-left: 4px solid {ACCENT};
        border-radius: 10px;
        padding: 12px 16px;
        margin: 8px 0;
    }}
    .alert-warning {{
        background-color: {WARNING_TINT};
        border: 1px solid rgba(179, 116, 30, 0.26);
        border-left: 4px solid {WARNING};
        border-radius: 10px;
        padding: 12px 16px;
        margin: 8px 0;
    }}
    .alert-info {{
        background-color: {SUCCESS_TINT};
        border: 1px solid rgba(45, 106, 79, 0.24);
        border-left: 4px solid {SUCCESS};
        border-radius: 10px;
        padding: 12px 16px;
        margin: 8px 0;
    }}
    .alert-title-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }}
    .alert-title {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 0.87rem;
        color: {CHARCOAL};
    }}
    .alert-msg {{
        font-size: 0.81rem;
        color: {TEXT_SUB};
        margin-top: 3px;
        line-height: 1.45;
    }}
    .alert-detail {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.71rem;
        color: {TEXT_MUTE};
        margin-top: 6px;
    }}
    .alert-sev-pill {{
        font-size: 0.64rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        padding: 2px 8px;
        border-radius: 999px;
        white-space: nowrap;
    }}
    .sev-critical {{ background-color: {ACCENT}; color: {TEXT_ON_DARK}; }}
    .sev-warning  {{ background-color: rgba(179, 116, 30, 0.16); color: #8A5610; }}
    .sev-info     {{ background-color: rgba(45, 106, 79, 0.16); color: {SUCCESS}; }}

    /* Recommendation Cards */
    .rec-card {{
        background-color: {SURFACE};
        border: 1px solid {BORDER};
        border-top: 3px solid {ACCENT};
        border-radius: 12px;
        padding: 16px 18px;
        margin: 6px 0 12px 0;
        box-shadow: 0 1px 4px rgba(24, 25, 26, 0.04);
        transition: border-color 0.16s, transform 0.16s;
    }}
    .rec-card:hover {{
        border-color: {ACCENT};
        transform: translateY(-2px);
    }}
    .rec-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 8px;
    }}
    .rec-rank {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.70rem;
        font-weight: 700;
        background-color: {ACCENT};
        color: {TEXT_ON_DARK};
        padding: 2px 8px;
        border-radius: 999px;
    }}
    .rec-cat {{
        font-size: 0.68rem;
        font-weight: 600;
        color: {ACCENT};
        text-transform: uppercase;
        letter-spacing: 0.07em;
    }}
    .rec-prod {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 0.98rem;
        color: {CHARCOAL};
        margin-bottom: 5px;
    }}
    .rec-reason {{
        font-size: 0.80rem;
        color: {TEXT_MUTE};
        line-height: 1.4;
    }}

    /* Segment Badges */
    .badge-high   {{ background:{ACCENT}; color:{TEXT_ON_DARK}; border-radius:999px; padding:3px 10px; font-size:0.70rem; font-weight:600; }}
    .badge-medium {{ background:{CHARCOAL}; color:{TEXT_ON_DARK}; border-radius:999px; padding:3px 10px; font-size:0.70rem; font-weight:600; }}
    .badge-low    {{ background:{SURFACE_STONE}; color:{CHARCOAL}; border:1px solid {BORDER_STRONG}; border-radius:999px; padding:3px 10px; font-size:0.70rem; font-weight:600; }}

    /* Segment Summary Cards */
    .ssi-seg-card {{
        background-color: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 2px 6px rgba(24, 25, 26, 0.04);
    }}
    .ssi-seg-head {{
        padding: 12px 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }}
    .ssi-seg-body {{
        padding: 14px 16px;
    }}
    .ssi-seg-num {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.65rem;
        font-weight: 700;
        color: {CHARCOAL};
        font-variant-numeric: tabular-nums;
    }}
    .ssi-seg-stats {{
        margin-top: 10px;
        padding-top: 10px;
        border-top: 1px solid {BORDER};
        font-size: 0.80rem;
        color: {TEXT_SUB};
        line-height: 1.65;
    }}

    /* Export Blueprint Cards */
    .ssi-export-card {{
        background-color: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        overflow: hidden;
        margin-bottom: 16px;
        box-shadow: 0 1px 4px rgba(24, 25, 26, 0.04);
    }}
    .ssi-export-head {{
        background-color: {CHARCOAL};
        color: {TEXT_ON_DARK};
        padding: 13px 18px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }}
    .ssi-export-head span.title {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 0.95rem;
    }}
    .ssi-export-head span.ext {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.70rem;
        background-color: {ACCENT};
        color: {TEXT_ON_DARK};
        padding: 2px 8px;
        border-radius: 999px;
    }}
    .ssi-export-body {{
        padding: 16px 18px;
        min-height: 205px;
    }}
    </style>
    """
        ),
        unsafe_allow_html=True,
    )


# ── Branding & Navigation Chrome ──────────────────────────────────────────────

def sidebar_logo() -> None:
    """Render architectural Charcoal Black sidebar brand header."""
    st.sidebar.markdown(
        _html(
            f"""
    <div style="padding:14px 8px 16px 8px;border-bottom:1px solid {CHARCOAL_BORDER};margin-bottom:14px;">
      <div style="display:flex;align-items:center;gap:11px;">
        <div style="width:36px;height:36px;border-radius:9px;background:{ACCENT};
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    box-shadow:0 2px 8px rgba(135,72,45,0.40);">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{TEXT_ON_DARK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M3 3v18h18"/>
            <path d="M7 15l4-4 4 3 5-6"/>
          </svg>
        </div>
        <div>
          <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.08rem;font-weight:800;
                      color:{TEXT_ON_DARK};letter-spacing:-0.02em;line-height:1.1;">
            SmartSales
          </div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:0.62rem;color:{ACCENT_LT};
                      margin-top:3px;letter-spacing:0.12em;text-transform:uppercase;">
            Insight System
          </div>
        </div>
      </div>
    </div>
    """
        ),
        unsafe_allow_html=True,
    )


def top_context_bar(
    page_label: str,
    data_loaded: bool,
    active_rows: int = 0,
    raw_rows: int = 0,
    date_range: str = "",
    active_filter_text: str = "",
    critical_count: int = 0,
) -> None:
    """Render clean editorial top breadcrumb & dataset scope bar."""
    if not data_loaded:
        right_html = '<span class="ssi-ctx-pill ssi-ctx-pill-accent">Awaiting Dataset</span>'
        mid_html = "<span>Upload sales CSVs or launch demo workspace</span>"
    else:
        filtered = active_rows != raw_rows and raw_rows > 0
        row_txt = (
            f"{active_rows:,} / {raw_rows:,} rows (filtered)"
            if filtered
            else f"{active_rows:,} records"
        )
        mid_parts = [f'<span class="ssi-ctx-pill">{row_txt}</span>']
        if date_range:
            mid_parts.append(f'<span class="ssi-ctx-pill">{_esc(date_range)}</span>')
        if active_filter_text:
            mid_parts.append(
                f'<span class="ssi-ctx-pill ssi-ctx-pill-accent">{_esc(active_filter_text)}</span>'
            )
        mid_html = "".join(mid_parts)
        if critical_count > 0:
            right_html = f'<span class="ssi-ctx-pill ssi-ctx-pill-accent">{critical_count} Critical Alerts</span>'
        else:
            right_html = '<span class="ssi-ctx-pill ssi-ctx-pill-dark">Workspace Live</span>'

    st.markdown(
        _html(
            f"""
    <div class="ssi-context-bar">
      <div class="ssi-ctx-left">
        <span class="ssi-ctx-crumb">Smart Sales Insight</span>
        <span class="ssi-ctx-sep">/</span>
        <span style="font-weight:600;color:{ACCENT};">{_esc(page_label)}</span>
        {mid_html}
      </div>
      <div>{right_html}</div>
    </div>
    """
        ),
        unsafe_allow_html=True,
    )


def page_hero(
    eyebrow_or_icon: str,
    title: str,
    subtitle: str,
    meta_items: list[tuple[str, str]] | None = None,
) -> None:
    """
    Render the 30% Charcoal Black executive header banner for a page.
    meta_items: optional list of (label, value) pairs shown in dark mini-tiles.
    """
    eyebrow = eyebrow_or_icon.strip()
    meta_html = ""
    if meta_items:
        tiles = "".join(
            _html(
                f"""
            <div class="ssi-hero-stat">
              <div class="ssi-hero-stat-lbl">{_esc(lbl)}</div>
              <div class="ssi-hero-stat-val">{_esc(val)}</div>
            </div>
            """
            )
            for lbl, val in meta_items
        )
        meta_html = f'<div class="ssi-hero-meta">{tiles}</div>'

    st.markdown(
        _html(
            f"""
    <div class="ssi-hero">
      <div style="flex:1 1 380px;">
        <div class="ssi-hero-eyebrow"><span class="ssi-hero-dot"></span> {_esc(eyebrow)}</div>
        <h1>{_esc(title)}</h1>
        <p>{_esc(subtitle)}</p>
      </div>
      {meta_html}
    </div>
    """
        ),
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str = "", eyebrow: str = "") -> None:
    eyebrow_html = f'<div class="ssi-sec-eyebrow">{_esc(eyebrow)}</div>' if eyebrow else ""
    sub_html = f'<div class="ssi-sec-sub">{_esc(subtitle)}</div>' if subtitle else ""
    st.markdown(
        _html(
            f"""
    <div class="ssi-sec-hdr">
      <div>
        {eyebrow_html}
        <div class="ssi-sec-title">{_esc(title)}</div>
        {sub_html}
      </div>
    </div>
    """
        ),
        unsafe_allow_html=True,
    )


# ── KPI & Structured Cards ────────────────────────────────────────────────────

def kpi_grid(cards: list[dict]) -> None:
    """
    Render a responsive 4-column executive KPI grid.
    Each dict: {label, value, sub?, delta?, delta_type? ('pos'|'neg'|'neu'), featured? (bool)}
    """
    items_html = []
    for c in cards:
        cls = "ssi-kpi-card ssi-kpi-featured" if c.get("featured") else "ssi-kpi-card"
        delta = c.get("delta")
        sub = c.get("sub", "")
        footer_parts = []
        if delta:
            d_type = c.get("delta_type", "neu")
            footer_parts.append(
                f'<span class="ssi-delta-pill ssi-delta-{d_type}">{_esc(delta)}</span>'
            )
        if sub:
            footer_parts.append(f"<span>{_esc(sub)}</span>")
        footer_html = (
            f'<div class="ssi-kpi-sub">{"".join(footer_parts)}</div>' if footer_parts else ""
        )
        items_html.append(
            _html(
                f"""
        <div class="{cls}">
          <div class="ssi-kpi-label">{_esc(c['label'])}</div>
          <div class="ssi-kpi-value">{_esc(c['value'])}</div>
          {footer_html}
        </div>
        """
            )
        )

    st.markdown(
        f'<div class="ssi-kpi-grid">{"".join(items_html)}</div>',
        unsafe_allow_html=True,
    )


def kpi_row(metrics: list[tuple]) -> None:
    """Backwards-compatible wrapper rendering native Streamlit KPI columns."""
    cols = st.columns(len(metrics))
    for col, (label, value, *rest) in zip(cols, metrics):
        delta = rest[0] if rest else None
        delta_color = rest[1] if len(rest) > 1 else "normal"
        with col:
            if delta is not None:
                st.metric(label, value, delta=delta, delta_color=delta_color)
            else:
                st.metric(label, value)


def structured_dark_panel(title: str, body_html: str, badge: str = "") -> None:
    """Render a structured Charcoal Black (#18191A) insight/summary section."""
    badge_html = f'<span class="ssi-dark-badge">{_esc(badge)}</span>' if badge else ""
    st.markdown(
        _html(
            f"""
    <div class="ssi-dark-panel">
      <div class="ssi-dark-panel-hdr">
        <span class="ssi-dark-panel-title">{_esc(title)}</span>
        {badge_html}
      </div>
      <div>{_html(body_html)}</div>
    </div>
    """
        ),
        unsafe_allow_html=True,
    )


def alert_banner(a: dict, show_detail: bool = False) -> None:
    """Render an editorial alert card; critical/important alerts use Earthy Brown (#87482D)."""
    sev = a.get("severity", "info").lower()
    if sev not in ("critical", "warning", "info"):
        sev = "info"
    sev_label = {"critical": "Important", "warning": "Warning", "info": "Positive"}.get(sev, sev)
    detail_html = (
        f'<div class="alert-detail">{_esc(a.get("detail", ""))}</div>'
        if show_detail and a.get("detail")
        else ""
    )
    st.markdown(
        _html(
            f"""
    <div class="alert-{sev}">
      <div class="alert-title-row">
        <span class="alert-title">{_esc(a.get('title', 'Alert'))}</span>
        <span class="alert-sev-pill sev-{sev}">{_esc(sev_label)}</span>
      </div>
      <div class="alert-msg">{_esc(a.get('message', ''))}</div>
      {detail_html}
    </div>
    """
        ),
        unsafe_allow_html=True,
    )


def recommendation_card(rank: int, rec: dict) -> None:
    score_val = rec.get("score", 0)
    score_txt = f"Affinity {score_val:.3f}" if isinstance(score_val, (int, float)) else ""
    st.markdown(
        _html(
            f"""
    <div class="rec-card">
      <div class="rec-top">
        <span class="rec-rank">#{rank:02d}</span>
        <span class="rec-cat">{_esc(rec.get('category', 'General'))}</span>
      </div>
      <div class="rec-prod">{_esc(rec.get('product', 'Product'))}</div>
      <div class="rec-reason">{_esc(rec.get('reason', ''))}</div>
      {f'<div style="margin-top:8px;font-family:JetBrains Mono,monospace;font-size:0.70rem;color:{TEXT_MUTE};">{score_txt}</div>' if score_txt else ''}
    </div>
    """
        ),
        unsafe_allow_html=True,
    )


def segment_badge(segment: str) -> str:
    cls = f"badge-{segment.lower()}"
    return f'<span class="{cls}">{_esc(segment)} Value</span>'


# ── Plotly Chart Theme Helper ─────────────────────────────────────────────────

def theme_plotly(fig, height: int = 380, show_legend: bool = True):
    """Apply consistent 60:30:10 Off-White / Charcoal / Earthy Brown styling to Plotly figures."""
    fig.update_layout(
        height=height,
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE_ALT,
        font=dict(family="Inter, sans-serif", color=CHARCOAL, size=12),
        title_font=dict(family="Plus Jakarta Sans, sans-serif", color=CHARCOAL, size=15),
        margin=dict(l=16, r=16, t=54, b=20),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0)",
            font=dict(size=11, color=TEXT_SUB),
        ),
        hoverlabel=dict(
            bgcolor=CHARCOAL,
            bordercolor=ACCENT,
            font=dict(family="Inter, sans-serif", size=12, color=TEXT_ON_DARK),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER,
        tickcolor=BORDER,
        tickfont=dict(color=TEXT_SUB, size=11),
        title_font=dict(color=CHARCOAL, size=12, family="Plus Jakarta Sans, sans-serif"),
    )
    fig.update_yaxes(
        gridcolor="#E7E1D7",
        gridwidth=1,
        zerolinecolor=BORDER_STRONG,
        linecolor=BORDER,
        tickfont=dict(color=TEXT_SUB, size=11),
        title_font=dict(color=CHARCOAL, size=12, family="Plus Jakarta Sans, sans-serif"),
    )
    return fig
