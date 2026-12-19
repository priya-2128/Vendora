# 📊 Smart Sales Insight System

A fully self-contained, end-to-end sales analytics application built with **Python + Streamlit + Plotly**. Upload raw sales CSV files and instantly explore interactive trend dashboards, RFM customer segmentation, personalised product recommendations, prioritised business alerts, revenue forecasting, and one-click report exports — inside an editorial **60:30:10** Off-White, Charcoal Black, and Earthy Brown UI.

---

## 🎨 UI / Design System (60:30:10 Ratio)

| Proportion | Token | Hex | Used for |
|------------|-------|-----|----------|
| **60%** | Off-White | `#F5F2ED` | Primary backgrounds, dashboard canvas, card & chart surfaces |
| **30%** | Charcoal Black | `#18191A` | Left navigation rail, headings, executive hero banners, structured sections |
| **10%** | Earthy Brown | `#87482D` | Primary buttons, active navigation & tabs, highlights, key chart accents, important alerts |
| Support | Muted Taupe | `#6B665F` | Secondary metadata, axis ticks, captions |

Typography: **Plus Jakarta Sans** (headings & KPIs) + **Inter** (UI & body) + **JetBrains Mono** (codes & telemetry).

---

## 🗂 Project Structure

```
smart_sales_insight/
├── .streamlit/
│   └── config.toml               # Native light canvas + Charcoal sidebar + Earthy Brown theme
├── app.py                        # Streamlit entry point — 8-page executive dashboard
├── smoke_test.py                 # Standalone integration test (no Streamlit needed)
├── requirements.txt
│
├── modules/
│   ├── __init__.py
│   ├── ui_components.py          # 60:30:10 CSS design system, heroes, KPIs, alert cards, Plotly theme
│   ├── data_loader.py            # CSV ingestion, merge, cleaning, feature engineering
│   ├── analytics.py              # Trend, products, cities, category charts (Plotly & Matplotlib)
│   ├── segmentation.py           # RFM scoring, segments, recommendation engine
│   ├── alerts.py                 # Rule-based alert engine
│   ├── forecasting.py            # Polynomial regression, Apriori basket rules, peak heatmap
│   └── exporter.py               # Excel (xlsxwriter) + PDF (ReportLab) export
│
└── data/
    ├── generate_sample_data.py   # Generates realistic demo CSVs
    ├── demo_2023.csv             # Created by demo generator or smoke test
    └── demo_2024.csv
```

---

## 🚀 Quick Start

### 1 — Install dependencies

```bash
pip install -r requirements.txt
```

### 2 — Generate demo data (optional)

```bash
python data/generate_sample_data.py
# Outputs: data/sales_2023.csv, data/sales_2024.csv
```

### 3 — Launch the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

### 4 — Load data

- **Upload CSV files** using the sidebar uploader and click **Load & Analyse**, or
- Click **Generate Demo Data** in the sidebar for instant synthetic data.

---

## 📄 Expected CSV Columns

| Column | Required | Notes |
|--------|----------|-------|
| `order_id` | ✅ | Unique order identifier |
| `customer_id` | ✅ | Customer identifier |
| `order_date` | ✅ | Parseable date string |
| `product_name` | ✅ | Product label |
| `category` | ✅ | Product category |
| `city` | ✅ | Sale location |
| `quantity` | ✅ | Units sold (positive integer) |
| `unit_price` | ✅ | Price per unit |
| `total_price` | ✅ | Order revenue |
| `rating` | ☑️ Optional | 1–5 customer rating |
| `discount_pct` | ☑️ Optional | Discount percentage applied |
| `returned` | ☑️ Optional | 1 = returned, 0 = kept |
| `payment_method` | ☑️ Optional | Payment channel |

Common column aliases are auto-detected (`date`, `product`, `amount`, `revenue`, `qty`, etc.).

---

## 🧭 Pages & Features

### 🏠 Overview
- KPI strip: total revenue, orders, customers, avg order value, top city/product/category
- Monthly revenue trend chart
- City revenue pie + avg order value bar
- Alert summary with live counts
- Data pipeline report (files loaded, rows cleaned)

