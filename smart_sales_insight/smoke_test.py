"""smoke_test.py — run from project root: python smoke_test.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd
import numpy as np

def banner(msg):
    print(f"\n{'='*55}")
    print(f"  {msg}")
    print('='*55)

banner("SMART SALES INSIGHT — SMOKE TEST")

# ── 1. Demo data ──────────────────────────────────────────────────────────────
import importlib.util
spec = importlib.util.spec_from_file_location("gen",
       os.path.join(os.path.dirname(__file__), "data", "generate_sample_data.py"))
gen  = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

for yr in [2023, 2024]:
    df_yr = gen.generate_orders(yr, n_orders=600)
    df_yr.to_csv(os.path.join("data", f"demo_{yr}.csv"), index=False)
print("[1] Demo CSVs generated OK")

# ── 2. Data pipeline ──────────────────────────────────────────────────────────
from modules.data_loader import run_pipeline
paths = [os.path.join("data", f"demo_{yr}.csv") for yr in [2023, 2024]]
df, merge_stats, clean_report = run_pipeline(paths)
assert len(df) > 0, "Pipeline returned empty DataFrame"
assert "order_value" in df.columns, "Missing 'order_value' column"
assert "month_label" in df.columns, "Missing 'month_label' column"
print(f"[2] Pipeline OK — {len(df):,} rows, {len(df.columns)} columns")
print(f"    Clean report: {clean_report}")

# ── 3. Analytics ──────────────────────────────────────────────────────────────
from modules import analytics
ms        = analytics.monthly_sales(df)
top_prods = analytics.top_products(df, n=10)
city_perf = analytics.city_performance(df)
cat_mix   = analytics.category_mix(df)
kpis      = analytics.compute_kpis(df)

assert len(ms) >= 12, f"Expected >=12 months, got {len(ms)}"
assert len(top_prods) > 0
assert "rfm_score" not in ms.columns  # sanity: monthly != rfm
assert kpis["total_revenue"] > 0
print(f"[3] Analytics OK — {len(ms)} months | revenue=INR {kpis['total_revenue']:,.0f}")
print(f"    Top product: {kpis['top_product']} | Top city: {kpis['top_city']}")

# Matplotlib charts (non-interactive, just check they return Figures)
import matplotlib
matplotlib.use("Agg")
fig1 = analytics.plot_monthly_trend(ms);    assert fig1 is not None
fig2 = analytics.plot_top_products(top_prods); assert fig2 is not None
fig3 = analytics.plot_city_performance(city_perf); assert fig3 is not None
fig4 = analytics.plot_category_mix(cat_mix); assert fig4 is not None
print("    All chart functions returned Figures OK")
import matplotlib.pyplot as plt
plt.close("all")

# ── 4. Segmentation ───────────────────────────────────────────────────────────
from modules import segmentation
rfm     = segmentation.compute_rfm(df)
summary = segmentation.segment_summary(rfm)
pref    = segmentation.build_preference_matrix(df)

segs = set(rfm["segment"].unique())
assert segs.issubset({"High", "Medium", "Low"}), f"Unexpected segments: {segs}"
assert len(summary) >= 2
seg_counts = dict(rfm["segment"].value_counts())
print(f"[4] Segmentation OK — {len(rfm):,} customers | {seg_counts}")

recs = segmentation.recommend_for_customer(df["customer_id"].iloc[0], df, pref, n=5)
assert isinstance(recs, list) and len(recs) > 0
print(f"    Recommendations OK — {len(recs)} recs for customer '{df['customer_id'].iloc[0]}'")

fig5 = segmentation.plot_rfm_distribution(rfm);  assert fig5 is not None
fig6 = segmentation.plot_segment_pie(summary);    assert fig6 is not None
plt.close("all")

# ── 5. Alerts ─────────────────────────────────────────────────────────────────
from modules import alerts
al     = alerts.generate_alerts(df, ms, rfm)
al_sum = alerts.alerts_summary(al)
assert isinstance(al, list)
assert al_sum["total"] == len(al)
severities = {a["severity"] for a in al}
assert severities.issubset({"critical", "warning", "info"})
print(f"[5] Alerts OK — {al_sum}")

# ── 6. Forecasting ────────────────────────────────────────────────────────────
from modules import forecasting
ms_data = forecasting.prepare_forecast_data(ms)
model, poly, ms_fitted, mape = forecasting.train_forecast(ms_data, degree=2)
future = forecasting.forecast_next_months(model, poly, ms_fitted, n=3)
assert len(future) == 3
assert all(future["predicted_revenue"] >= 0)
print(f"[6] Forecast OK — MAPE={mape:.1f}% | next 3 months:")
for _, r in future.iterrows():
    print(f"    {r['month_label']}: INR {r['predicted_revenue']:,.0f}")

fig7 = forecasting.plot_forecast(ms_fitted, future); assert fig7 is not None
fig8 = forecasting.plot_peak_heatmap(df);            assert fig8 is not None
plt.close("all")

basket = forecasting.build_basket(df)
if basket is not None:
    rules = forecasting.run_apriori(basket, min_support=0.03, min_confidence=0.2)
    print(f"    Market basket OK — {len(rules)} rules found")
else:
    print("    Market basket skipped (too few multi-item orders in 600-row sample)")

# ── 7. Exporter ───────────────────────────────────────────────────────────────
from modules import exporter
xlsx = exporter.export_excel(kpis, ms, top_prods, city_perf, rfm, al)
assert isinstance(xlsx, bytes) and len(xlsx) > 1024
print(f"[7] Excel export OK — {len(xlsx)//1024} KB")

pdf = exporter.export_pdf(kpis, ms, top_prods, al)
assert isinstance(pdf, bytes) and len(pdf) > 100
print(f"    PDF  export OK — {len(pdf)//1024} KB")

# ── Summary ───────────────────────────────────────────────────────────────────
banner("ALL TESTS PASSED")
print("  The app is ready.  Run:  streamlit run app.py\n")
