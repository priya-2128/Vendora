"""
forecasting.py
  1. Next-month revenue forecast via Polynomial Regression
  2. Market basket analysis (Apriori + Association Rules)
  3. Peak-hour / day-of-week heatmap
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.colors import LinearSegmentedColormap
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_absolute_percentage_error

# ── 60:30:10 Palette ──────────────────────────────────────────────────────────
BG        = "#F5F2ED"
SURFACE   = "#FFFFFF"
PLOT_BG   = "#FAF8F5"
CHARCOAL  = "#18191A"
ACCENT    = "#87482D"
STONE     = "#D5CEC2"
BORDER    = "#DDD6CA"
TEXT      = "#18191A"
TEXT_MUTE = "#6B665F"


# ══════════════════════════════════════════════════════════════════════════════
# 1.  SALES FORECASTING
# ══════════════════════════════════════════════════════════════════════════════

def prepare_forecast_data(monthly: pd.DataFrame) -> pd.DataFrame:
    """Add integer time index for regression."""
    ms = monthly.copy().sort_values("month_label").reset_index(drop=True)
    ms["t"] = np.arange(len(ms))
    return ms


def train_forecast(ms: pd.DataFrame, degree: int = 2):
    """
    Fit a polynomial regression on monthly revenue.
    Returns (model, poly_transformer, train_df, mape)
    """
    X = ms[["t"]].values
    y = ms["revenue"].values

    poly = PolynomialFeatures(degree=degree, include_bias=True)
    X_poly = poly.fit_transform(X)

    model = LinearRegression()
    model.fit(X_poly, y)

    y_pred = model.predict(X_poly)
    mape   = mean_absolute_percentage_error(y, y_pred) * 100 if len(y) > 2 else 0.0

    ms = ms.copy()
    ms["predicted"] = y_pred
    return model, poly, ms, mape


def forecast_next_months(model, poly, ms: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    """Return predicted revenue for the next n months."""
    last_t = ms["t"].max()
    last_period = pd.Period(ms["month_label"].iloc[-1], freq="M")

    rows = []
    for i in range(1, n + 1):
        t_new    = last_t + i
        period   = last_period + i
        X_new    = poly.transform([[t_new]])
        pred_rev = max(0.0, float(model.predict(X_new)[0]))
        rows.append({"month_label": str(period), "predicted_revenue": pred_rev, "t": t_new})
    return pd.DataFrame(rows)


def plot_forecast(ms: pd.DataFrame, future: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(11, 4.5))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PLOT_BG)

    ax.bar(ms["month_label"], ms["revenue"],
           color=STONE, alpha=0.95, label="Actual Revenue", zorder=2)
    ax.plot(ms["month_label"], ms["predicted"],
            color=CHARCOAL, linewidth=2.2, marker="o", markersize=4,
            label="Fitted Trend", zorder=3)

    ax.bar(future["month_label"], future["predicted_revenue"],
           color=ACCENT, alpha=0.92, label="Forecast", zorder=4,
           hatch="//", edgecolor=BG, linewidth=0.6)

    all_months  = list(ms["month_label"]) + list(future["month_label"])
    ax.set_xticks(range(len(all_months)))
    ax.set_xticklabels(all_months, rotation=45, ha="right", fontsize=8, color=TEXT_MUTE)

    ax.set_title("Revenue Forecast (Polynomial Regression)", fontsize=12, fontweight="bold", color=CHARCOAL, pad=10)
    ax.set_ylabel("Revenue (₹)", color=CHARCOAL)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f"₹{x/1e6:.1f}M" if x >= 1e6 else f"₹{x/1e3:.0f}K"
    ))
    ax.tick_params(colors=TEXT_MUTE, labelsize=8)
    ax.grid(axis="y", color="#E6E0D6", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(facecolor=SURFACE, edgecolor=BORDER, labelcolor=CHARCOAL, fontsize=8)
    for s_name, spine in ax.spines.items():
        if s_name in ("top", "right"):
            spine.set_visible(False)
        else:
            spine.set_edgecolor(BORDER)

    fig.tight_layout()
    return fig


def plotly_forecast(ms: pd.DataFrame, future: pd.DataFrame, height: int = 390):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=ms["month_label"],
            y=ms["revenue"],
            name="Actual Revenue",
            marker_color=STONE,
            hovertemplate="<b>%{x}</b><br>Actual: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=ms["month_label"],
            y=ms["predicted"],
            name="Fitted Trend",
            mode="lines+markers",
            line=dict(color=CHARCOAL, width=2.4),
            marker=dict(size=5, color=CHARCOAL),
            hovertemplate="<b>%{x}</b><br>Fitted: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=future["month_label"],
            y=future["predicted_revenue"],
            name="Forecast",
            marker=dict(color=ACCENT, line=dict(color=CHARCOAL, width=1.1)),
            opacity=0.92,
            cliponaxis=False,
            text=[f"₹{v/1e3:.0f}K" if v < 1e6 else f"₹{v/1e6:.2f}M" for v in future["predicted_revenue"]],
            textposition="outside",
            textfont=dict(size=10, color=ACCENT, family="Plus Jakarta Sans"),
            hovertemplate="<b>%{x} (Forecast)</b><br>Predicted: ₹%{y:,.0f}<extra></extra>",
        )
    )

    y_max = max(float(ms["revenue"].max()), float(future["predicted_revenue"].max()), 1.0)
    theme_plotly(fig, height=height, show_legend=True)
    fig.update_layout(
        title=dict(text="Revenue Trajectory & Forward Forecast", y=0.96, yanchor="top"),
        margin=dict(l=16, r=20, t=74, b=24),
        legend=dict(orientation="h", y=1.01, yanchor="bottom", x=0, xanchor="left"),
        yaxis=dict(title="Revenue (₹)", tickprefix="₹", range=[0, y_max * 1.15]),
        xaxis=dict(tickangle=-35),
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# 2.  MARKET BASKET ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

def build_basket(df: pd.DataFrame, min_items_per_order: int = 2) -> pd.DataFrame | None:
    """
    Build a boolean order × product matrix.
    Returns None if there are too few multi-item orders.
    """
    basket = (df.groupby(["order_id", "product_name"])["quantity"]
                .sum()
                .unstack(fill_value=0)
                .astype(bool))

    basket = basket[basket.sum(axis=1) >= min_items_per_order]
    if len(basket) < 10:
        return None
    return basket


def run_apriori(basket: pd.DataFrame, min_support: float = 0.02, min_confidence: float = 0.3):
    """
    Run Apriori and return association rules sorted by lift.
    Falls back gracefully if mlxtend is unavailable.
    """
    try:
        from mlxtend.frequent_patterns import apriori, association_rules
        frequent = apriori(basket, min_support=min_support, use_colnames=True)
        if frequent.empty:
            return pd.DataFrame()
        rules = association_rules(frequent, metric="confidence", min_threshold=min_confidence)
        rules["antecedents"] = rules["antecedents"].apply(lambda x: ", ".join(sorted(x)))
        rules["consequents"] = rules["consequents"].apply(lambda x: ", ".join(sorted(x)))
        return rules.sort_values("lift", ascending=False).reset_index(drop=True)
    except ImportError:
        return pd.DataFrame(columns=["antecedents", "consequents", "support", "confidence", "lift"])


def plotly_basket_lift(rules: pd.DataFrame, height: int = 380):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    top_rules = rules.head(10).iloc[::-1].reset_index(drop=True)
    n = len(top_rules)
    labels = [f"{r['antecedents']}  →  {r['consequents']}" for _, r in top_rules.iterrows()]
    colors = [ACCENT if i >= n - 3 else CHARCOAL for i in range(n)]

    fig = go.Figure(
        go.Bar(
            x=top_rules["lift"],
            y=labels,
            orientation="h",
            marker_color=colors,
            cliponaxis=False,
            text=[f"{v:.2f}x" for v in top_rules["lift"]],
            textposition="outside",
            textfont=dict(size=10, color=CHARCOAL),
            customdata=np.stack([top_rules["support"], top_rules["confidence"]], axis=-1),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Lift: %{x:.2f}x<br>"
                "Support: %{customdata[0]:.3f}<br>"
                "Confidence: %{customdata[1]:.2f}<extra></extra>"
            ),
        )
    )
    theme_plotly(fig, height=height, show_legend=False)
    fig.update_layout(
        title="Top Association Rules by Lift",
        xaxis=dict(title="Lift Multiplier", range=[0, float(top_rules["lift"].max()) * 1.22]),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E7E1D7")
    fig.update_yaxes(showgrid=False)
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# 3.  PEAK-HOUR / DAY-OF-WEEK HEATMAP
# ══════════════════════════════════════════════════════════════════════════════

DAY_NAMES  = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
HOUR_RANGE = list(range(0, 24))


def build_heatmap_data(df: pd.DataFrame) -> pd.DataFrame:
    """Return pivot: rows=hour, cols=day_of_week, values=revenue."""
    pivot = (df.groupby(["hour", "day_of_week"])["order_value"]
               .sum()
               .unstack(fill_value=0))
    for d in range(7):
        if d not in pivot.columns:
            pivot[d] = 0
    pivot = pivot[sorted(pivot.columns)]
    pivot.columns = [DAY_NAMES[d] for d in pivot.columns]
    return pivot


def plot_peak_heatmap(df: pd.DataFrame) -> plt.Figure:
    pivot = build_heatmap_data(df)
    fig, ax = plt.subplots(figsize=(11, 6))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PLOT_BG)

    cmap = LinearSegmentedColormap.from_list(
        "ssi_warm", ["#F5F2ED", "#E0C4B2", ACCENT, CHARCOAL]
    )
    sns.heatmap(
        pivot,
        ax=ax,
        cmap=cmap,
        linewidths=0.6,
        linecolor=BG,
        annot=True,
        fmt=".0f",
        annot_kws={"size": 7, "color": CHARCOAL},
        cbar_kws={"label": "Revenue (₹)"},
    )

    ax.set_title("Peak Revenue by Hour × Day of Week", fontsize=12, fontweight="bold", color=CHARCOAL, pad=10)
    ax.set_xlabel("Day of Week", color=CHARCOAL)
    ax.set_ylabel("Hour of Day", color=CHARCOAL)
    ax.tick_params(colors=TEXT_MUTE, labelsize=8)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)

    cbar = ax.collections[0].colorbar
    if cbar:
        cbar.ax.yaxis.label.set_color(CHARCOAL)
        cbar.ax.tick_params(colors=TEXT_MUTE)

    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)

    fig.tight_layout()
    return fig


def plotly_peak_heatmap(df: pd.DataFrame, height: int = 380):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    pivot = build_heatmap_data(df)
    y_labels = [f"{int(h):02d}:00" for h in pivot.index]

    fig = go.Figure(
        go.Heatmap(
            z=pivot.values,
            x=list(pivot.columns),
            y=y_labels,
            colorscale=[
                [0.0, "#F5F2ED"],
                [0.35, "#E2C6B5"],
                [0.72, ACCENT],
                [1.0, CHARCOAL],
            ],
            text=[[f"₹{v:,.0f}" for v in row] for row in pivot.values],
            texttemplate="%{text}",
            textfont=dict(size=10),
            colorbar=dict(title="Revenue (₹)", tickprefix="₹"),
            hovertemplate="<b>%{x} · %{y}</b><br>Revenue: ₹%{z:,.0f}<extra></extra>",
        )
    )
    theme_plotly(fig, height=max(height, 260 if len(y_labels) <= 3 else 440), show_legend=False)
    fig.update_layout(title="Peak Revenue Intensity (Hour × Day of Week)")
    fig.update_yaxes(autorange="reversed")
    return fig


def plotly_day_of_week(df: pd.DataFrame, height: int = 320):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    dow = (df.groupby("day_of_week")["order_value"]
             .sum()
             .reindex(range(7), fill_value=0)
             .rename(index={0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}))
    peak_val = dow.max()
    colors = [ACCENT if v >= peak_val * 0.96 else CHARCOAL for v in dow.values]

    fig = go.Figure(
        go.Bar(
            x=list(dow.index),
            y=list(dow.values),
            marker_color=colors,
            text=[f"₹{v/1e3:.0f}K" for v in dow.values],
            textposition="outside",
            textfont=dict(size=10, color=CHARCOAL),
            hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.0f}<extra></extra>",
        )
    )
    theme_plotly(fig, height=height, show_legend=False)
    fig.update_layout(title="Revenue by Day of Week", yaxis=dict(title="Revenue (₹)", tickprefix="₹"))
    return fig
