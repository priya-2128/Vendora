"""
analytics.py
Trend analysis, product performance, and city-level insights.
Provides both Matplotlib Figures (for headless/smoke tests) and interactive Plotly Figures.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

# ── 60:30:10 Palette ──────────────────────────────────────────────────────────
BG        = "#F5F2ED"   # 60% Off-White canvas
SURFACE   = "#FFFFFF"   # Elevated card surface
PLOT_BG   = "#FAF8F5"   # Plot interior
CHARCOAL  = "#18191A"   # 30% Charcoal Black
ACCENT    = "#87482D"   # 10% Earthy Brown
ACCENT_LT = "#B86B49"
STONE     = "#EAE4DB"
BORDER    = "#DDD6CA"
TEXT      = "#18191A"
TEXT_MUTE = "#6B665F"
SUCCESS   = "#2D6A4F"


def _apply_theme(fig: plt.Figure, ax):
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PLOT_BG)
    ax.tick_params(colors=TEXT_MUTE, labelsize=9)
    ax.xaxis.label.set_color(CHARCOAL)
    ax.yaxis.label.set_color(CHARCOAL)
    ax.title.set_color(CHARCOAL)
    ax.grid(axis="y", color="#E6E0D6", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)
    for spine_name, spine in ax.spines.items():
        if spine_name in ("top", "right"):
            spine.set_visible(False)
        else:
            spine.set_edgecolor(BORDER)


def _apply_theme_axes(fig, axes):
    fig.patch.set_facecolor(BG)
    for ax in (axes if hasattr(axes, "__iter__") else [axes]):
        _apply_theme(fig, ax)


# ══════════════════════════════════════════════════════════════════════════════
# 1.  MONTHLY SALES TREND
# ══════════════════════════════════════════════════════════════════════════════

def monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    ms = (df.groupby("month_label")
            .agg(revenue=("order_value", "sum"),
                 orders=("order_id", "count"))
            .reset_index()
            .sort_values("month_label"))
    ms["moving_avg_3"]   = ms["revenue"].rolling(3,  min_periods=1).mean()
    ms["moving_avg_6"]   = ms["revenue"].rolling(6,  min_periods=1).mean()
    ms["mom_growth_pct"] = ms["revenue"].pct_change() * 100
    return ms


def plot_monthly_trend(ms: pd.DataFrame) -> plt.Figure:
    fig, ax1 = plt.subplots(figsize=(11, 4.5))
    ax2 = ax1.twinx()

    ax1.bar(ms["month_label"], ms["revenue"],
            color=ACCENT, alpha=0.82, label="Monthly Revenue", zorder=2)
    ax1.plot(ms["month_label"], ms["moving_avg_3"],
             color=CHARCOAL, linewidth=2.2, marker="o", markersize=4,
             label="3-Month MA", zorder=3)
    ax1.plot(ms["month_label"], ms["moving_avg_6"],
             color="#7D6E63", linewidth=1.6, linestyle="--",
             label="6-Month MA", zorder=3)

    ax2.plot(ms["month_label"], ms["mom_growth_pct"],
             color=SUCCESS, linewidth=1.5, linestyle=":", marker="s",
             markersize=3, label="MoM Growth %")
    ax2.axhline(0, color=BORDER, linewidth=0.8)
    ax2.set_ylabel("MoM Growth %", color=SUCCESS, fontsize=9)
    ax2.tick_params(colors=SUCCESS, labelsize=8)

    ax1.set_title("Monthly Revenue Trend with Moving Averages", fontsize=12, fontweight="bold", pad=12)
    ax1.set_xlabel("Month")
    ax1.set_ylabel("Revenue (₹)")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f"₹{x/1e6:.1f}M" if x >= 1e6 else f"₹{x/1e3:.0f}K"
    ))
    plt.xticks(rotation=45, ha="right")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2,
               facecolor=SURFACE, edgecolor=BORDER, labelcolor=CHARCOAL, fontsize=8, loc="upper left")

    _apply_theme(fig, ax1)
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["right"].set_edgecolor(BORDER)

    fig.tight_layout()
    return fig


def plotly_monthly_trend(ms: pd.DataFrame, height: int = 380):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=ms["month_label"],
            y=ms["revenue"],
            name="Monthly Revenue",
            marker_color=ACCENT,
            opacity=0.86,
            customdata=ms["orders"],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Revenue: ₹%{y:,.0f}<br>"
                "Orders: %{customdata:,}<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=ms["month_label"],
            y=ms["moving_avg_3"],
            name="3M Moving Avg",
            mode="lines+markers",
            line=dict(color=CHARCOAL, width=2.5),
            marker=dict(size=5, color=CHARCOAL),
            hovertemplate="<b>%{x}</b><br>3M MA: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=ms["month_label"],
            y=ms["moving_avg_6"],
            name="6M Moving Avg",
            mode="lines",
            line=dict(color="#8A7E72", width=1.8, dash="dot"),
            hovertemplate="<b>%{x}</b><br>6M MA: ₹%{y:,.0f}<extra></extra>",
        )
    )
    if "mom_growth_pct" in ms.columns and ms["mom_growth_pct"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=ms["month_label"],
                y=ms["mom_growth_pct"],
                name="MoM Growth %",
                mode="lines+markers",
                yaxis="y2",
                line=dict(color=SUCCESS, width=1.5, dash="dash"),
                marker=dict(size=4, color=SUCCESS),
                hovertemplate="<b>%{x}</b><br>MoM Growth: %{y:+.1f}%<extra></extra>",
            )
        )

    theme_plotly(fig, height=height)
    fig.update_layout(
        title=dict(text="Monthly Revenue & Moving Averages", y=0.96, yanchor="top"),
        margin=dict(l=16, r=20, t=76, b=24),
        legend=dict(orientation="h", y=1.01, yanchor="bottom", x=0, xanchor="left"),
        barmode="overlay",
        yaxis=dict(title="Revenue (₹)", tickprefix="₹"),
        yaxis2=dict(
            title="MoM %",
            overlaying="y",
            side="right",
            showgrid=False,
            ticksuffix="%",
            tickfont=dict(color=SUCCESS, size=10),
            title_font=dict(color=SUCCESS, size=11),
            zeroline=True,
            zerolinecolor=BORDER,
        ),
        xaxis=dict(tickangle=-35),
    )
    return fig


def plotly_quarterly_revenue(qtr: pd.DataFrame, height: int = 330):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    max_rev = qtr["revenue"].max() if len(qtr) else 0
    colors = [ACCENT if r >= max_rev * 0.92 else CHARCOAL for r in qtr["revenue"]]

    fig = go.Figure(
        go.Bar(
            x=qtr["Period"],
            y=qtr["revenue"],
            marker_color=colors,
            text=[f"₹{v/1e3:.0f}K" if v < 1e6 else f"₹{v/1e6:.2f}M" for v in qtr["revenue"]],
            textposition="outside",
            textfont=dict(size=10, color=CHARCOAL),
            customdata=qtr["orders"],
            hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.0f}<br>Orders: %{customdata:,}<extra></extra>",
        )
    )
    theme_plotly(fig, height=height, show_legend=False)
    fig.update_layout(
        title="Quarterly Revenue Breakdown",
        yaxis=dict(title="Revenue (₹)", tickprefix="₹"),
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# 2.  TOP PRODUCTS
# ══════════════════════════════════════════════════════════════════════════════

def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    prod = (df.groupby("product_name")
              .agg(total_revenue=("order_value", "sum"),
                   total_units=("quantity",    "sum"),
                   avg_rating=("rating",        "mean") if "rating" in df.columns else ("order_value", "count"),
                   order_count=("order_id",     "count"))
              .reset_index())
    months = df["month_label"].sort_values().unique()
    if len(months) >= 2:
        last2 = months[-2:]
        rev_m1 = df[df["month_label"] == last2[0]].groupby("product_name")["order_value"].sum()
        rev_m2 = df[df["month_label"] == last2[1]].groupby("product_name")["order_value"].sum()
        growth = ((rev_m2 - rev_m1) / rev_m1.replace(0, np.nan) * 100).rename("growth_pct")
        prod = prod.merge(growth, on="product_name", how="left")
    else:
        prod["growth_pct"] = 0.0

    prod["growth_pct"] = prod["growth_pct"].fillna(0)
    if "avg_rating" not in prod.columns:
        prod["avg_rating"] = 3.5

    for col in ["total_revenue", "total_units", "growth_pct"]:
        prod[f"rank_{col}"] = prod[col].rank(pct=True)
    prod["score"] = (prod["rank_total_revenue"] * 0.50 +
                     prod["rank_total_units"]   * 0.30 +
                     prod["rank_growth_pct"]    * 0.20)
    return prod.sort_values("score", ascending=False).head(n).reset_index(drop=True)


def plot_top_products(tp: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    ax = axes[0]
    colors = [ACCENT if i == 0 else CHARCOAL if i < 3 else "#8E867C" for i in range(len(tp))]
    ax.barh(tp["product_name"][::-1], tp["total_revenue"][::-1],
            color=colors[::-1], edgecolor=BG)
    ax.set_title("Top Products — Revenue", fontsize=11, fontweight="bold")
    ax.set_xlabel("Revenue (₹)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e3:.0f}K"))

    ax2 = axes[1]
    score_colors = [ACCENT if s >= tp["score"].quantile(0.75) else CHARCOAL if s >= tp["score"].median() else "#9A9186" for s in tp["score"]]
    ax2.barh(tp["product_name"][::-1], tp["score"][::-1],
             color=score_colors[::-1], edgecolor=BG)
    ax2.set_title("Composite Score (Revenue 50% + Units 30% + Growth 20%)", fontsize=10, fontweight="bold")
    ax2.set_xlabel("Score")

    _apply_theme_axes(fig, axes)
    for a in axes:
        a.grid(axis="x", color="#E6E0D6", linewidth=0.7, alpha=0.8)
        a.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def plotly_top_products_revenue(tp: pd.DataFrame, height: int = 400):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    df_p = tp.iloc[::-1].reset_index(drop=True)
    n = len(df_p)
    colors = [ACCENT if idx == n - 1 else (CHARCOAL if idx >= n - 3 else "#968E83") for idx in range(n)]

    fig = go.Figure(
        go.Bar(
            x=df_p["total_revenue"],
            y=df_p["product_name"],
            orientation="h",
            marker_color=colors,
            cliponaxis=False,
            text=[f"₹{v/1e3:.0f}K" for v in df_p["total_revenue"]],
            textposition="outside",
            textfont=dict(size=10, color=CHARCOAL),
            customdata=np.stack([df_p["total_units"], df_p["avg_rating"]], axis=-1),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Revenue: ₹%{x:,.0f}<br>"
                "Units Sold: %{customdata[0]:,.0f}<br>"
                "Avg Rating: %{customdata[1]:.2f}/5<extra></extra>"
            ),
        )
    )
    theme_plotly(fig, height=height, show_legend=False)
    max_rev = float(df_p["total_revenue"].max()) if len(df_p) else 1.0
    fig.update_layout(
        title="Top Products by Revenue",
        margin=dict(l=16, r=28, t=54, b=20),
        xaxis=dict(title="Revenue (₹)", tickprefix="₹", range=[0, max_rev * 1.24]),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E7E1D7")
    fig.update_yaxes(showgrid=False)
    return fig


def plotly_top_products_score(tp: pd.DataFrame, height: int = 400):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    df_p = tp.iloc[::-1].reset_index(drop=True)
    n = len(df_p)
    colors = [ACCENT if idx == n - 1 else (CHARCOAL if idx >= n - 3 else "#968E83") for idx in range(n)]

    fig = go.Figure(
        go.Bar(
            x=df_p["score"],
            y=df_p["product_name"],
            orientation="h",
            marker_color=colors,
            cliponaxis=False,
            text=[f"{v:.2f}" for v in df_p["score"]],
            textposition="outside",
            textfont=dict(size=10, color=CHARCOAL),
            customdata=df_p["growth_pct"],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Composite Score: %{x:.3f}<br>"
                "MoM Growth: %{customdata:+.1f}%<extra></extra>"
            ),
        )
    )
    theme_plotly(fig, height=height, show_legend=False)
    fig.update_layout(
        title="Composite Score (50% Rev · 30% Units · 20% Growth)",
        margin=dict(l=16, r=24, t=54, b=20),
        xaxis=dict(title="Score (0–1)", range=[0, min(1.18, max(1.05, float(df_p["score"].max()) * 1.18))]),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E7E1D7")
    fig.update_yaxes(showgrid=False)
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# 3.  CITY PERFORMANCE
# ══════════════════════════════════════════════════════════════════════════════

def city_performance(df: pd.DataFrame) -> pd.DataFrame:
    city = (df.groupby("city")
              .agg(total_revenue=("order_value", "sum"),
                   total_orders=("order_id",     "count"),
                   avg_order_value=("order_value", "mean"))
              .reset_index()
              .sort_values("total_revenue", ascending=False))
    city["revenue_share_pct"] = city["total_revenue"] / city["total_revenue"].sum() * 100
    return city.reset_index(drop=True)


def plot_city_performance(city: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    ax_pie = axes[0]
    top_n = city.head(8)
    palette = [ACCENT, CHARCOAL, ACCENT_LT, "#494640", "#C5896D",
               "#756E66", "#D9B9A6", "#ACA399"]
    wedges, texts, autotexts = ax_pie.pie(
        top_n["total_revenue"],
        labels=top_n["city"],
        autopct="%1.1f%%",
        colors=palette[:len(top_n)],
        startangle=140,
        textprops={"color": CHARCOAL, "fontsize": 8},
        wedgeprops={"edgecolor": BG, "linewidth": 1.8},
    )
    for at in autotexts:
        at.set_color("#FFFFFF")
        at.set_fontsize(8)
    ax_pie.set_title("Revenue Share by City", fontsize=11, fontweight="bold", color=CHARCOAL)
    ax_pie.set_facecolor(BG)

    ax_bar = axes[1]
    ax_bar.bar(city["city"], city["avg_order_value"],
               color=ACCENT, alpha=0.85, edgecolor=BG)
    ax_bar.set_title("Avg Order Value by City", fontsize=11, fontweight="bold")
    ax_bar.set_xlabel("City")
    ax_bar.set_ylabel("Avg Order Value (₹)")
    ax_bar.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}"))
    plt.setp(ax_bar.get_xticklabels(), rotation=40, ha="right", fontsize=8)

    _apply_theme_axes(fig, [axes[1]])
    fig.patch.set_facecolor(BG)
    axes[0].set_facecolor(BG)
    fig.tight_layout()
    return fig


def plotly_city_performance(city: pd.DataFrame, metric: str = "total_revenue", height: int = 380):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    df_c = city.sort_values(metric, ascending=True).reset_index(drop=True)
    n = len(df_c)
    colors = [ACCENT if i == n - 1 else (CHARCOAL if i >= n - 3 else "#9B9389") for i in range(n)]

    if metric == "avg_order_value":
        title = "Average Order Value by City"
        x_title = "Avg Order Value (₹)"
        texts = [f"₹{v:,.0f}" for v in df_c[metric]]
    else:
        title = "City Revenue & Market Share"
        x_title = "Total Revenue (₹)"
        texts = [f"₹{v/1e3:.0f}K ({s:.1f}%)" for v, s in zip(df_c["total_revenue"], df_c["revenue_share_pct"])]

    fig = go.Figure(
        go.Bar(
            x=df_c[metric],
            y=df_c["city"],
            orientation="h",
            marker_color=colors,
            cliponaxis=False,
            text=texts,
            textposition="outside",
            textfont=dict(size=10, color=CHARCOAL),
            customdata=np.stack([df_c["total_orders"], df_c["avg_order_value"], df_c["revenue_share_pct"]], axis=-1),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Revenue: ₹%{x:,.0f}<br>"
                "Orders: %{customdata[0]:,.0f}<br>"
                "Avg Order Value: ₹%{customdata[1]:,.0f}<br>"
                "Share: %{customdata[2]:.1f}%<extra></extra>"
            ),
        )
    )
    theme_plotly(fig, height=height, show_legend=False)
    max_val = float(df_c[metric].max()) if len(df_c) else 1.0
    fig.update_layout(
        title=title,
        margin=dict(l=16, r=28, t=54, b=20),
        xaxis=dict(title=x_title, tickprefix="₹", range=[0, max_val * 1.28]),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E7E1D7")
    fig.update_yaxes(showgrid=False)
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# 4.  CATEGORY MIX
# ══════════════════════════════════════════════════════════════════════════════

def category_mix(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("category")
              .agg(revenue=("order_value", "sum"),
                   orders=("order_id", "count"))
              .reset_index()
              .sort_values("revenue", ascending=False))


def plot_category_mix(cat: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = [ACCENT if i == 0 else CHARCOAL if i == 1 else "#6E655D" if i == 2 else "#A59B8F" for i in range(len(cat))]
    ax.bar(cat["category"], cat["revenue"], color=colors, edgecolor=BG)
    ax.set_title("Revenue by Category", fontsize=11, fontweight="bold")
    ax.set_xlabel("Category")
    ax.set_ylabel("Revenue (₹)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e3:.0f}K"))
    plt.xticks(rotation=30, ha="right")
    _apply_theme(fig, ax)
    fig.tight_layout()
    return fig


def plotly_category_mix(cat: pd.DataFrame, as_donut: bool = True, height: int = 380):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    palette = [ACCENT, CHARCOAL, ACCENT_LT, "#4B4742", "#C98D70", "#7D766D", "#DEC2B1", "#B5ACA0"]
    if as_donut:
        total_rev = cat["revenue"].sum()
        center_lbl = f"₹{total_rev/1e6:.2f}M" if total_rev >= 1e6 else f"₹{total_rev/1e3:.0f}K"
        fig = go.Figure(
            go.Pie(
                labels=cat["category"],
                values=cat["revenue"],
                hole=0.58,
                marker=dict(colors=palette[:len(cat)], line=dict(color=SURFACE, width=2)),
                textinfo="percent",
                textfont=dict(size=11, color="#FFFFFF"),
                customdata=cat["orders"],
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Revenue: ₹%{value:,.0f} (%{percent})<br>"
                    "Orders: %{customdata:,}<extra></extra>"
                ),
            )
        )
        theme_plotly(fig, height=height, show_legend=True)
        fig.update_layout(
            title="Category Revenue Mix",
            margin=dict(l=16, r=16, t=48, b=88),
            legend=dict(orientation="h", y=-0.05, yanchor="top", x=0.5, xanchor="center"),
            annotations=[
                dict(
                    text=f"<b>{center_lbl}</b><br><span style='font-size:10px;color:{TEXT_MUTE}'>TOTAL</span>",
                    x=0.5, y=0.5, font=dict(size=15, color=CHARCOAL, family="Plus Jakarta Sans"),
                    showarrow=False,
                )
            ],
        )
        return fig

    fig = go.Figure(
        go.Bar(
            x=cat["category"],
            y=cat["revenue"],
            marker_color=palette[:len(cat)],
            text=[f"₹{v/1e3:.0f}K" for v in cat["revenue"]],
            textposition="outside",
            textfont=dict(size=10, color=CHARCOAL),
            customdata=cat["orders"],
            hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.0f}<br>Orders: %{customdata:,}<extra></extra>",
        )
    )
    theme_plotly(fig, height=height, show_legend=False)
    fig.update_layout(title="Revenue by Category", yaxis=dict(title="Revenue (₹)", tickprefix="₹"))
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# 5.  SUMMARY KPIs
# ══════════════════════════════════════════════════════════════════════════════

def compute_kpis(df: pd.DataFrame) -> dict:
    kpis = {
        "total_revenue":    df["order_value"].sum(),
        "total_orders":     df["order_id"].nunique(),
        "unique_customers": df["customer_id"].nunique(),
        "avg_order_value":  df["order_value"].mean(),
        "top_city":         df.groupby("city")["order_value"].sum().idxmax(),
        "top_product":      df.groupby("product_name")["order_value"].sum().idxmax(),
        "top_category":     df.groupby("category")["order_value"].sum().idxmax(),
    }
    if "rating" in df.columns:
        kpis["avg_rating"] = df["rating"].mean()
    if "returned" in df.columns:
        kpis["return_rate_pct"] = df["returned"].mean() * 100
    return kpis
