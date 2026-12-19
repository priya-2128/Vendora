"""
alerts.py
Rule-based alert engine.
Returns a list of alert dicts: {type, severity, title, message, detail}
Severity: "critical" | "warning" | "info"
"""

import pandas as pd
import numpy as np
from datetime import timedelta


# ── Thresholds (tunable) ──────────────────────────────────────────────────────
DIP_THRESHOLD_PCT      = -15.0   # MoM revenue drop that triggers a dip alert
RESTOCK_THRESHOLD_DAYS =  30     # < N days of stock left at current sell rate
LOW_STOCK_UNITS        =  50     # absolute low-stock threshold
INACTIVE_HV_DAYS       =  60     # High-Value customer inactive for N days
PEAK_GROWTH_PCT        =  40.0   # MoM spike that triggers a seasonal peak alert
RETURN_RATE_HIGH       =   8.0   # % return rate that flags a product


def _sales_dip_alerts(monthly: pd.DataFrame) -> list[dict]:
    alerts = []
    if len(monthly) < 2:
        return alerts
    for _, row in monthly.iterrows():
        pct = row.get("mom_growth_pct", 0)
        if pd.isna(pct):
            continue
        if pct <= DIP_THRESHOLD_PCT:
            alerts.append({
                "type":     "Sales Dip",
                "severity": "critical",
                "title":    f"Revenue Dip — {row['month_label']}",
                "message":  f"Revenue fell {abs(pct):.1f}% vs previous month.",
                "detail":   f"Month: {row['month_label']} | Revenue: ₹{row['revenue']:,.0f} | MoM: {pct:.1f}%",
                "month":    row["month_label"],
                "value":    pct,
            })
    return alerts


def _seasonal_peak_alerts(monthly: pd.DataFrame) -> list[dict]:
    alerts = []
    for _, row in monthly.iterrows():
        pct = row.get("mom_growth_pct", 0)
        if pd.isna(pct):
            continue
        if pct >= PEAK_GROWTH_PCT:
            alerts.append({
                "type":     "Seasonal Peak",
                "severity": "info",
                "title":    f"Seasonal Revenue Peak — {row['month_label']}",
                "message":  f"Revenue surged {pct:.1f}% — potential seasonal demand spike.",
                "detail":   f"Month: {row['month_label']} | Revenue: ₹{row['revenue']:,.0f} | MoM: +{pct:.1f}%",
                "month":    row["month_label"],
                "value":    pct,
            })
    return alerts


def _restock_alerts(df: pd.DataFrame) -> list[dict]:
    """
    Flag fast-moving products.  Uses trailing-30-day sell rate to estimate stock days.
    (No actual inventory data is assumed; we proxy with order velocity.)
    """
    alerts = []
    latest = df["order_date"].max()
    cutoff = latest - timedelta(days=30)
    recent = df[df["order_date"] >= cutoff]

    sell_rate = (recent.groupby("product_name")["quantity"]
                       .sum()
                       .sort_values(ascending=False))

    # Flag top-velocity products as restock candidates
    high_velocity = sell_rate[sell_rate > sell_rate.quantile(0.80)]
    for prod, qty in high_velocity.items():
        daily_rate = qty / 30.0
        est_days   = max(1, LOW_STOCK_UNITS / daily_rate) if daily_rate > 0 else 999
        if est_days <= RESTOCK_THRESHOLD_DAYS:
            alerts.append({
                "type":     "Restock Required",
                "severity": "warning",
                "title":    f"Fast-Moving Stock: {prod}",
                "message":  f"Estimated stock will last ~{est_days:.0f} days at current velocity ({qty} units/30 days).",
                "detail":   f"Product: {prod} | 30-day units sold: {qty} | Est. days remaining: {est_days:.0f}",
                "product":  prod,
                "value":    float(est_days),
            })
    return alerts


