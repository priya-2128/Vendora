"""
data_loader.py
Handles CSV ingestion, merging, cleaning, and feature engineering.
"""

import io
import pandas as pd
import numpy as np

try:
    import streamlit as st
except ImportError:
    st = None  # streamlit optional — not needed for core pipeline logic


# ── Column aliases ─────────────────────────────────────────────────────────────
REQUIRED_COLS = {
    "order_id", "customer_id", "order_date",
    "product_name", "category", "city",
    "quantity", "unit_price", "total_price",
}

COL_ALIASES = {
    "orderid":        "order_id",
    "order id":       "order_id",
    "customerid":     "customer_id",
    "customer id":    "customer_id",
    "date":           "order_date",
    "product":        "product_name",
    "item":           "product_name",
    "qty":            "quantity",
    "price":          "unit_price",
    "amount":         "total_price",
    "revenue":        "total_price",
    "sales":          "total_price",
    "town":           "city",
    "location":       "city",
    "cat":            "category",
}


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    rename_map = {c: COL_ALIASES[c] for c in df.columns if c in COL_ALIASES}
    return df.rename(columns=rename_map)


def load_and_merge(uploaded_files) -> tuple[pd.DataFrame, dict]:
    """
    Accept a list of Streamlit UploadedFile objects (or file paths for testing),
    read them, and merge into one DataFrame.

    Returns (merged_df, stats_dict)
    """
    frames = []
    stats = {"files": [], "total_raw_rows": 0}

    for f in uploaded_files:
        if hasattr(f, "read"):
            raw = pd.read_csv(io.BytesIO(f.read()))
        else:
            raw = pd.read_csv(f)

        raw = _normalise_columns(raw)
        file_name = getattr(f, "name", str(f))
        stats["files"].append({"name": file_name, "rows": len(raw)})
        stats["total_raw_rows"] += len(raw)
        frames.append(raw)

    if not frames:
        return pd.DataFrame(), stats

    merged = pd.concat(frames, ignore_index=True)
    return merged, stats


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Full cleaning pipeline.  Returns (cleaned_df, cleaning_report).
    """
    report = {}
    original_len = len(df)

    # 1 ── Drop exact duplicates
    df = df.drop_duplicates().copy()
    report["duplicates_removed"] = original_len - len(df)

    # 2 ── Parse dates; drop unparseable rows
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    bad_dates = df["order_date"].isna().sum()
    df = df.dropna(subset=["order_date"])
    report["bad_dates_dropped"] = int(bad_dates)

    # 3 ── Numeric coercion
    for col in ["quantity", "unit_price", "total_price"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows with no revenue at all
    before = len(df)
    df = df.dropna(subset=["total_price"])
    report["no_revenue_dropped"] = before - len(df)

    # 4 ── Fill or impute optional columns
    if "rating" in df.columns:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        mean_rating = df["rating"].mean()
        missing_rating = df["rating"].isna().sum()
        df["rating"] = df["rating"].fillna(round(mean_rating, 1))
        report["rating_imputed"] = int(missing_rating)

    if "discount_pct" in df.columns:
        df["discount_pct"] = pd.to_numeric(df["discount_pct"], errors="coerce").fillna(0)

    if "city" in df.columns:
        missing_city = df["city"].isna().sum()
        df["city"] = df["city"].fillna("Unknown")
        report["city_imputed"] = int(missing_city)

    if "returned" in df.columns:
        df["returned"] = pd.to_numeric(df["returned"], errors="coerce").fillna(0).astype(int)

    # 5 ── Sanitise negative / zero values
    for col in ["quantity", "unit_price", "total_price"]:
        if col in df.columns:
            before = len(df)
            df = df[df[col] > 0]
            report[f"negative_{col}_dropped"] = before - len(df)

    # 6 ── String cleaning
    for col in ["product_name", "category", "city", "customer_id"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()

    report["final_rows"] = len(df)
    report["rows_removed_total"] = original_len - len(df)
    return df.reset_index(drop=True), report


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived columns used throughout the app."""
    df = df.copy()

    df["year"]         = df["order_date"].dt.year
    df["month"]        = df["order_date"].dt.month
    df["month_name"]   = df["order_date"].dt.strftime("%b")
    df["month_label"]  = df["order_date"].dt.to_period("M").astype(str)
    df["day_of_week"]  = df["order_date"].dt.dayofweek          # 0=Mon
    df["hour"]         = df["order_date"].dt.hour               # may be 0 if no time
    df["week"]         = df["order_date"].dt.isocalendar().week.astype(int)
    df["quarter"]      = df["order_date"].dt.quarter

    # Order value (use existing total_price; add revenue alias)
    df["order_value"]  = df["total_price"]

    # Recency anchor = latest date in dataset
    latest = df["order_date"].max()
    df["days_since_order"] = (latest - df["order_date"]).dt.days

    return df


def run_pipeline(uploaded_files) -> tuple[pd.DataFrame, dict, dict]:
    """
    Full pipeline: load → clean → engineer.
    Returns (df, merge_stats, clean_report).
    """
    merged, merge_stats = load_and_merge(uploaded_files)
    if merged.empty:
        return merged, merge_stats, {}
    cleaned, clean_report = clean(merged)
    final = engineer_features(cleaned)
    return final, merge_stats, clean_report
