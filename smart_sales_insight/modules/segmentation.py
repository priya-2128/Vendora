"""
segmentation.py
RFM-based customer segmentation (Low / Medium / High) and
interest-based product recommendation engine.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# ══════════════════════════════════════════════════════════════════════════════
# 1.  RFM SCORING
# ══════════════════════════════════════════════════════════════════════════════

def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """
    Returns one row per customer with RFM scores and segment label.
    Recency   – days since last purchase (lower = better → inverted score)
    Frequency – distinct order count
    Monetary  – total spend
    """
    snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)

    rfm = (df.groupby("customer_id")
             .agg(
                 last_order  = ("order_date",  "max"),
                 frequency   = ("order_id",    "nunique"),
                 monetary    = ("order_value", "sum"),
             )
             .reset_index())

    rfm["recency"] = (snapshot_date - rfm["last_order"]).dt.days

    # Rank into 1–5 quintiles (5 = best)
    rfm["R"] = pd.qcut(rfm["recency"],   q=5, labels=[5, 4, 3, 2, 1], duplicates="drop").astype(float)
    rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(float)
    rfm["M"] = pd.qcut(rfm["monetary"],  q=5, labels=[1, 2, 3, 4, 5], duplicates="drop").astype(float)

    # Composite RFM score (weighted: R 30%, F 35%, M 35%)
    rfm["rfm_score"] = rfm["R"] * 0.30 + rfm["F"] * 0.35 + rfm["M"] * 0.35

    def segment(score):
        if score >= 4.0:
            return "High"
        elif score >= 2.5:
            return "Medium"
        else:
            return "Low"

    rfm["segment"] = rfm["rfm_score"].apply(segment)
    rfm["segment_label"] = rfm["segment"].map({
        "High":   "High Value",
        "Medium": "Medium Value",
        "Low":    "Low Value",
    })

    return rfm.sort_values("rfm_score", ascending=False).reset_index(drop=True)


def segment_summary(rfm: pd.DataFrame) -> pd.DataFrame:
    return (rfm.groupby("segment")
               .agg(
                   customers    = ("customer_id", "count"),
                   avg_recency  = ("recency",     "mean"),
                   avg_frequency= ("frequency",   "mean"),
                   avg_monetary = ("monetary",    "mean"),
                   total_revenue= ("monetary",    "sum"),
               )
               .reset_index()
               .sort_values("total_revenue", ascending=False))


# ══════════════════════════════════════════════════════════════════════════════
# 2.  INTEREST-BASED RECOMMENDATION ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def build_preference_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Returns a customer × product matrix of normalised purchase scores.
    Score = frequency-weighted spend share per customer.
    """
    matrix = (df.groupby(["customer_id", "product_name"])["order_value"]
                .sum()
                .unstack(fill_value=0))
    row_sums = matrix.sum(axis=1).replace(0, 1)
    return matrix.div(row_sums, axis=0)


def recommend_for_customer(
    customer_id: str,
    df: pd.DataFrame,
    pref_matrix: pd.DataFrame,
    n: int = 5,
) -> list[dict]:
    """
    For one customer, return top-N products they haven't bought recently,
    ranked by category affinity, collaborative score, and popularity fallback.
    """
    if customer_id not in pref_matrix.index:
        popular = (df.groupby("product_name")["order_value"]
                     .sum()
                     .sort_values(ascending=False)
                     .head(n)
                     .reset_index())
        return [{"product": r["product_name"],
                 "reason":  "Popular item",
                 "score":   round(r["order_value"], 2)}
                for _, r in popular.iterrows()]

    bought = set(df[df["customer_id"] == customer_id]["product_name"].unique())
    cat_spend = (df[df["customer_id"] == customer_id]
                   .groupby("category")["order_value"].sum()
                   .sort_values(ascending=False))
    top_cats = set(cat_spend.head(2).index)

    cust_vec = pref_matrix.loc[customer_id].values
    sims = pref_matrix.values @ cust_vec
    sims = pd.Series(sims, index=pref_matrix.index)
    top_similar = sims.drop(customer_id).nlargest(20).index

    collab_scores = pref_matrix.loc[top_similar].mean()

    for p in bought:
        if p in collab_scores.index:
            collab_scores[p] = 0

    if "category" in df.columns:
        cat_map = df[["product_name", "category"]].drop_duplicates().set_index("product_name")["category"]
        for prod in collab_scores.index:
            if cat_map.get(prod, "") in top_cats:
                collab_scores[prod] *= 1.5

    top_recs = collab_scores.sort_values(ascending=False).head(n)

    results = []
    for prod, score in top_recs.items():
        cat = df[df["product_name"] == prod]["category"].iloc[0] if len(df[df["product_name"] == prod]) else "—"
        reason = "Preferred category match" if cat in top_cats else "Bought by similar customers"
        results.append({"product": prod, "category": cat, "reason": reason, "score": round(float(score), 4)})

    return results