def _inactive_hv_alerts(df: pd.DataFrame, rfm: pd.DataFrame) -> list[dict]:
    """High-value customers who haven't purchased in INACTIVE_HV_DAYS days."""
    alerts = []
    if rfm is None or rfm.empty:
        return alerts

    hv = rfm[rfm["segment"] == "High"].copy()
    inactive = hv[hv["recency"] >= INACTIVE_HV_DAYS]

    for _, row in inactive.iterrows():
        alerts.append({
            "type":        "Inactive High-Value Customer",
            "severity":    "warning",
            "title":       f"HV Customer Gone Quiet: {row['customer_id']}",
            "message":     f"Last purchase {row['recency']} days ago. Lifetime spend: ₹{row['monetary']:,.0f}.",
            "detail":      (f"Customer: {row['customer_id']} | "
                            f"Recency: {row['recency']} days | "
                            f"Frequency: {int(row['frequency'])} orders | "
                            f"Monetary: ₹{row['monetary']:,.0f}"),
            "customer_id": row["customer_id"],
            "value":       float(row["recency"]),
        })
    return alerts


def _high_return_rate_alerts(df: pd.DataFrame) -> list[dict]:
    alerts = []
    if "returned" not in df.columns:
        return alerts
    prod_ret = (df.groupby("product_name")
                  .agg(total=("order_id", "count"),
                       returns=("returned", "sum"))
                  .reset_index())
    prod_ret["return_pct"] = prod_ret["returns"] / prod_ret["total"] * 100
    flagged = prod_ret[prod_ret["return_pct"] >= RETURN_RATE_HIGH]
    for _, row in flagged.iterrows():
        alerts.append({
            "type":     "High Return Rate",
            "severity": "warning",
            "title":    f"High Returns: {row['product_name']}",
            "message":  f"{row['return_pct']:.1f}% return rate — investigate quality or description issues.",
            "detail":   f"Product: {row['product_name']} | Returns: {int(row['returns'])}/{int(row['total'])} orders",
            "product":  row["product_name"],
            "value":    float(row["return_pct"]),
        })
    return alerts


def _low_rating_alerts(df: pd.DataFrame) -> list[dict]:
    alerts = []
    if "rating" not in df.columns:
        return alerts
    prod_rating = (df.groupby("product_name")["rating"]
                     .agg(["mean", "count"])
                     .reset_index()
                     .rename(columns={"mean": "avg_rating", "count": "reviews"}))
    low = prod_rating[(prod_rating["avg_rating"] < 3.0) & (prod_rating["reviews"] >= 10)]
    for _, row in low.iterrows():
        alerts.append({
            "type":     "Low Product Rating",
            "severity": "warning",
            "title":    f"Poor Rating: {row['product_name']}",
            "message":  f"Average rating {row['avg_rating']:.1f} / 5 based on {int(row['reviews'])} reviews.",
            "detail":   f"Product: {row['product_name']} | Avg rating: {row['avg_rating']:.2f} | Reviews: {int(row['reviews'])}",
            "product":  row["product_name"],
            "value":    float(row["avg_rating"]),
        })
    return alerts


# ══════════════════════════════════════════════════════════════════════════════
# PUBLIC API
# ══════════════════════════════════════════════════════════════════════════════

def generate_alerts(df: pd.DataFrame, monthly: pd.DataFrame, rfm=None) -> list[dict]:
    """
    Run all alert rules and return a combined, severity-sorted list.
    """
    all_alerts = []
    all_alerts += _sales_dip_alerts(monthly)
    all_alerts += _seasonal_peak_alerts(monthly)
    all_alerts += _restock_alerts(df)
    all_alerts += _inactive_hv_alerts(df, rfm)
    all_alerts += _high_return_rate_alerts(df)
    all_alerts += _low_rating_alerts(df)

    # Sort: critical first, then warning, then info
    sev_order = {"critical": 0, "warning": 1, "info": 2}
    all_alerts.sort(key=lambda a: sev_order.get(a["severity"], 9))
    return all_alerts


def alerts_summary(alerts: list[dict]) -> dict:
    return {
        "total":    len(alerts),
        "critical": sum(1 for a in alerts if a["severity"] == "critical"),
        "warning":  sum(1 for a in alerts if a["severity"] == "warning"),
        "info":     sum(1 for a in alerts if a["severity"] == "info"),
    }
