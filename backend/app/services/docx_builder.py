from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from datetime import datetime
import os
import io
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from typing import Optional


# ── Colour palette ──────────────────────────────────────────────────
NAVY = "#1a2744"
BLUE = "#2563eb"
GREEN = "#16a34a"
AMBER = "#d97706"
RED = "#dc2626"
LIGHT_BG = "#f8fafc"
GREY = "#64748b"

RATING_COLORS = {
    "AAA": GREEN, "AA": GREEN, "A": "#22c55e",
    "BBB": AMBER, "BB": AMBER, "B": RED, "C": RED,
}


def _fig_to_stream(fig) -> io.BytesIO:
    """Render a matplotlib figure to an in-memory PNG stream."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    buf.seek(0)
    return buf


# ── Chart generators ────────────────────────────────────────────────

def _chart_credit_score_radar(score_data: dict) -> io.BytesIO:
    """Five-Cs radar / pentagon chart."""
    categories = ["Character\n(20%)", "Capacity\n(25%)", "Capital\n(20%)",
                  "Collateral\n(20%)", "Conditions\n(15%)"]
    values = [
        score_data.get("character_score", 0),
        score_data.get("capacity_score", 0),
        score_data.get("capital_score", 0),
        score_data.get("collateral_score", 0),
        score_data.get("conditions_score", 0),
    ]

    N = len(categories)
    angles = [n / float(N) * 2 * math.pi for n in range(N)]
    values_plot = values + [values[0]]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(5, 5), subplot_kw=dict(polar=True))
    ax.set_theta_offset(math.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_rlabel_position(0)

    # Grid
    for ring in [20, 40, 60, 80, 100]:
        ax.plot(angles[:-1] + [angles[0]], [ring] * (N + 1),
                color="#e2e8f0", linewidth=0.5, linestyle="-")

    ax.fill(angles, values_plot, color=BLUE, alpha=0.15)
    ax.plot(angles, values_plot, color=BLUE, linewidth=2.5, marker="o",
            markersize=7, markerfacecolor="white", markeredgewidth=2,
            markeredgecolor=BLUE)

    # Score labels on each vertex
    for i, (angle, val) in enumerate(zip(angles[:-1], values)):
        ax.text(angle, val + 8, f"{val:.0f}", ha="center", va="center",
                fontsize=10, fontweight="bold", color=NAVY)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=9, color=NAVY)
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(["20", "40", "60", "80", "100"], fontsize=7, color=GREY)
    ax.spines["polar"].set_visible(False)

    total = score_data.get("total_score", 0)
    rating = score_data.get("rating", "N/A")
    fig.suptitle(f"Five Cs Credit Score: {total:.0f}/100  (Rating: {rating})",
                 fontsize=13, fontweight="bold", color=NAVY, y=1.02)

    return _fig_to_stream(fig)


def _chart_score_breakdown_bar(score_data: dict) -> io.BytesIO:
    """Horizontal bar chart of the five score components."""
    labels = ["Character", "Capacity", "Capital", "Collateral", "Conditions"]
    scores = [
        score_data.get("character_score", 0),
        score_data.get("capacity_score", 0),
        score_data.get("capital_score", 0),
        score_data.get("collateral_score", 0),
        score_data.get("conditions_score", 0),
    ]
    weights = [20, 25, 20, 20, 15]

    fig, ax = plt.subplots(figsize=(6.5, 3))
    colors = [GREEN if s >= 70 else AMBER if s >= 50 else RED for s in scores]
    bars = ax.barh(labels, scores, color=colors, height=0.55, edgecolor="white")

    for bar, score, weight in zip(bars, scores, weights):
        ax.text(bar.get_width() + 1.5, bar.get_y() + bar.get_height() / 2,
                f"{score:.0f}/100  ({weight}%)", va="center", fontsize=9, color=NAVY)

    ax.set_xlim(0, 115)
    ax.axvline(x=70, color=GREEN, linestyle="--", linewidth=0.8, alpha=0.5)
    ax.axvline(x=50, color=AMBER, linestyle="--", linewidth=0.8, alpha=0.5)
    ax.set_xlabel("Score", fontsize=9, color=GREY)
    ax.tick_params(axis="y", labelsize=10, colors=NAVY)
    ax.tick_params(axis="x", labelsize=8, colors=GREY)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.suptitle("Score Component Breakdown", fontsize=12,
                 fontweight="bold", color=NAVY)
    fig.tight_layout()
    return _fig_to_stream(fig)


def _chart_financials(extractions: dict) -> Optional[io.BytesIO]:
    """Bar chart of key financial metrics from annual report extraction."""
    annual = extractions.get("ANNUAL_REPORT") or extractions.get("annual_report") or {}
    if not annual:
        # Try to find it by schema name
        for k, v in extractions.items():
            if "annual" in k.lower():
                annual = v
                break
    if not annual:
        return None

    metrics = {
        "Revenue": _safe(annual.get("revenue")),
        "EBITDA": _safe(annual.get("ebitda")),
        "PAT": _safe(annual.get("pat")),
        "Net Worth": _safe(annual.get("net_worth")),
        "Total Debt": _safe(annual.get("total_debt")),
        "Total Assets": _safe(annual.get("total_assets")),
    }
    # Filter out None
    metrics = {k: v for k, v in metrics.items() if v is not None and v > 0}
    if len(metrics) < 2:
        return None

    fig, ax = plt.subplots(figsize=(6.5, 3.5))
    x = list(metrics.keys())
    y = list(metrics.values())
    color_map = []
    for k in x:
        if k == "Total Debt":
            color_map.append(RED)
        elif k in ("Revenue", "Total Assets"):
            color_map.append(BLUE)
        else:
            color_map.append(GREEN)

    bars = ax.bar(x, y, color=color_map, width=0.55, edgecolor="white")
    for bar, val in zip(bars, y):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(y) * 0.02,
                f"₹{val:,.0f}", ha="center", va="bottom", fontsize=8,
                fontweight="bold", color=NAVY)

    ax.set_ylabel("INR Crores", fontsize=9, color=GREY)
    ax.tick_params(axis="x", labelsize=9, colors=NAVY, rotation=15)
    ax.tick_params(axis="y", labelsize=8, colors=GREY)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.suptitle("Key Financial Highlights (INR Crores)", fontsize=12,
                 fontweight="bold", color=NAVY)
    fig.tight_layout()
    return _fig_to_stream(fig)


def _chart_shareholding(extractions: dict) -> Optional[io.BytesIO]:
    """Donut chart of shareholding pattern."""
    sh = extractions.get("SHAREHOLDING") or extractions.get("shareholding") or {}
    if not sh:
        for k, v in extractions.items():
            if "sharehold" in k.lower():
                sh = v
                break
    if not sh:
        return None

    labels = []
    sizes = []
    for key, label in [
        ("promoter_holding_pct", "Promoter"),
        ("fii_holding_pct", "FII"),
        ("dii_holding_pct", "DII"),
        ("public_holding_pct", "Public"),
    ]:
        val = _safe(sh.get(key))
        if val is not None and val > 0:
            labels.append(label)
            sizes.append(val)

    if not sizes:
        return None

    # Fill remainder
    total = sum(sizes)
    if total < 99:
        labels.append("Others")
        sizes.append(100 - total)

    colors = [NAVY, BLUE, "#60a5fa", "#94a3b8", "#cbd5e1"][:len(sizes)]

    fig, ax = plt.subplots(figsize=(5, 4))
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct="%1.1f%%", startangle=90,
        colors=colors, pctdistance=0.78, wedgeprops=dict(width=0.45, edgecolor="white"),
    )
    for t in texts:
        t.set_fontsize(9)
        t.set_color(NAVY)
    for t in autotexts:
        t.set_fontsize(8)
        t.set_color("white")
        t.set_fontweight("bold")

    fig.suptitle("Shareholding Pattern", fontsize=12,
                 fontweight="bold", color=NAVY)
    fig.tight_layout()
    return _fig_to_stream(fig)


def _chart_ratios(extractions: dict) -> Optional[io.BytesIO]:
    """Horizontal gauge bars for key financial ratios."""
    annual = extractions.get("ANNUAL_REPORT") or extractions.get("annual_report") or {}
    if not annual:
        for k, v in extractions.items():
            if "annual" in k.lower():
                annual = v
                break
    if not annual:
        return None

    ratios = []
    configs = [
        ("EBITDA Margin (%)", "ebitda_margin", 0, 40, [10, 20]),
        ("D/E Ratio", "debt_equity_ratio", 0, 4, [1, 2]),
        ("Interest Coverage (x)", "interest_coverage_ratio", 0, 10, [2.5, 5]),
        ("Current Ratio", "current_ratio", 0, 3, [1.0, 1.5]),
        ("ROE (%)", "roe", 0, 40, [8, 15]),
        ("ROCE (%)", "roce", 0, 40, [8, 15]),
    ]

    valid = []
    for label, key, lo, hi, thresholds in configs:
        val = _safe(annual.get(key))
        if val is not None:
            valid.append((label, val, lo, hi, thresholds))

    if len(valid) < 2:
        return None

    fig, axes = plt.subplots(len(valid), 1, figsize=(6.5, len(valid) * 0.7 + 0.8))
    if len(valid) == 1:
        axes = [axes]

    for ax, (label, val, lo, hi, thresholds) in zip(axes, valid):
        # Background
        ax.barh(0, hi - lo, left=lo, height=0.6, color="#f1f5f9", edgecolor="none")
        # Value bar
        clamped = min(max(val, lo), hi)
        color = GREEN if val >= thresholds[1] else AMBER if val >= thresholds[0] else RED
        # For D/E ratio, invert logic (lower is better)
        if "D/E" in label:
            color = GREEN if val <= thresholds[0] else AMBER if val <= thresholds[1] else RED
        ax.barh(0, clamped - lo, left=lo, height=0.6, color=color, edgecolor="none")

        ax.set_xlim(lo, hi)
        ax.set_yticks([])
        ax.set_xticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_visible(False)
        ax.spines["left"].set_visible(False)

        ax.text(-0.01, 0, f"{label}:", ha="right", va="center",
                fontsize=8.5, color=NAVY, fontweight="bold",
                transform=ax.get_yaxis_transform())
        ax.text(1.01, 0, f"{val:.2f}" if val < 10 else f"{val:.1f}",
                ha="left", va="center", fontsize=9, color=NAVY, fontweight="bold",
                transform=ax.get_yaxis_transform())

    fig.suptitle("Key Financial Ratios", fontsize=12,
                 fontweight="bold", color=NAVY, y=1.02)
    fig.tight_layout()
    return _fig_to_stream(fig)


# ── Table helpers ───────────────────────────────────────────────────

def _set_cell_shading(cell, color_hex: str):
    """Set background shading on a table cell."""
    shading_elm = cell._element.get_or_add_tcPr()
    shading = shading_elm.makeelement(qn("w:shd"), {
        qn("w:fill"): color_hex.lstrip("#"),
        qn("w:val"): "clear",
    })
    shading_elm.append(shading)


def _add_styled_table(doc, headers: list[str], rows: list[list[str]],
                      header_color: str = "1a2744"):
    """Add a table with styled header row."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.size = Pt(9)
        _set_cell_shading(cell, header_color)

    # Data rows
    for row_data in rows:
        row = table.add_row()
        for i, val in enumerate(row_data):
            row.cells[i].text = str(val)
            for p in row.cells[i].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)

    return table


