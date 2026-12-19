"""
exporter.py
Generates downloadable Excel and PDF summary reports.
"""

import io
import pandas as pd
import numpy as np
from datetime import datetime


# ══════════════════════════════════════════════════════════════════════════════
# 1.  EXCEL EXPORT
# ══════════════════════════════════════════════════════════════════════════════

def export_excel(
    kpis:       dict,
    monthly:    pd.DataFrame,
    top_prods:  pd.DataFrame,
    city_perf:  pd.DataFrame,
    rfm:        pd.DataFrame,
    alerts:     list[dict],
) -> bytes:
    """
    Build a multi-sheet Excel workbook and return as bytes.
    """
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        wb = writer.book

        # ── Formats ────────────────────────────────────────────────────────
        hdr_fmt = wb.add_format({
            "bold": True, "bg_color": "#87482D", "font_color": "#FFFFFF",
            "border": 1, "align": "center",
        })
        num_fmt   = wb.add_format({"num_format": "₹#,##0.00", "border": 1})
        pct_fmt   = wb.add_format({"num_format": "0.0%",       "border": 1})
        cell_fmt  = wb.add_format({"border": 1})
        title_fmt = wb.add_format({"bold": True, "font_size": 14, "font_color": "#87482D"})

        # ── Sheet 1: KPI Summary ───────────────────────────────────────────
        ws = wb.add_worksheet("KPI Summary")
        ws.set_column("A:A", 28)
        ws.set_column("B:B", 22)
        ws.write("A1", "Smart Sales Insight — Summary Report", title_fmt)
        ws.write("A2", f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", cell_fmt)

        kpi_labels = {
            "total_revenue":    ("Total Revenue",        "₹"),
            "total_orders":     ("Total Orders",         ""),
            "unique_customers": ("Unique Customers",     ""),
            "avg_order_value":  ("Avg Order Value",      "₹"),
            "avg_rating":       ("Avg Product Rating",   ""),
            "return_rate_pct":  ("Return Rate",          "%"),
            "top_city":         ("Top City",             ""),
            "top_product":      ("Top Product",          ""),
            "top_category":     ("Top Category",         ""),
        }
        row = 4
        ws.write(row, 0, "KPI", hdr_fmt)
        ws.write(row, 1, "Value", hdr_fmt)
        row += 1
        for key, (label, unit) in kpi_labels.items():
            val = kpis.get(key, "—")
            ws.write(row, 0, label, cell_fmt)
            if unit == "₹":
                ws.write_number(row, 1, float(val) if val != "—" else 0, num_fmt)
            else:
                ws.write(row, 1, f"{val:.1f}{unit}" if isinstance(val, float) else str(val), cell_fmt)
            row += 1

        # ── Sheet 2: Monthly Trend ─────────────────────────────────────────
        monthly_out = monthly[["month_label", "revenue", "orders",
                                "moving_avg_3", "moving_avg_6", "mom_growth_pct"]].copy()
        monthly_out.to_excel(writer, sheet_name="Monthly Trend", index=False)
        _style_sheet(writer, "Monthly Trend", monthly_out, hdr_fmt)

        # ── Sheet 3: Top Products ──────────────────────────────────────────
        cols = [c for c in ["product_name", "total_revenue", "total_units",
                             "avg_rating", "growth_pct", "score"] if c in top_prods.columns]
        top_prods[cols].to_excel(writer, sheet_name="Top Products", index=False)
        _style_sheet(writer, "Top Products", top_prods[cols], hdr_fmt)

        # ── Sheet 4: City Performance ──────────────────────────────────────
        city_perf.to_excel(writer, sheet_name="City Performance", index=False)
        _style_sheet(writer, "City Performance", city_perf, hdr_fmt)

        # ── Sheet 5: RFM Segments ──────────────────────────────────────────
        rfm_cols = [c for c in ["customer_id", "recency", "frequency",
                                 "monetary", "rfm_score", "segment"] if c in rfm.columns]
        rfm[rfm_cols].to_excel(writer, sheet_name="RFM Segments", index=False)
        _style_sheet(writer, "RFM Segments", rfm[rfm_cols], hdr_fmt)

        # ── Sheet 6: Alerts ────────────────────────────────────────────────
        if alerts:
            alerts_df = pd.DataFrame([{
                "Type":     a.get("type", ""),
                "Severity": a.get("severity", ""),
                "Title":    a.get("title", ""),
                "Message":  a.get("message", ""),
                "Detail":   a.get("detail", ""),
            } for a in alerts])
            alerts_df.to_excel(writer, sheet_name="Alerts", index=False)
            _style_sheet(writer, "Alerts", alerts_df, hdr_fmt)

    return output.getvalue()


def _style_sheet(writer, sheet_name: str, df: pd.DataFrame, hdr_fmt):
    """Auto-fit columns and bold header row."""
    ws = writer.sheets[sheet_name]
    for i, col in enumerate(df.columns):
        width = max(len(str(col)) + 4, df[col].astype(str).str.len().max() + 2)
        ws.set_column(i, i, min(width, 40))


# ══════════════════════════════════════════════════════════════════════════════
# 2.  PDF EXPORT
# ══════════════════════════════════════════════════════════════════════════════

def export_pdf(
    kpis:      dict,
    monthly:   pd.DataFrame,
    top_prods: pd.DataFrame,
    alerts:    list[dict],
) -> bytes:
    """
    Build a PDF report and return as bytes.
    Uses ReportLab if available, falls back to a plain-text approximation.
    """
    try:
        return _pdf_reportlab(kpis, monthly, top_prods, alerts)
    except ImportError:
        return _pdf_fallback(kpis, monthly, top_prods, alerts)


def _pdf_reportlab(kpis, monthly, top_prods, alerts) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable)
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm,  bottomMargin=2*cm)

    CHARCOAL  = colors.HexColor("#18191A")
    BROWN     = colors.HexColor("#87482D")
    OFF_WHITE = colors.HexColor("#F5F2ED")
    LIGHT_BR  = colors.HexColor("#C46A3A")

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"],
                         textColor=CHARCOAL, fontSize=18, spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"],
                         textColor=BROWN, fontSize=13, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"],
                           textColor=CHARCOAL, fontSize=9, spaceAfter=3)

    story = []

    # Title
    story.append(Paragraph("Smart Sales Insight Report", h1))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%d %b %Y, %H:%M')}", body))
    story.append(HRFlowable(width="100%", thickness=1.5, color=BROWN))
    story.append(Spacer(1, 0.3*cm))

    # KPIs table
    story.append(Paragraph("Key Performance Indicators", h2))
    kpi_data = [["Metric", "Value"]]
    kpi_map = {
        "total_revenue":    ("Total Revenue",    lambda v: f"₹{v:,.2f}"),
        "total_orders":     ("Total Orders",     lambda v: f"{int(v):,}"),
        "unique_customers": ("Unique Customers", lambda v: f"{int(v):,}"),
        "avg_order_value":  ("Avg Order Value",  lambda v: f"₹{v:,.2f}"),
        "avg_rating":       ("Avg Rating",       lambda v: f"{v:.2f} / 5"),
        "return_rate_pct":  ("Return Rate",      lambda v: f"{v:.1f}%"),
        "top_city":         ("Top City",         lambda v: str(v)),
        "top_product":      ("Top Product",      lambda v: str(v)),
    }
    for key, (label, fmt) in kpi_map.items():
        if key in kpis:
            kpi_data.append([label, fmt(kpis[key])])
    kpi_tbl = Table(kpi_data, colWidths=[8*cm, 7*cm])
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), CHARCOAL),
        ("TEXTCOLOR",     (0,0), (-1,0), OFF_WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("BACKGROUND",    (0,1), (-1,-1), colors.white),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [colors.white, OFF_WHITE]),
        ("GRID",          (0,0), (-1,-1), 0.5, colors.HexColor("#DDD6CA")),
        ("FONTSIZE",      (0,0), (-1,-1), 9),
        ("PADDING",       (0,0), (-1,-1), 6),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 0.4*cm))

    # Monthly trend table
    story.append(Paragraph("Monthly Revenue Trend", h2))
    ms_cols = ["month_label", "revenue", "orders", "mom_growth_pct"]
    ms_cols = [c for c in ms_cols if c in monthly.columns]
    ms_header = {"month_label": "Month", "revenue": "Revenue (₹)",
                 "orders": "Orders", "mom_growth_pct": "MoM Growth %"}
    ms_data = [[ms_header.get(c, c) for c in ms_cols]]
    for _, row in monthly.iterrows():
        r = []
        for c in ms_cols:
            v = row[c]
            if c == "revenue":
                r.append(f"₹{v:,.0f}")
            elif c == "mom_growth_pct":
                r.append(f"{v:+.1f}%" if pd.notna(v) else "—")
            else:
                r.append(str(v))
        ms_data.append(r)
    ms_tbl = Table(ms_data, colWidths=[4*cm] * len(ms_cols))
    ms_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), CHARCOAL),
        ("TEXTCOLOR",     (0,0), (-1,0), OFF_WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [colors.white, OFF_WHITE]),
        ("GRID",          (0,0), (-1,-1), 0.5, colors.HexColor("#DDD6CA")),
        ("FONTSIZE",      (0,0), (-1,-1), 8),
        ("PADDING",       (0,0), (-1,-1), 5),
    ]))
    story.append(ms_tbl)
    story.append(Spacer(1, 0.4*cm))

    # Top products
    story.append(Paragraph("Top Products", h2))
    tp_cols = [c for c in ["product_name", "total_revenue", "total_units", "score"] if c in top_prods.columns]
    tp_header = {"product_name": "Product", "total_revenue": "Revenue",
                 "total_units": "Units", "score": "Score"}
    tp_data = [[tp_header.get(c, c) for c in tp_cols]]
    for _, row in top_prods.iterrows():
        r = []
        for c in tp_cols:
            v = row[c]
            if c == "total_revenue":
                r.append(f"₹{v:,.0f}")
            elif isinstance(v, float):
                r.append(f"{v:.2f}")
            else:
                r.append(str(v))
        tp_data.append(r)
    tp_tbl = Table(tp_data)
    tp_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), CHARCOAL),
        ("TEXTCOLOR",     (0,0), (-1,0), OFF_WHITE),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [colors.white, OFF_WHITE]),
        ("GRID",          (0,0), (-1,-1), 0.5, colors.HexColor("#DDD6CA")),
        ("FONTSIZE",      (0,0), (-1,-1), 8),
        ("PADDING",       (0,0), (-1,-1), 5),
    ]))
    story.append(tp_tbl)
    story.append(Spacer(1, 0.4*cm))

    # Alerts
    story.append(Paragraph("Active Alerts", h2))
    crit = [a for a in alerts if a["severity"] == "critical"]
    warn = [a for a in alerts if a["severity"] == "warning"]
    for a_list, label in [(crit, "🔴 Critical"), (warn, "⚠️ Warning")]:
        for a in a_list[:10]:
            story.append(Paragraph(f"<b>{label}: {a['title']}</b>", body))
            story.append(Paragraph(a["message"], body))

    doc.build(story)
    return buf.getvalue()


def _pdf_fallback(kpis, monthly, top_prods, alerts) -> bytes:
    """Plain-text PDF when ReportLab is not installed."""
    lines = ["SMART SALES INSIGHT REPORT",
             f"Generated: {datetime.now().strftime('%d %b %Y %H:%M')}",
             "=" * 60, "",
             "KPIs", "----"]
    for k, v in kpis.items():
        lines.append(f"  {k}: {v}")
    lines += ["", "Top Products", "------------"]
    for _, row in top_prods.head(10).iterrows():
        lines.append(f"  {row.get('product_name', '')}  rev={row.get('total_revenue', 0):,.0f}")
    lines += ["", "Alerts", "------"]
    for a in alerts[:20]:
        lines.append(f"  [{a['severity'].upper()}] {a['title']}: {a['message']}")

    text = "\n".join(lines).encode("utf-8")
    return text