### 📈 Trends
- Monthly revenue bars with 3-month and 6-month moving averages
- Month-over-month growth % (dual-axis line)
- MoM growth detail table
- Quarterly revenue breakdown chart

### 🛍️ Products
- Composite score = **50% revenue rank + 30% units rank + 20% MoM growth rank**
- Horizontal bar charts: revenue and score
- Sortable product scorecard table
- Category revenue bar chart

### 👥 Segmentation
- **RFM scoring**: Recency (30%), Frequency (35%), Monetary (35%)
- Quintile-based R/F/M scores (1–5) → composite → Low / Medium / High
- Segment summary cards with avg metrics
- Distribution histograms + pie chart
- Filterable RFM data table

### 💡 Recommendations
- Per-customer profile: segment, lifetime spend, order count, days since last purchase
- Purchase history expander
- Collaborative filtering with category-affinity boost
- Cold-start fallback: globally popular items for new customers
- Bulk view: most recommended products across all customers

### 🔔 Alerts
Six rule types:

| Alert | Trigger |
|-------|---------|
| Sales Dip | MoM revenue drop ≥ 15% |
| Seasonal Peak | MoM revenue surge ≥ 40% |
| Restock Required | Top-velocity product stock < 30-day estimate |
| Inactive HV Customer | High-value customer silent for ≥ 60 days |
| High Return Rate | Product return rate ≥ 8% |
| Low Rating | Product avg rating < 3.0 with ≥ 10 reviews |

Alerts are filterable by severity (Critical / Warning / Info) and type.

### 🔮 Forecast
- **Revenue Forecast**: Polynomial regression (degree 1–4), forecast 1–6 months ahead, MAPE reported
- **Market Basket Analysis**: Apriori + association rules (mlxtend), adjustable support and confidence, top-10 rules by lift chart
- **Peak Heatmap**: Revenue intensity by hour-of-day × day-of-week (Seaborn heatmap)

### 📤 Export
- **Excel (.xlsx)**: 6-sheet workbook — KPIs, Monthly Trend, Top Products, City Performance, RFM Segments, Alerts
- **PDF (.pdf)**: Branded ReportLab report with KPI table, monthly trend, top products, and alerts
- **Cleaned CSV**: Download the full cleaned dataset

---

## 🛠️ Tech Stack

| Layer | Library | Purpose |
|-------|---------|---------|
| Language | Python 3.10+ | Core |
| App framework | Streamlit ≥ 1.45 | UI, routing, state, theming |
| Data | Pandas, NumPy | Pipeline, analytics |
| Visualisation | Plotly, Matplotlib, Seaborn | Interactive dashboards, charts, heatmaps |
| ML | scikit-learn | Polynomial regression forecasting |
| Basket analysis | mlxtend | Apriori, association rules |
| Excel export | XlsxWriter | Multi-sheet workbook |
| PDF export | ReportLab | Branded PDF report |
| Fonts | Google Fonts CDN | Plus Jakarta Sans + Inter + JetBrains Mono |

---

## 🧪 Running the Smoke Test

Verifies the full backend pipeline without launching the UI:

```bash
python smoke_test.py
```

Expected output: `ALL TESTS PASSED` after checking pipeline, analytics, segmentation, alerts, forecasting, and both export formats.

---

## 🔧 Customising Alert Thresholds

Edit the constants at the top of `modules/alerts.py`:

```python
DIP_THRESHOLD_PCT      = -15.0   # MoM dip %
RESTOCK_THRESHOLD_DAYS =  30     # days of estimated stock remaining
INACTIVE_HV_DAYS       =  60     # days before HV customer flagged
PEAK_GROWTH_PCT        =  40.0   # MoM spike %
RETURN_RATE_HIGH       =   8.0   # return rate %
```

---

## 📌 Notes

- Market basket analysis requires orders containing ≥ 2 distinct products. With small datasets (< 500 orders) the basket may be too sparse — lower `min_support` or use more data.
- The forecast MAPE is high on short datasets because polynomial regression overfits. Use degree 1 or 2 for best generalization on < 24 months of data.
- The recommendation engine works best with ≥ 50 customers and ≥ 5 purchases per customer. For cold-start customers (no history) it falls back to globally popular products.