# ── Main builder ────────────────────────────────────────────────────

def build_credit_report(
    entity_data: dict,
    sections: dict,
    score_data: dict,
    output_path: str,
) -> str:
    """Build a professional DOCX credit assessment report with charts."""
    doc = Document()

    # Base style
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    # ── Cover / Title ───────────────────────────────────────────
    doc.add_paragraph()
    title = doc.add_heading("Credit Assessment Report", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = RGBColor(0x1a, 0x27, 0x44)

    company = doc.add_heading(
        entity_data.get("company_name", "Unknown Company"), level=1
    )
    company.alignment = WD_ALIGN_PARAGRAPH.CENTER

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = meta.add_run(
        f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M IST')}"
    )
    run.italic = True
    run.font.color.rgb = RGBColor(0x64, 0x74, 0x8b)

    # Decision banner
    if score_data:
        decision = score_data.get("decision", "")
        rating = score_data.get("rating", "")
        total = score_data.get("total_score", 0)
        banner = doc.add_paragraph()
        banner.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = banner.add_run(f"  {decision}  |  Rating: {rating}  |  Score: {total:.0f}/100  ")
        run.bold = True
        run.font.size = Pt(14)
        color = RATING_COLORS.get(rating, BLUE)
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        run.font.color.rgb = RGBColor(r, g, b)

    doc.add_paragraph()

    # ── Entity Details Table ────────────────────────────────────
    doc.add_heading("Entity Details", level=2)
    details = [
        ["Company Name", entity_data.get("company_name", "N/A")],
        ["CIN", entity_data.get("cin", "N/A")],
        ["PAN", entity_data.get("pan", "N/A")],
        ["Sector", entity_data.get("sector", "N/A")],
        ["Annual Turnover", f"INR {entity_data.get('annual_turnover', 'N/A')} Crores"],
        ["Loan Type", entity_data.get("loan_type", "N/A")],
        ["Loan Amount", f"INR {entity_data.get('loan_amount', 'N/A')} Crores"],
        ["Tenure", f"{entity_data.get('loan_tenure_months', 'N/A')} months"],
        ["Interest Rate", f"{entity_data.get('interest_rate', 'N/A')}%"],
    ]
    _add_styled_table(doc, ["Parameter", "Value"], details)
    doc.add_paragraph()

    # ── Report narrative sections with inline charts ────────────
    section_titles = [
        ("executive_summary", "1. Executive Summary"),
        ("company_overview", "2. Company Overview"),
        ("financial_analysis", "3. Financial Analysis"),
        ("borrowing_profile", "4. Borrowing Profile Analysis"),
        ("shareholding_analysis", "5. Shareholding Pattern Analysis"),
        ("asset_liability_management", "6. Asset-Liability Management"),
        ("portfolio_quality", "7. Portfolio Quality Assessment"),
        ("credit_score_assessment", "8. Credit Score Assessment"),
        ("cross_verification_findings", "9. Cross-Verification Findings"),
        ("research_findings", "10. Secondary Research Findings"),
        ("swot_analysis", "11. SWOT Analysis"),
        ("recommendation", "12. Recommendation & Conclusion"),
    ]

    for key, title_text in section_titles:
        content = sections.get(key, "Section not available.")
        doc.add_heading(title_text, level=2)
        for para_text in str(content).split("\n\n"):
            para_text = para_text.strip()
            if para_text:
                doc.add_paragraph(para_text)

        # ── Inline chart: Credit Score Assessment → table + radar + bar
        if key == "credit_score_assessment" and score_data and score_data.get("total_score"):
            doc.add_paragraph()
            score_items = [
                ["Total Score", f"{score_data.get('total_score', 'N/A')}/100"],
                ["Rating", str(score_data.get("rating", "N/A"))],
                ["Decision", str(score_data.get("decision", "N/A"))],
                ["Character (20%)", f"{score_data.get('character_score', 'N/A')}/100"],
                ["Capacity (25%)", f"{score_data.get('capacity_score', 'N/A')}/100"],
                ["Capital (20%)", f"{score_data.get('capital_score', 'N/A')}/100"],
                ["Collateral (20%)", f"{score_data.get('collateral_score', 'N/A')}/100"],
                ["Conditions (15%)", f"{score_data.get('conditions_score', 'N/A')}/100"],
            ]
            _add_styled_table(doc, ["Component", "Score"], score_items)
            try:
                radar = _chart_credit_score_radar(score_data)
                doc.add_paragraph()
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(radar, width=Inches(4.2))
            except Exception:
                pass
            try:
                bar = _chart_score_breakdown_bar(score_data)
                doc.add_paragraph()
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(bar, width=Inches(5.5))
            except Exception:
                pass

        doc.add_paragraph()

    # ── Footer ──────────────────────────────────────────────────
    doc.add_paragraph()
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("--- End of Report ---")
    run.italic = True
    run.font.color.rgb = RGBColor(128, 128, 128)

    disclaimer = doc.add_paragraph()
    disclaimer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = disclaimer.add_run(
        "This report is generated by Credex AI-powered Credit Decisioning Engine. "
        "All data should be independently verified before making lending decisions."
    )
    run.italic = True
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(128, 128, 128)

    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    return output_path


def build_credit_report_with_data(
    entity_data: dict,
    sections: dict,
    score_data: dict,
    extractions: dict,
    output_path: str,
) -> str:
    """Build report with full extraction data for charts."""
    doc = Document()

    # Base style
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    # ── Cover / Title ───────────────────────────────────────────
    doc.add_paragraph()
    title = doc.add_heading("Credit Assessment Report", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = RGBColor(0x1a, 0x27, 0x44)

    company = doc.add_heading(
        entity_data.get("company_name", "Unknown Company"), level=1
    )
    company.alignment = WD_ALIGN_PARAGRAPH.CENTER

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = meta.add_run(
        f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M IST')}"
    )
    run.italic = True
    run.font.color.rgb = RGBColor(0x64, 0x74, 0x8b)

    # Decision banner
    if score_data:
        decision = score_data.get("decision", "")
        rating = score_data.get("rating", "")
        total = score_data.get("total_score", 0)
        banner = doc.add_paragraph()
        banner.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = banner.add_run(f"  {decision}  |  Rating: {rating}  |  Score: {total:.0f}/100  ")
        run.bold = True
        run.font.size = Pt(14)
        color = RATING_COLORS.get(rating, BLUE)
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        run.font.color.rgb = RGBColor(r, g, b)

    doc.add_paragraph()

    # ── Entity Details Table ────────────────────────────────────
    doc.add_heading("Entity Details", level=2)
    details = [
        ["Company Name", entity_data.get("company_name", "N/A")],
        ["CIN", entity_data.get("cin", "N/A")],
        ["PAN", entity_data.get("pan", "N/A")],
        ["Sector", entity_data.get("sector", "N/A")],
        ["Annual Turnover", f"INR {entity_data.get('annual_turnover', 'N/A')} Crores"],
        ["Loan Type", entity_data.get("loan_type", "N/A")],
        ["Loan Amount", f"INR {entity_data.get('loan_amount', 'N/A')} Crores"],
        ["Tenure", f"{entity_data.get('loan_tenure_months', 'N/A')} months"],
        ["Interest Rate", f"{entity_data.get('interest_rate', 'N/A')}%"],
    ]
    _add_styled_table(doc, ["Parameter", "Value"], details)
    doc.add_paragraph()

    # ── Report narrative sections with inline charts ────────────
    section_titles = [
        ("executive_summary", "1. Executive Summary"),
        ("company_overview", "2. Company Overview"),
        ("financial_analysis", "3. Financial Analysis"),
        ("borrowing_profile", "4. Borrowing Profile Analysis"),
        ("shareholding_analysis", "5. Shareholding Pattern Analysis"),
        ("asset_liability_management", "6. Asset-Liability Management"),
        ("portfolio_quality", "7. Portfolio Quality Assessment"),
        ("credit_score_assessment", "8. Credit Score Assessment"),
        ("cross_verification_findings", "9. Cross-Verification Findings"),
        ("research_findings", "10. Secondary Research Findings"),
        ("swot_analysis", "11. SWOT Analysis"),
        ("recommendation", "12. Recommendation & Conclusion"),
    ]

    for key, title_text in section_titles:
        content = sections.get(key, "Section not available.")
        doc.add_heading(title_text, level=2)
        for para_text in str(content).split("\n\n"):
            para_text = para_text.strip()
            if para_text:
                doc.add_paragraph(para_text)

        # ── Inline chart: Financial Analysis → financials + ratios
        if key == "financial_analysis" and extractions:
            try:
                fin_chart = _chart_financials(extractions)
                if fin_chart:
                    doc.add_paragraph()
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.add_run().add_picture(fin_chart, width=Inches(5.5))
            except Exception:
                pass
            try:
                ratios_chart = _chart_ratios(extractions)
                if ratios_chart:
                    doc.add_paragraph()
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.add_run().add_picture(ratios_chart, width=Inches(5.5))
            except Exception:
                pass

        # ── Inline chart: Shareholding Analysis → donut
        if key == "shareholding_analysis" and extractions:
            try:
                sh_chart = _chart_shareholding(extractions)
                if sh_chart:
                    doc.add_paragraph()
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.add_run().add_picture(sh_chart, width=Inches(4.2))
            except Exception:
                pass

        # ── Inline chart: Credit Score Assessment → table + radar + bar
        if key == "credit_score_assessment" and score_data and score_data.get("total_score"):
            doc.add_paragraph()
            score_items = [
                ["Total Score", f"{score_data.get('total_score', 'N/A')}/100"],
                ["Rating", str(score_data.get("rating", "N/A"))],
                ["Decision", str(score_data.get("decision", "N/A"))],
                ["Character (20%)", f"{score_data.get('character_score', 'N/A')}/100"],
                ["Capacity (25%)", f"{score_data.get('capacity_score', 'N/A')}/100"],
                ["Capital (20%)", f"{score_data.get('capital_score', 'N/A')}/100"],
                ["Collateral (20%)", f"{score_data.get('collateral_score', 'N/A')}/100"],
                ["Conditions (15%)", f"{score_data.get('conditions_score', 'N/A')}/100"],
            ]
            _add_styled_table(doc, ["Component", "Score"], score_items)
            try:
                radar = _chart_credit_score_radar(score_data)
                doc.add_paragraph()
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(radar, width=Inches(4.2))
            except Exception:
                pass
            try:
                bar = _chart_score_breakdown_bar(score_data)
                doc.add_paragraph()
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(bar, width=Inches(5.5))
            except Exception:
                pass

        doc.add_paragraph()

    # ── Footer ──────────────────────────────────────────────────
    doc.add_paragraph()
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("--- End of Report ---")
    run.italic = True
    run.font.color.rgb = RGBColor(128, 128, 128)

    disclaimer = doc.add_paragraph()
    disclaimer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = disclaimer.add_run(
        "This report is generated by Credex AI-powered Credit Decisioning Engine. "
        "All data should be independently verified before making lending decisions."
    )
    run.italic = True
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(128, 128, 128)

    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    return output_path


def _safe(val) -> Optional[float]:
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None