def bulk_recommendations(df: pd.DataFrame, pref_matrix: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Return recommendations for all customers as a flat DataFrame."""
    rows = []
    for cid in pref_matrix.index:
        recs = recommend_for_customer(cid, df, pref_matrix, n=n)
        for r in recs:
            rows.append({"customer_id": cid, **r})
    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════════════════
# 3.  SEGMENT CHARTS (60:30:10 Off-White / Charcoal / Earthy Brown)
# ══════════════════════════════════════════════════════════════════════════════

BG       = "#F5F2ED"
SURFACE  = "#FFFFFF"
PLOT_BG  = "#FAF8F5"
CHARCOAL = "#18191A"
ACCENT   = "#87482D"
BORDER   = "#DDD6CA"
TEXT     = "#18191A"
TEXT_MUTE= "#6B665F"

SEGMENT_COLORS = {"High": ACCENT, "Medium": CHARCOAL, "Low": "#B5ACA0"}


def plot_rfm_distribution(rfm: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    fig.patch.set_facecolor(BG)
    titles  = ["Recency (days)", "Frequency (orders)", "Monetary (₹)"]
    columns = ["recency", "frequency", "monetary"]

    for ax, col, title in zip(axes, columns, titles):
        ax.set_facecolor(PLOT_BG)
        for seg in ["High", "Medium", "Low"]:
            grp = rfm[rfm["segment"] == seg]
            if not grp.empty:
                ax.hist(grp[col], bins=20, alpha=0.72,
                        color=SEGMENT_COLORS.get(seg, ACCENT),
                        label=seg, edgecolor=BG)
        ax.set_title(title, color=CHARCOAL, fontsize=10, fontweight="bold")
        ax.tick_params(colors=TEXT_MUTE, labelsize=8)
        ax.set_xlabel(col.capitalize(), color=CHARCOAL, fontsize=8)
        ax.grid(axis="y", color="#E6E0D6", linewidth=0.7)
        ax.set_axisbelow(True)
        ax.legend(facecolor=SURFACE, edgecolor=BORDER, labelcolor=CHARCOAL, fontsize=7)
        for s_name, spine in ax.spines.items():
            if s_name in ("top", "right"):
                spine.set_visible(False)
            else:
                spine.set_edgecolor(BORDER)

    fig.tight_layout()
    return fig


def plot_segment_pie(summary: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6, 5))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    colors = [SEGMENT_COLORS.get(s, ACCENT) for s in summary["segment"]]
    wedges, texts, autotexts = ax.pie(
        summary["customers"],
        labels=summary["segment"],
        autopct="%1.0f%%",
        colors=colors,
        startangle=90,
        wedgeprops={"edgecolor": BG, "linewidth": 2.2},
        textprops={"color": CHARCOAL, "fontsize": 9},
    )
    for at, seg in zip(autotexts, summary["segment"]):
        at.set_color("#FFFFFF" if seg in ("High", "Medium") else CHARCOAL)
    ax.set_title("Customer Segment Distribution", color=CHARCOAL, fontsize=11, fontweight="bold")
    fig.tight_layout()
    return fig


def plotly_rfm_distribution(rfm: pd.DataFrame, height: int = 360):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    from modules.ui_components import theme_plotly

    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=("Recency (days)", "Frequency (orders)", "Monetary Spend (₹)"),
        horizontal_spacing=0.07,
    )
    metrics = ["recency", "frequency", "monetary"]
    for idx, col in enumerate(metrics, start=1):
        for seg in ["High", "Medium", "Low"]:
            grp = rfm[rfm["segment"] == seg]
            if not grp.empty:
                fig.add_trace(
                    go.Histogram(
                        x=grp[col],
                        name=f"{seg} Value",
                        legendgroup=seg,
                        showlegend=(idx == 1),
                        marker_color=SEGMENT_COLORS[seg],
                        opacity=0.72,
                        nbinsx=18,
                        hovertemplate=f"<b>{seg} Value</b><br>{col.title()}: %{{x}}<br>Customers: %{{y}}<extra></extra>",
                    ),
                    row=1, col=idx,
                )

    theme_plotly(fig, height=height, show_legend=True)
    fig.update_layout(
        barmode="overlay",
        title="RFM Distributions by Segment",
        margin=dict(l=16, r=16, t=68, b=52),
        legend=dict(orientation="h", y=-0.18, x=0.5, xanchor="center"),
    )
    fig.update_annotations(font=dict(size=12, color=CHARCOAL, family="Plus Jakarta Sans"))
    return fig


def plotly_segment_pie(summary: pd.DataFrame, height: int = 360):
    import plotly.graph_objects as go
    from modules.ui_components import theme_plotly

    colors = [SEGMENT_COLORS.get(s, ACCENT) for s in summary["segment"]]
    total_cust = int(summary["customers"].sum())

    fig = go.Figure(
        go.Pie(
            labels=[f"{s} Value" for s in summary["segment"]],
            values=summary["customers"],
            hole=0.58,
            marker=dict(colors=colors, line=dict(color=SURFACE, width=2.5)),
            textinfo="percent",
            textfont=dict(size=11, color="#FFFFFF"),
            customdata=summary["total_revenue"],
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Customers: %{value:,} (%{percent})<br>"
                "Segment Revenue: ₹%{customdata:,.0f}<extra></extra>"
            ),
        )
    )
    theme_plotly(fig, height=height, show_legend=True)
    fig.update_layout(
        title="Segment Share",
        margin=dict(l=16, r=16, t=48, b=76),
        legend=dict(orientation="h", y=-0.06, yanchor="top", x=0.5, xanchor="center"),
        annotations=[
            dict(
                text=f"<b>{total_cust:,}</b><br><span style='font-size:10px;color:{TEXT_MUTE}'>CUSTOMERS</span>",
                x=0.5, y=0.5, font=dict(size=15, color=CHARCOAL, family="Plus Jakarta Sans"),
                showarrow=False,
            )
        ],
    )
    return fig
