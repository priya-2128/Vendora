"""
Smart Sales Insight System
Executive BI & Sales Analytics Platform built with Streamlit + Plotly.
Run: streamlit run app.py
"""

import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import pandas as pd
import streamlit as st

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Smart Sales Insight System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Internal modules ──────────────────────────────────────────────────────────
from modules import alerts, analytics, data_loader, exporter, forecasting, segmentation
from modules.ui_components import (
    ACCENT,
    ACCENT_LT,
    ACCENT_TINT,
    BORDER,
    CANVAS_BG,
    CHARCOAL,
    CHARCOAL_ALT,
    CHARCOAL_BORDER,
    DANGER,
    INFO_COL,
    SUCCESS,
    SURFACE,
    SURFACE_STONE,
    TEXT,
    TEXT_MUTE,
    TEXT_ON_DARK,
    TEXT_ON_DARK_MUTE,
    WARNING,
    _html,
    alert_banner,
    inject_global_css,
    kpi_grid,
    page_hero,
    recommendation_card,
    section_header,
    segment_badge,
    sidebar_logo,
    structured_dark_panel,
    top_context_bar,
)

# ── Global 60:30:10 CSS ───────────────────────────────────────────────────────
inject_global_css()

PLOTLY_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE & DATA PIPELINE HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def _init_state() -> None:
    defaults = {
        "raw_df": None,
        "df": None,
        "merge_stats": {},
        "clean_report": {},
        "monthly": None,
        "top_prods": None,
        "city_perf": None,
        "cat_mix": None,
        "kpis": {},
        "rfm": None,
        "pref_matrix": None,
        "alert_list": [],
        "data_loaded": False,
        "current_page": "overview",
        "active_filter_text": "",
        "xlsx_bytes": None,
        "pdf_bytes": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


def _run_analytics(df: pd.DataFrame) -> None:
    """Compute all analytical models and store in session state."""
    st.session_state["monthly"] = analytics.monthly_sales(df)
    st.session_state["top_prods"] = analytics.top_products(df)
    st.session_state["city_perf"] = analytics.city_performance(df)
    st.session_state["cat_mix"] = analytics.category_mix(df)
    st.session_state["kpis"] = analytics.compute_kpis(df)

    rfm = segmentation.compute_rfm(df)
    st.session_state["rfm"] = rfm
    st.session_state["pref_matrix"] = segmentation.build_preference_matrix(df)
    st.session_state["alert_list"] = alerts.generate_alerts(df, st.session_state["monthly"], rfm)
    st.session_state["xlsx_bytes"] = None
    st.session_state["pdf_bytes"] = None


def _commit_dataset(df: pd.DataFrame, merge_stats: dict, clean_report: dict) -> None:
    """Save newly loaded dataset, clear filter overrides, and compute analytics."""
    st.session_state["raw_df"] = df
    st.session_state["df"] = df
    st.session_state["merge_stats"] = merge_stats
    st.session_state["clean_report"] = clean_report
    st.session_state["active_filter_text"] = ""
    for fk in ("filter_years", "filter_cats", "filter_cities"):
        if fk in st.session_state:
            del st.session_state[fk]
    _run_analytics(df)
    st.session_state["data_loaded"] = True


def _load_uploaded_files(uploaded_files) -> tuple[bool, str]:
    if not uploaded_files:
        return False, "Please select at least one CSV file."
    df, merge_stats, clean_report = data_loader.run_pipeline(uploaded_files)
    if df.empty:
        return False, "No valid rows remained after data cleaning."
    _commit_dataset(df, merge_stats, clean_report)
    n_files = len(merge_stats.get("files", []))
    return True, f"Loaded {len(df):,} cleaned rows from {n_files} file(s)."


def _load_demo_data() -> tuple[bool, str]:
    gen_path = os.path.join(os.path.dirname(__file__), "data", "generate_sample_data.py")
    spec_mod = importlib.util.spec_from_file_location("gen", gen_path)
    gen_mod = importlib.util.module_from_spec(spec_mod)
    spec_mod.loader.exec_module(gen_mod)

    tmp_dir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(tmp_dir, exist_ok=True)
    paths = []
    for year in (2023, 2024):
        frame = gen_mod.generate_orders(year, n_orders=3000)
        p = os.path.join(tmp_dir, f"demo_{year}.csv")
        frame.to_csv(p, index=False)
        paths.append(p)

    df, merge_stats, clean_report = data_loader.run_pipeline(paths)
    _commit_dataset(df, merge_stats, clean_report)
    return True, f"Demo workspace ready — {len(df):,} transactions loaded."


def _format_inr(val: float) -> str:
    if abs(val) >= 1e7:
        return f"₹{val/1e7:.2f} Cr"
    if abs(val) >= 1e5:
        return f"₹{val/1e5:.2f} L"
    return f"₹{val:,.0f}"


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — 30% CHARCOAL BLACK NAVIGATION RAIL
# ══════════════════════════════════════════════════════════════════════════════

NAV_ITEMS = [
    ("overview",        "Overview",          ":material/space_dashboard:"),
    ("trends",          "Sales Trends",      ":material/trending_up:"),
    ("products",        "Products & Mix",    ":material/inventory_2:"),
    ("segmentation",    "Segmentation",      ":material/groups:"),
    ("recommendations", "Recommendations",   ":material/auto_awesome:"),
    ("alerts",          "Smart Alerts",      ":material/notifications_active:"),
    ("forecast",        "Forecast & Basket", ":material/insights:"),
    ("export",          "Export Reports",    ":material/ios_share:"),
]

PAGE_TITLES = {slug: title for slug, title, _ in NAV_ITEMS}

sidebar_logo()

with st.sidebar:
    st.markdown(
        f'<p style="font-family:JetBrains Mono,monospace;font-size:0.65rem;color:{TEXT_ON_DARK_MUTE};'
        f'text-transform:uppercase;letter-spacing:0.11em;margin:0 0 8px 6px;">Workspace</p>',
        unsafe_allow_html=True,
    )

    crit_count = 0
    if st.session_state["data_loaded"]:
        al_sum_nav = alerts.alerts_summary(st.session_state["alert_list"])
        crit_count = al_sum_nav["critical"]

    for slug, label, icon in NAV_ITEMS:
        btn_label = f"{label}  ·  {crit_count}" if (slug == "alerts" and crit_count > 0) else label
        is_active = st.session_state["current_page"] == slug
        if st.button(
            btn_label,
            key=f"nav_{slug}",
            icon=icon,
            type="primary" if is_active else "tertiary",
            use_container_width=True,
        ):
            st.session_state["current_page"] = slug
            st.rerun()

    st.markdown("---")

    # ── Data Source Module ────────────────────────────────────────────────
    st.markdown(
        f'<p style="font-family:JetBrains Mono,monospace;font-size:0.65rem;color:{TEXT_ON_DARK_MUTE};'
        f'text-transform:uppercase;letter-spacing:0.11em;margin:0 0 8px 6px;">Data Source</p>',
        unsafe_allow_html=True,
    )
    uploaded = st.file_uploader(
        "Upload Sales CSVs",
        type=["csv"],
        accept_multiple_files=True,
        key="sidebar_uploader",
        help="Upload one or more transactional CSV files to merge and clean automatically.",
    )

    if st.button(
        "Load & Analyse",
        key="side_load_btn",
        icon=":material/bolt:",
        type="primary",
        use_container_width=True,
    ):
        with st.spinner("Running pipeline…"):
            try:
                ok, msg = _load_uploaded_files(uploaded)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
            except Exception as exc:
                st.error(f"Load failed: {exc}")

    if st.button(
        "Load Demo Data",
        key="side_demo_btn",
        icon=":material/dataset:",
        type="secondary",
        use_container_width=True,
    ):
        with st.spinner("Preparing sample dataset…"):
            try:
                ok, msg = _load_demo_data()
                if ok:
                    st.success(msg)
                    st.rerun()
            except Exception as exc:
                st.error(f"Demo generation failed: {exc}")

    # ── Active Alert Telemetry & Non-Destructive Filters ──────────────────
    if st.session_state["data_loaded"]:
        al_sum = alerts.alerts_summary(st.session_state["alert_list"])
        st.markdown("---")
        st.markdown(
            _html(
                f"""
        <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};
                    border-left:3px solid {ACCENT};border-radius:10px;padding:12px 14px;">
          <div style="font-family:'JetBrains Mono',monospace;font-size:0.65rem;color:{TEXT_ON_DARK_MUTE};
                      text-transform:uppercase;letter-spacing:0.10em;margin-bottom:8px;">
            Alert Telemetry
          </div>
          <div style="display:flex;justify-content:space-between;font-size:0.78rem;font-variant-numeric:tabular-nums;">
            <span style="color:{ACCENT_LT};font-weight:700;">{al_sum['critical']} Important</span>
            <span style="color:#E3A94E;font-weight:600;">{al_sum['warning']} Warn</span>
            <span style="color:#6FC29B;font-weight:600;">{al_sum['info']} Info</span>
          </div>
        </div>
        """
            ),
            unsafe_allow_html=True,
        )

        raw_df = st.session_state["raw_df"]
        st.markdown("---")
        st.markdown(
            f'<p style="font-family:JetBrains Mono,monospace;font-size:0.65rem;color:{TEXT_ON_DARK_MUTE};'
            f'text-transform:uppercase;letter-spacing:0.11em;margin:0 0 8px 6px;">Dataset Filters</p>',
            unsafe_allow_html=True,
        )

        years_avail = sorted(raw_df["year"].unique().tolist())
        cats_avail = sorted(raw_df["category"].unique().tolist())
        cities_avail = sorted(raw_df["city"].unique().tolist())

        sel_years = st.multiselect("Year", years_avail, default=years_avail, key="filter_years")
        sel_cats = st.multiselect("Category", cats_avail, default=cats_avail, key="filter_cats")
        sel_cities = st.multiselect("City", cities_avail, default=cities_avail, key="filter_cities")

        f_col1, f_col2 = st.columns(2)
        with f_col1:
            if st.button("Apply", key="side_apply_filter", type="primary", use_container_width=True):
                filtered = raw_df[
                    raw_df["year"].isin(sel_years)
                    & raw_df["category"].isin(sel_cats)
                    & raw_df["city"].isin(sel_cities)
                ]
                if filtered.empty:
                    st.warning("No matching rows.")
                else:
                    st.session_state["df"] = filtered
                    parts = []
                    if len(sel_years) < len(years_avail):
                        parts.append(f"Yr: {','.join(map(str, sel_years))}")
                    if len(sel_cats) < len(cats_avail):
                        parts.append(f"{len(sel_cats)} Cat")
                    if len(sel_cities) < len(cities_avail):
                        parts.append(f"{len(sel_cities)} Cities")
                    st.session_state["active_filter_text"] = " · ".join(parts)
                    _run_analytics(filtered)
                    st.rerun()
        with f_col2:
            if st.button("Reset", key="side_reset_filter", type="secondary", use_container_width=True):
                st.session_state["df"] = raw_df
                st.session_state["active_filter_text"] = ""
                for fk in ("filter_years", "filter_cats", "filter_cities"):
                    if fk in st.session_state:
                        del st.session_state[fk]
                _run_analytics(raw_df)
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# ONBOARDING EMPTY STATE (MAIN CANVAS)
# ══════════════════════════════════════════════════════════════════════════════

def _render_onboarding() -> None:
    page_hero(
        "WORKSPACE INITIALIZATION",
        "Smart Sales Insight System",
        "Upload transactional sales CSVs or launch the curated 2-year sample workspace to explore executive trends, RFM segmentation, personalised recommendations, smart alerts, and revenue forecasts.",
        meta_items=[
            ("Pipeline", "Auto Clean"),
            ("Analytics", "8 Modules"),
            ("Exports", "XLSX & PDF"),
        ],
    )

    c_up, c_demo = st.columns(2, gap="large")
    with c_up:
        with st.container(border=True):
            section_header(
                "Upload Sales Dataset",
                "Merge multiple CSV files with automatic schema normalization and deduplication.",
                eyebrow="Option 01 · Custom Data",
            )
            hero_files = st.file_uploader(
                "Drop CSV files here",
                type=["csv"],
                accept_multiple_files=True,
                key="hero_uploader",
            )
            if st.button(
                "Load & Analyse Uploaded Files",
                key="hero_load_btn",
                icon=":material/bolt:",
                type="primary",
                use_container_width=True,
            ):
                with st.spinner("Ingesting and cleaning dataset…"):
                    try:
                        ok, msg = _load_uploaded_files(hero_files)
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.warning(msg)
                    except Exception as exc:
                        st.error(f"Error loading CSVs: {exc}")

    with c_demo:
        with st.container(border=True):
            section_header(
                "Instant Demo Workspace",
                "Explore the complete analytics suite immediately using 6,000 synthetic transactions (2023–2024).",
                eyebrow="Option 02 · Sample Dataset",
            )
            st.markdown(
                _html(
                    f"""
            <div style="background:{CANVAS_BG};border:1px solid {BORDER};border-radius:10px;
                        padding:14px 16px;margin-bottom:16px;font-size:0.83rem;line-height:1.7;color:{TEXT};">
              <div><strong>Coverage:</strong> Jan 2023 – Dec 2024 across 10 major cities</div>
              <div><strong>Catalog:</strong> 20 products in 7 categories with ratings &amp; returns</div>
              <div><strong>Cohorts:</strong> 300 customer accounts ready for RFM &amp; Apriori rules</div>
            </div>
            """
                ),
                unsafe_allow_html=True,
            )
            if st.button(
                "Launch Sample Workspace",
                key="hero_demo_btn",
                icon=":material/rocket_launch:",
                type="primary",
                use_container_width=True,
            ):
                with st.spinner("Generating demo workspace…"):
                    try:
                        ok, msg = _load_demo_data()
                        if ok:
                            st.rerun()
                    except Exception as exc:
                        st.error(f"Demo failed: {exc}")

    structured_dark_panel(
        "Expected CSV Schema Specification",
        f"""
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;font-size:0.82rem;">
          <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-radius:9px;padding:12px 14px;">
            <div style="color:{ACCENT_LT};font-family:'JetBrains Mono',monospace;font-size:0.70rem;font-weight:700;text-transform:uppercase;margin-bottom:6px;">
              Required Fields
            </div>
            <div style="color:{TEXT_ON_DARK_MUTE};line-height:1.7;">
              <code>order_id</code>, <code>customer_id</code>, <code>order_date</code>, <code>product_name</code>, <code>category</code>, <code>city</code>, <code>quantity</code>, <code>unit_price</code>, <code>total_price</code>
            </div>
          </div>
          <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-radius:9px;padding:12px 14px;">
            <div style="color:{ACCENT_LT};font-family:'JetBrains Mono',monospace;font-size:0.70rem;font-weight:700;text-transform:uppercase;margin-bottom:6px;">
              Optional Enrichments &amp; Auto-Aliases
            </div>
            <div style="color:{TEXT_ON_DARK_MUTE};line-height:1.7;">
              <code>rating</code>, <code>discount_pct</code>, <code>returned</code>, <code>payment_method</code>. Common aliases like <code>date</code>, <code>qty</code>, <code>amount</code>, <code>revenue</code> are mapped automatically.
            </div>
          </div>
        </div>
        """,
        badge="Schema Ready",
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1: OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════

def page_overview() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    df = st.session_state["df"]
    kpis = st.session_state["kpis"]
    ms = st.session_state["monthly"]
    al_list = st.session_state["alert_list"]
    al_sum = alerts.alerts_summary(al_list)

    page_hero(
        "01 · EXECUTIVE SNAPSHOT",
        "Sales Overview",
        "Consolidated view of revenue velocity, category contribution, regional markets, and priority operational alerts.",
        meta_items=[
            ("Revenue", _format_inr(kpis["total_revenue"])),
            ("Orders", f"{kpis['total_orders']:,}"),
            ("Avg Basket", f"₹{kpis['avg_order_value']:,.0f}"),
        ],
    )

    # ── KPI Strip 1 (Primary) ──────────────────────────────────────────────
    section_header("Executive Performance Metrics", eyebrow="Key Indicators")

    rev_delta = None
    rev_delta_type = "neu"
    if len(ms) >= 2 and pd.notna(ms["mom_growth_pct"].iloc[-1]):
        pct = float(ms["mom_growth_pct"].iloc[-1])
        rev_delta = f"{pct:+.1f}% MoM"
        rev_delta_type = "pos" if pct >= 0 else "neg"

    kpi_grid([
        {
            "label": "Total Revenue",
            "value": f"₹{kpis['total_revenue']:,.0f}",
            "delta": rev_delta,
            "delta_type": rev_delta_type,
            "sub": "latest month" if rev_delta else "",
            "featured": True,
        },
        {
            "label": "Total Orders",
            "value": f"{kpis['total_orders']:,}",
            "sub": f"{len(df):,} line items",
        },
        {
            "label": "Unique Customers",
            "value": f"{kpis['unique_customers']:,}",
            "sub": f"Top: {kpis.get('top_city', '—')}",
        },
        {
            "label": "Avg Order Value",
            "value": f"₹{kpis['avg_order_value']:,.0f}",
            "sub": f"Lead: {kpis.get('top_category', '—')}",
        },
    ])

    rr = kpis.get("return_rate_pct", None)
    avg_rat = kpis.get("avg_rating", None)
    kpi_grid([
        {
            "label": "Leading Market",
            "value": str(kpis.get("top_city", "—")),
            "sub": "highest cumulative revenue",
        },
        {
            "label": "Leading Category",
            "value": str(kpis.get("top_category", "—")),
            "sub": f"Top SKU: {kpis.get('top_product', '—')}",
        },
        {
            "label": "Customer Rating",
            "value": f"{avg_rat:.2f} / 5" if avg_rat is not None else "—",
            "delta": "Healthy" if (avg_rat and avg_rat >= 3.8) else "Watch",
            "delta_type": "pos" if (avg_rat and avg_rat >= 3.8) else "neg",
        },
        {
            "label": "Return Rate",
            "value": f"{rr:.1f}%" if rr is not None else "—",
            "delta": "Elevated" if (rr and rr >= 8.0) else "Normal",
            "delta_type": "neg" if (rr and rr >= 8.0) else "pos",
        },
    ])

    # ── Charts Row 1 ───────────────────────────────────────────────────────
    col_left, col_right = st.columns([1.65, 1], gap="medium")
    with col_left:
        with st.container(border=True):
            st.plotly_chart(
                analytics.plotly_monthly_trend(ms, height=370),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    with col_right:
        with st.container(border=True):
            cat_df = st.session_state["cat_mix"]
            st.plotly_chart(
                analytics.plotly_category_mix(cat_df, as_donut=True, height=370),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    # ── Charts Row 2: City Performance + Structured Alert Command ──────────
    col_a, col_b = st.columns([1.35, 1], gap="medium")
    with col_a:
        with st.container(border=True):
            city_df = st.session_state["city_perf"]
            metric_choice = st.segmented_control(
                "City Metric",
                options=["total_revenue", "avg_order_value"],
                format_func=lambda m: "Total Revenue" if m == "total_revenue" else "Avg Order Value",
                default="total_revenue",
                key="ov_city_metric",
                label_visibility="collapsed",
            ) or "total_revenue"
            st.plotly_chart(
                analytics.plotly_city_performance(city_df, metric=metric_choice, height=360),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    with col_b:
        structured_dark_panel(
            "Priority Alert Command",
            f"""
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:4px;">
              <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-top:2px solid {ACCENT};border-radius:8px;padding:10px;text-align:center;">
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.45rem;font-weight:700;color:{ACCENT_LT};">{al_sum['critical']}</div>
                <div style="font-size:0.65rem;color:{TEXT_ON_DARK_MUTE};text-transform:uppercase;letter-spacing:0.08em;">Important</div>
              </div>
              <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-top:2px solid {WARNING};border-radius:8px;padding:10px;text-align:center;">
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.45rem;font-weight:700;color:#E3A94E;">{al_sum['warning']}</div>
                <div style="font-size:0.65rem;color:{TEXT_ON_DARK_MUTE};text-transform:uppercase;letter-spacing:0.08em;">Warning</div>
              </div>
              <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-top:2px solid {SUCCESS};border-radius:8px;padding:10px;text-align:center;">
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.45rem;font-weight:700;color:#6FC29B;">{al_sum['info']}</div>
                <div style="font-size:0.65rem;color:{TEXT_ON_DARK_MUTE};text-transform:uppercase;letter-spacing:0.08em;">Positive</div>
              </div>
            </div>
            """,
            badge=f"{al_sum['total']} Total",
        )
        for a in al_list[:4]:
            alert_banner(a)
        if len(al_list) > 4:
            if st.button(
                f"Inspect All {len(al_list)} Alerts",
                key="ov_goto_alerts",
                icon=":material/arrow_forward:",
                type="secondary",
                use_container_width=True,
            ):
                st.session_state["current_page"] = "alerts"
                st.rerun()

    # ── Data Pipeline Audit ────────────────────────────────────────────────
    with st.expander("Data Pipeline & Cleaning Audit"):
        cr = st.session_state["clean_report"]
        ms2 = st.session_state["merge_stats"]
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Source Files Ingested**")
            for f in ms2.get("files", []):
                st.markdown(f"- `{f['name']}` — {f['rows']:,} raw rows")
            st.markdown(f"**Total Raw Rows:** {ms2.get('total_raw_rows', 0):,}")
        with col2:
            st.markdown("**Cleaning Operations**")
            for k, v in cr.items():
                label = k.replace("_", " ").title()
                st.markdown(f"- {label}: **{v:,}**")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2: TRENDS
# ══════════════════════════════════════════════════════════════════════════════

def page_trends() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    ms = st.session_state["monthly"]
    df = st.session_state["df"]

    best_month = ms.loc[ms["revenue"].idxmax()]
    worst_month = ms.loc[ms["revenue"].idxmin()]
    avg_growth = ms["mom_growth_pct"].mean()
    avg_growth_txt = f"{avg_growth:+.1f}%" if pd.notna(avg_growth) else "—"

    page_hero(
        "02 · TEMPORAL ANALYTICS",
        "Sales Trends & Velocity",
        "Monthly revenue progression, 3M/6M moving average smoothing, and quarterly momentum diagnostics.",
        meta_items=[
            ("Months", f"{len(ms)}"),
            ("Peak", str(best_month["month_label"])),
            ("Avg MoM", avg_growth_txt),
        ],
    )

    kpi_grid([
        {
            "label": "Peak Month",
            "value": str(best_month["month_label"]),
            "delta": f"₹{best_month['revenue']:,.0f}",
            "delta_type": "pos",
            "featured": True,
        },
        {
            "label": "Lowest Month",
            "value": str(worst_month["month_label"]),
            "delta": f"₹{worst_month['revenue']:,.0f}",
            "delta_type": "neg",
        },
        {
            "label": "Mean MoM Growth",
            "value": avg_growth_txt,
            "sub": "month-over-month average",
        },
        {
            "label": "Months Analysed",
            "value": f"{len(ms)}",
            "sub": f"{int(ms['orders'].sum()):,} total line orders",
        },
    ])

    with st.container(border=True):
        section_header(
            "Monthly Revenue & Moving Averages",
            "Earthy Brown bars represent monthly gross revenue; Charcoal lines track 3M & 6M smoothed momentum.",
            eyebrow="Time Series",
        )
        st.plotly_chart(
            analytics.plotly_monthly_trend(ms, height=410),
            use_container_width=True,
            config=PLOTLY_CONFIG,
        )

    col_q, col_tbl = st.columns([1.05, 1.2], gap="medium")
    with col_q:
        with st.container(border=True):
            qtr = (
                df.groupby(["year", "quarter"])
                .agg(revenue=("order_value", "sum"), orders=("order_id", "count"))
                .reset_index()
            )
            qtr["Period"] = qtr["year"].astype(str) + " Q" + qtr["quarter"].astype(str)
            st.plotly_chart(
                analytics.plotly_quarterly_revenue(qtr, height=370),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    with col_tbl:
        with st.container(border=True):
            section_header("Month-over-Month Ledger", eyebrow="Detailed Table")
            ms_disp = ms[["month_label", "revenue", "orders", "moving_avg_3", "moving_avg_6", "mom_growth_pct"]].copy()
            ms_disp.columns = ["Month", "Revenue", "Orders", "3M MA", "6M MA", "MoM %"]
            ms_disp["Revenue"] = ms_disp["Revenue"].map(lambda x: f"₹{x:,.0f}")
            ms_disp["3M MA"] = ms_disp["3M MA"].map(lambda x: f"₹{x:,.0f}")
            ms_disp["6M MA"] = ms_disp["6M MA"].map(lambda x: f"₹{x:,.0f}")
            ms_disp["MoM %"] = ms_disp["MoM %"].map(lambda x: f"{x:+.1f}%" if pd.notna(x) else "—")
            st.dataframe(ms_disp, use_container_width=True, hide_index=True, height=330)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3: PRODUCTS & MIX
# ══════════════════════════════════════════════════════════════════════════════

def page_products() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    df = st.session_state["df"]
    kpis = st.session_state["kpis"]
    cat_df = st.session_state["cat_mix"]

    page_hero(
        "03 · MERCHANDISE INTELLIGENCE",
        "Product Performance & Category Mix",
        "Weighted composite SKU ranking across revenue (50%), unit volume (30%), and recent MoM velocity (20%).",
        meta_items=[
            ("SKUs", f"{df['product_name'].nunique()}"),
            ("Lead SKU", str(kpis.get("top_product", "—"))),
            ("Categories", f"{len(cat_df)}"),
        ],
    )

    with st.container(border=True):
        col_ctrl1, col_ctrl2 = st.columns([2, 1])
        with col_ctrl1:
            max_prods = max(5, min(20, int(df["product_name"].nunique())))
            n_top = st.slider(
                "Top Products to Display",
                min_value=5,
                max_value=max_prods,
                value=min(10, max_prods),
                key="prod_n_slider",
            )
        with col_ctrl2:
            sort_by = st.selectbox(
                "Sort Scorecard By",
                ["score", "total_revenue", "total_units", "avg_rating", "growth_pct"],
                format_func=lambda s: {
                    "score": "Composite Score",
                    "total_revenue": "Total Revenue",
                    "total_units": "Units Sold",
                    "avg_rating": "Avg Rating",
                    "growth_pct": "MoM Growth %",
                }.get(s, s),
                key="prod_sort_select",
            )

    top_prods_n = analytics.top_products(df, n=n_top)
    if sort_by != "score":
        top_prods_n = top_prods_n.sort_values(sort_by, ascending=False).reset_index(drop=True)

    c_rev, c_score = st.columns(2, gap="medium")
    with c_rev:
        with st.container(border=True):
            st.plotly_chart(
                analytics.plotly_top_products_revenue(top_prods_n, height=400),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )
    with c_score:
        with st.container(border=True):
            st.plotly_chart(
                analytics.plotly_top_products_score(top_prods_n, height=400),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    with st.container(border=True):
        section_header("Product Scorecard", eyebrow="SKU Metrics")
        disp_cols = [
            c
            for c in ["product_name", "total_revenue", "total_units", "avg_rating", "growth_pct", "score"]
            if c in top_prods_n.columns
        ]
        disp_df = top_prods_n[disp_cols].copy()
        disp_df.rename(
            columns={
                "product_name": "Product",
                "total_revenue": "Revenue (₹)",
                "total_units": "Units Sold",
                "avg_rating": "Rating",
                "growth_pct": "MoM Growth %",
                "score": "Composite Score",
            },
            inplace=True,
        )
        st.dataframe(
            disp_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Revenue (₹)": st.column_config.NumberColumn(format="₹%,.0f"),
                "Units Sold": st.column_config.NumberColumn(format="%d"),
                "Rating": st.column_config.ProgressColumn(min_value=0.0, max_value=5.0, format="%.2f / 5"),
                "MoM Growth %": st.column_config.NumberColumn(format="%+.1f%%"),
                "Composite Score": st.column_config.ProgressColumn(min_value=0.0, max_value=1.0, format="%.3f"),
            },
        )

    c_cat1, c_cat2 = st.columns([1.3, 1], gap="medium")
    with c_cat1:
        with st.container(border=True):
            st.plotly_chart(
                analytics.plotly_category_mix(cat_df, as_donut=False, height=340),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )
    with c_cat2:
        with st.container(border=True):
            section_header("Category Ledger", eyebrow="Share Breakdown")
            cat_disp = cat_df.copy()
            cat_disp["share_pct"] = cat_disp["revenue"] / cat_disp["revenue"].sum() * 100
            cat_disp.columns = ["Category", "Revenue (₹)", "Orders", "Share %"]
            st.dataframe(
                cat_disp,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Revenue (₹)": st.column_config.NumberColumn(format="₹%,.0f"),
                    "Orders": st.column_config.NumberColumn(format="%d"),
                    "Share %": st.column_config.NumberColumn(format="%.1f%%"),
                },
            )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4: SEGMENTATION
# ══════════════════════════════════════════════════════════════════════════════

def page_segmentation() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    rfm = st.session_state["rfm"]
    summary = segmentation.segment_summary(rfm)
    hv_count = int(rfm[rfm["segment"] == "High"].shape[0])

    page_hero(
        "04 · CUSTOMER COHORTS",
        "RFM Customer Segmentation",
        "Behavioral classification across Recency (30%), Frequency (35%), and Monetary value (35%).",
        meta_items=[
            ("Customers", f"{len(rfm):,}"),
            ("High Value", f"{hv_count:,}"),
            ("Avg RFM", f"{rfm['rfm_score'].mean():.2f}"),
        ],
    )

    section_header("Segment Tier Comparison", eyebrow="Cohort Overview")
    tier_order = {"High": 0, "Medium": 1, "Low": 2}
    summary_disp = summary.assign(_ord=summary["segment"].map(tier_order).fillna(9)).sort_values("_ord")
    cols = st.columns(len(summary_disp), gap="medium")
    tier_theme = {
        "High":   (ACCENT, TEXT_ON_DARK, "Top Tier"),
        "Medium": (CHARCOAL, TEXT_ON_DARK, "Core Base"),
        "Low":    (SURFACE_STONE, CHARCOAL, "Growth Opp"),
    }
    total_rev_all = max(summary["total_revenue"].sum(), 1.0)
    for col, (_, row) in zip(cols, summary_disp.iterrows()):
        seg = row["segment"]
        head_bg, head_fg, tag = tier_theme.get(seg, (CHARCOAL, TEXT_ON_DARK, "Segment"))
        share_pct = row["total_revenue"] / total_rev_all * 100
        with col:
            st.markdown(
                _html(
                    f"""
            <div class="ssi-seg-card">
              <div class="ssi-seg-head" style="background:{head_bg};color:{head_fg};">
                <span style="font-family:'Plus Jakarta Sans',sans-serif;font-weight:700;font-size:0.95rem;">
                  {seg} Value
                </span>
                <span style="font-family:'JetBrains Mono',monospace;font-size:0.68rem;text-transform:uppercase;opacity:0.9;">
                  {tag} · {share_pct:.0f}% Rev
                </span>
              </div>
              <div class="ssi-seg-body">
                <div class="ssi-seg-num">{int(row['customers']):,} <span style="font-size:0.82rem;font-weight:500;color:{TEXT_MUTE};">customers</span></div>
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-weight:700;color:{ACCENT};font-size:0.95rem;margin-top:4px;">
                  ₹{row['total_revenue']:,.0f} total revenue
                </div>
                <div class="ssi-seg-stats">
                  <div>Avg Spend: <strong>₹{row['avg_monetary']:,.0f}</strong></div>
                  <div>Avg Orders: <strong>{row['avg_frequency']:.1f}</strong></div>
                  <div>Avg Recency: <strong>{row['avg_recency']:.0f} days</strong></div>
                </div>
              </div>
            </div>
            """
                ),
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    col_l, col_r = st.columns([1.65, 1], gap="medium")
    with col_l:
        with st.container(border=True):
            st.plotly_chart(
                segmentation.plotly_rfm_distribution(rfm, height=370),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )
    with col_r:
        with st.container(border=True):
            st.plotly_chart(
                segmentation.plotly_segment_pie(summary, height=370),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    with st.container(border=True):
        section_header("Customer RFM Directory", eyebrow="Customer Scoring")
        seg_filter = st.pills(
            "Filter Segments",
            ["High", "Medium", "Low"],
            selection_mode="multi",
            default=["High", "Medium", "Low"],
            key="seg_table_filter",
        )
        if not seg_filter:
            seg_filter = ["High", "Medium", "Low"]
        rfm_disp = rfm[rfm["segment"].isin(seg_filter)].copy()
        show_cols = [c for c in ["customer_id", "recency", "frequency", "monetary", "rfm_score", "segment_label"] if c in rfm_disp.columns]
        st.dataframe(
            rfm_disp[show_cols].rename(
                columns={
                    "customer_id": "Customer ID",
                    "recency": "Recency (days)",
                    "frequency": "Orders",
                    "monetary": "Lifetime Spend (₹)",
                    "rfm_score": "RFM Score",
                    "segment_label": "Segment",
                }
            ),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Lifetime Spend (₹)": st.column_config.NumberColumn(format="₹%,.0f"),
                "RFM Score": st.column_config.ProgressColumn(min_value=1.0, max_value=5.0, format="%.2f"),
            },
        )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5: RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════

def page_recommendations() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    df = st.session_state["df"]
    pref_matrix = st.session_state["pref_matrix"]
    rfm = st.session_state["rfm"]

    page_hero(
        "05 · PERSONALISATION ENGINE",
        "Customer Product Recommendations",
        "Collaborative filtering augmented with category-affinity weighting tailored to each buyer.",
        meta_items=[
            ("Profiles", f"{len(pref_matrix):,}"),
            ("Catalog", f"{df['product_name'].nunique()} SKUs"),
        ],
    )

    customers = sorted(df["customer_id"].unique().tolist())
    c_sel, c_slider = st.columns([2, 1], gap="medium")
    with c_sel:
        sel_cust = st.selectbox("Select Customer Account", customers, key="rec_cust_select")
    with c_slider:
        n_recs = st.slider("Recommendations", 3, 9, 6, key="rec_n_slider")

    if sel_cust:
        cust_rfm = rfm[rfm["customer_id"] == sel_cust]
        if not cust_rfm.empty:
            row = cust_rfm.iloc[0]
            seg = row["segment"]
            structured_dark_panel(
                f"Customer Dossier · {sel_cust}",
                f"""
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;">
                  <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-radius:8px;padding:12px;">
                    <div style="font-size:0.66rem;color:{TEXT_ON_DARK_MUTE};text-transform:uppercase;letter-spacing:0.08em;">Segment Tier</div>
                    <div style="margin-top:6px;">{segment_badge(seg)}</div>
                  </div>
                  <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-radius:8px;padding:12px;">
                    <div style="font-size:0.66rem;color:{TEXT_ON_DARK_MUTE};text-transform:uppercase;letter-spacing:0.08em;">Lifetime Spend</div>
                    <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.25rem;font-weight:700;color:{TEXT_ON_DARK};margin-top:4px;">₹{row['monetary']:,.0f}</div>
                  </div>
                  <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-radius:8px;padding:12px;">
                    <div style="font-size:0.66rem;color:{TEXT_ON_DARK_MUTE};text-transform:uppercase;letter-spacing:0.08em;">Orders Placed</div>
                    <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.25rem;font-weight:700;color:{TEXT_ON_DARK};margin-top:4px;">{int(row['frequency'])}</div>
                  </div>
                  <div style="background:{CHARCOAL_ALT};border:1px solid {CHARCOAL_BORDER};border-radius:8px;padding:12px;">
                    <div style="font-size:0.66rem;color:{TEXT_ON_DARK_MUTE};text-transform:uppercase;letter-spacing:0.08em;">Days Since Last Order</div>
                    <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.25rem;font-weight:700;color:{ACCENT_LT};margin-top:4px;">{int(row['recency'])} days</div>
                  </div>
                </div>
                """,
                badge=f"RFM {row['rfm_score']:.2f}",
            )

        cust_hist = df[df["customer_id"] == sel_cust]
        with st.expander(f"Purchase History ({len(cust_hist)} line items)"):
            hist_disp = cust_hist[["order_date", "product_name", "category", "quantity", "order_value"]].copy()
            hist_disp["order_date"] = hist_disp["order_date"].dt.strftime("%Y-%m-%d")
            hist_disp.columns = ["Order Date", "Product", "Category", "Qty", "Order Value (₹)"]
            st.dataframe(
                hist_disp.sort_values("Order Date", ascending=False).head(25),
                use_container_width=True,
                hide_index=True,
                column_config={"Order Value (₹)": st.column_config.NumberColumn(format="₹%,.2f")},
            )

        section_header(
            "Next-Best Product Suggestions",
            f"Top {n_recs} unpurchased items aligned with {sel_cust}'s category preferences and peer cohort.",
            eyebrow="Personalised Output",
        )
        recs = segmentation.recommend_for_customer(sel_cust, df, pref_matrix, n=n_recs)
        if recs:
            rec_cols = st.columns(min(len(recs), 3), gap="medium")
            for i, rec in enumerate(recs):
                with rec_cols[i % len(rec_cols)]:
                    recommendation_card(i + 1, rec)

    st.markdown("---")
    with st.container(border=True):
        section_header(
            "Most Recommended Products Across Customer Base",
            "Products surfacing most frequently across all customer recommendation profiles.",
            eyebrow="Aggregate Demand Signal",
        )
        all_recs = segmentation.bulk_recommendations(df, pref_matrix, n=5)
        if not all_recs.empty:
            top_rec_prods = (
                all_recs.groupby("product")
                .size()
                .sort_values(ascending=False)
                .head(10)
                .reset_index(name="Recommended Customers")
            )
            top_rec_prods.columns = ["Product", "Recommended Customers"]
            st.dataframe(top_rec_prods, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6: SMART ALERTS
# ══════════════════════════════════════════════════════════════════════════════

def page_alerts() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    alert_list = st.session_state["alert_list"]
    al_sum = alerts.alerts_summary(alert_list)

    page_hero(
        "06 · RISK & OPPORTUNITY MONITOR",
        "Smart Business Alerts",
        "Automated rule-based detection for revenue dips, fast-moving stock velocity, high-value churn risk, and product quality flags.",
        meta_items=[
            ("Total", f"{al_sum['total']}"),
            ("Important", f"{al_sum['critical']}"),
            ("Warnings", f"{al_sum['warning']}"),
        ],
    )

    kpi_grid([
        {
            "label": "Total Active Alerts",
            "value": f"{al_sum['total']}",
            "sub": "across 6 diagnostic rules",
        },
        {
            "label": "Important / Critical",
            "value": f"{al_sum['critical']}",
            "delta": "Action Required" if al_sum["critical"] else "Clear",
            "delta_type": "neg" if al_sum["critical"] else "pos",
            "featured": True,
        },
        {
            "label": "Operational Warnings",
            "value": f"{al_sum['warning']}",
            "sub": "restock, churn & return flags",
        },
        {
            "label": "Positive / Peak Signals",
            "value": f"{al_sum['info']}",
            "sub": "seasonal surge detections",
        },
    ])

    with st.container(border=True):
        col_f1, col_f2, col_f3 = st.columns([1, 1.3, 1.2])
        with col_f1:
            sev_filter = st.multiselect(
                "Severity",
                ["critical", "warning", "info"],
                default=["critical", "warning", "info"],
                format_func=lambda s: {"critical": "Important / Critical", "warning": "Warning", "info": "Positive"}.get(s, s),
                key="alerts_sev_filter",
            )
        with col_f2:
            type_options = sorted(set(a["type"] for a in alert_list))
            type_filter = st.multiselect("Rule Type", type_options, default=type_options, key="alerts_type_filter")
        with col_f3:
            search_q = st.text_input("Search Title / Entity", placeholder="e.g. CUST0104 or Smart Watch", key="alerts_search")

    filtered_alerts = [
        a
        for a in alert_list
        if a["severity"] in sev_filter
        and a["type"] in type_filter
        and (
            not search_q.strip()
            or search_q.lower() in a["title"].lower()
            or search_q.lower() in a["message"].lower()
        )
    ]

    if not filtered_alerts:
        st.info("No alerts match your current filter selection.")
        return

    section_header(f"Alert Feed ({len(filtered_alerts)})", eyebrow="Prioritised Queue")
    for a in filtered_alerts:
        alert_banner(a, show_detail=True)

    with st.expander("Tabular Alert Register"):
        alerts_df = pd.DataFrame([
            {
                "Rule Type": a.get("type", ""),
                "Severity": "IMPORTANT" if a.get("severity") == "critical" else a.get("severity", "").upper(),
                "Title": a.get("title", ""),
                "Message": a.get("message", ""),
            }
            for a in filtered_alerts
        ])
        st.dataframe(alerts_df, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 7: FORECAST & ADVANCED ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════

def page_forecast() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    df = st.session_state["df"]
    ms = st.session_state["monthly"]

    page_hero(
        "07 · PREDICTIVE & BASKET SUITE",
        "Revenue Forecast & Advanced Analytics",
        "Polynomial trend forecasting, Apriori market basket association rules, and temporal demand heatmaps.",
        meta_items=[
            ("History", f"{len(ms)} Months"),
            ("Unique Orders", f"{df['order_id'].nunique():,}"),
        ],
    )

    tab1, tab2, tab3 = st.tabs([
        "Revenue Forecast",
        "Market Basket Rules",
        "Peak Demand Heatmap",
    ])

    with tab1:
        with st.container(border=True):
            col_c1, col_c2 = st.columns(2)
            with col_c1:
                poly_degree = st.slider("Polynomial Degree", 1, 4, 2, key="fc_degree")
            with col_c2:
                n_future = st.slider("Forecast Horizon (Months)", 1, 6, 3, key="fc_horizon")

        ms_data = forecasting.prepare_forecast_data(ms)
        model, poly, ms_fitted, mape = forecasting.train_forecast(ms_data, degree=poly_degree)
        future = forecasting.forecast_next_months(model, poly, ms_fitted, n=n_future)

        next_rev = future.iloc[0]["predicted_revenue"] if len(future) else 0.0
        horizon_sum = future["predicted_revenue"].sum() if len(future) else 0.0
        kpi_grid([
            {
                "label": "Next Month Projection",
                "value": f"₹{next_rev:,.0f}",
                "delta": str(future.iloc[0]["month_label"]) if len(future) else "",
                "delta_type": "pos",
                "featured": True,
            },
            {
                "label": f"{n_future}-Month Cumulative",
                "value": f"₹{horizon_sum:,.0f}",
                "sub": "projected revenue",
            },
            {
                "label": "Training Fit (MAPE)",
                "value": f"{mape:.1f}%",
                "sub": "lower indicates tighter fit",
            },
            {
                "label": "Model Complexity",
                "value": f"Degree {poly_degree}",
                "sub": f"fitted on {len(ms)} months",
            },
        ])

        with st.container(border=True):
            st.plotly_chart(
                forecasting.plotly_forecast(ms_fitted, future, height=400),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

        with st.container(border=True):
            section_header("Forecast Schedule", eyebrow="Monthly Projections")
            future_disp = future[["month_label", "predicted_revenue"]].copy()
            future_disp.columns = ["Month", "Predicted Revenue (₹)"]
            st.dataframe(
                future_disp,
                use_container_width=True,
                hide_index=True,
                column_config={"Predicted Revenue (₹)": st.column_config.NumberColumn(format="₹%,.0f")},
            )

    with tab2:
        with st.container(border=True):
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                min_support = st.slider(
                    "Minimum Support", 0.01, 0.20, 0.03, 0.01,
                    help="Fraction of multi-item orders containing both products",
                    key="mb_support",
                )
            with col_b2:
                min_conf = st.slider(
                    "Minimum Confidence", 0.10, 0.90, 0.30, 0.05,
                    help="Conditional probability P(Consequent | Antecedent)",
                    key="mb_conf",
                )

        with st.spinner("Computing Apriori association rules…"):
            basket = forecasting.build_basket(df)
            if basket is None:
                st.warning("Too few multi-item orders for Market Basket Analysis (orders require ≥ 2 distinct items).")
            else:
                rules = forecasting.run_apriori(basket, min_support=min_support, min_confidence=min_conf)
                if rules.empty:
                    st.info("No association rules met the selected thresholds. Try lowering Minimum Support.")
                else:
                    col_mb1, col_mb2 = st.columns([1.15, 1], gap="medium")
                    with col_mb1:
                        with st.container(border=True):
                            section_header(f"Association Rules ({len(rules)})", eyebrow="Co-Purchase Pairs")
                            disp_rules = rules[["antecedents", "consequents", "support", "confidence", "lift"]].copy()
                            disp_rules.columns = ["If Customer Buys", "They Also Buy", "Support", "Confidence", "Lift"]
                            st.dataframe(
                                disp_rules.head(30),
                                use_container_width=True,
                                hide_index=True,
                                column_config={
                                    "Support": st.column_config.NumberColumn(format="%.3f"),
                                    "Confidence": st.column_config.ProgressColumn(min_value=0.0, max_value=1.0, format="%.2f"),
                                    "Lift": st.column_config.NumberColumn(format="%.2fx"),
                                },
                            )
                    with col_mb2:
                        with st.container(border=True):
                            st.plotly_chart(
                                forecasting.plotly_basket_lift(rules, height=400),
                                use_container_width=True,
                                config=PLOTLY_CONFIG,
                            )

    with tab3:
        if df["hour"].nunique() <= 1:
            st.info(
                "Order timestamps contain date only (hours default to 00:00). "
                "The matrix below reflects revenue intensity across days of the week."
            )
        col_hm, col_dow = st.columns([1.35, 1], gap="medium")
        with col_hm:
            with st.container(border=True):
                st.plotly_chart(
                    forecasting.plotly_peak_heatmap(df, height=360),
                    use_container_width=True,
                    config=PLOTLY_CONFIG,
                )
        with col_dow:
            with st.container(border=True):
                st.plotly_chart(
                    forecasting.plotly_day_of_week(df, height=360),
                    use_container_width=True,
                    config=PLOTLY_CONFIG,
                )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 8: EXPORT REPORTS
# ══════════════════════════════════════════════════════════════════════════════

def page_export() -> None:
    if not st.session_state["data_loaded"]:
        _render_onboarding()
        return

    kpis = st.session_state["kpis"]
    monthly = st.session_state["monthly"]
    top_prods = st.session_state["top_prods"]
    city_perf = st.session_state["city_perf"]
    rfm = st.session_state["rfm"]
    alert_list = st.session_state["alert_list"]
    df = st.session_state["df"]

    page_hero(
        "08 · EXECUTIVE REPORTING",
        "Export Reports & Clean Data",
        "Compile multi-sheet Excel workbooks, branded executive PDF briefs, or download the cleaned dataset.",
        meta_items=[
            ("Rows Ready", f"{len(df):,}"),
            ("Columns", f"{len(df.columns)}"),
        ],
    )

    col_xl, col_pdf = st.columns(2, gap="large")

    with col_xl:
        st.markdown(
            _html(
                f"""
        <div class="ssi-export-card">
          <div class="ssi-export-head">
            <span class="title">Executive Excel Workbook</span>
            <span class="ext">.XLSX</span>
          </div>
          <div class="ssi-export-body">
            <div style="font-size:0.84rem;color:{TEXT};line-height:1.75;">
              Includes 6 formatted analytical worksheets:
              <ul style="margin:6px 0 0 0;padding-left:18px;color:{TEXT_MUTE};">
                <li>KPI Summary &amp; Metadata</li>
                <li>Monthly Trend &amp; Moving Averages</li>
                <li>Top Products Composite Scorecard</li>
                <li>City Performance Breakdown</li>
                <li>RFM Customer Segments</li>
                <li>Prioritised Smart Alerts</li>
              </ul>
            </div>
          </div>
        </div>
        """
            ),
            unsafe_allow_html=True,
        )
        if st.button("Build Excel Workbook", key="exp_build_xlsx", icon=":material/table_view:", type="primary", use_container_width=True):
            with st.spinner("Generating Excel workbook…"):
                st.session_state["xlsx_bytes"] = exporter.export_excel(
                    kpis, monthly, top_prods, city_perf, rfm, alert_list
                )
        if st.session_state["xlsx_bytes"] is not None:
            st.download_button(
                "Download Excel Report (.xlsx)",
                data=st.session_state["xlsx_bytes"],
                file_name=f"smart_sales_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="exp_dl_xlsx",
                use_container_width=True,
            )

    with col_pdf:
        st.markdown(
            _html(
                f"""
        <div class="ssi-export-card">
          <div class="ssi-export-head">
            <span class="title">Executive Summary Brief</span>
            <span class="ext">.PDF</span>
          </div>
          <div class="ssi-export-body">
            <div style="font-size:0.84rem;color:{TEXT};line-height:1.75;">
              Branded boardroom-ready PDF summary featuring:
              <ul style="margin:6px 0 0 0;padding-left:18px;color:{TEXT_MUTE};">
                <li>Charcoal &amp; Earthy Brown branded header</li>
                <li>Key Performance Indicator ledger</li>
                <li>Monthly revenue trajectory table</li>
                <li>Top performing SKUs overview</li>
                <li>Critical &amp; warning operational alerts</li>
              </ul>
            </div>
          </div>
        </div>
        """
            ),
            unsafe_allow_html=True,
        )
        if st.button("Build PDF Brief", key="exp_build_pdf", icon=":material/picture_as_pdf:", type="primary", use_container_width=True):
            with st.spinner("Compiling PDF brief…"):
                st.session_state["pdf_bytes"] = exporter.export_pdf(
                    kpis, monthly, top_prods, alert_list
                )
        if st.session_state["pdf_bytes"] is not None:
            pdf_bytes = st.session_state["pdf_bytes"]
            is_pdf = pdf_bytes[:4] == b"%PDF"
            ext = "pdf" if is_pdf else "txt"
            mime = "application/pdf" if is_pdf else "text/plain"
            st.download_button(
                f"Download Summary Brief (.{ext})",
                data=pdf_bytes,
                file_name=f"smart_sales_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.{ext}",
                mime=mime,
                key="exp_dl_pdf",
                use_container_width=True,
            )

    st.markdown("---")
    with st.container(border=True):
        section_header(
            "Cleaned Dataset Preview & CSV Export",
            f"Showing first 100 of {len(df):,} records across {len(df.columns)} engineered columns.",
            eyebrow="Raw Data Extract",
        )
        st.dataframe(df.head(100), use_container_width=True, hide_index=True)
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Cleaned Dataset (.csv)",
            data=csv_bytes,
            file_name="cleaned_sales_data.csv",
            mime="text/csv",
            key="exp_dl_csv",
        )


# ══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════════════════════════

PAGE_MAP = {
    "overview":        page_overview,
    "trends":          page_trends,
    "products":        page_products,
    "segmentation":    page_segmentation,
    "recommendations": page_recommendations,
    "alerts":          page_alerts,
    "forecast":        page_forecast,
    "export":          page_export,
}

active_slug = st.session_state["current_page"]
if active_slug not in PAGE_MAP:
    active_slug = "overview"

# Top editorial context bar
if st.session_state["data_loaded"]:
    _df = st.session_state["df"]
    _raw = st.session_state["raw_df"]
    _dmin = _df["order_date"].min().strftime("%b %Y")
    _dmax = _df["order_date"].max().strftime("%b %Y")
    _date_span = f"{_dmin} – {_dmax}" if _dmin != _dmax else _dmin
    _crit = alerts.alerts_summary(st.session_state["alert_list"])["critical"]
    top_context_bar(
        page_label=PAGE_TITLES[active_slug],
        data_loaded=True,
        active_rows=len(_df),
        raw_rows=len(_raw),
        date_range=_date_span,
        active_filter_text=st.session_state["active_filter_text"],
        critical_count=_crit,
    )
else:
    top_context_bar(page_label=PAGE_TITLES[active_slug], data_loaded=False)

PAGE_MAP[active_slug]()
