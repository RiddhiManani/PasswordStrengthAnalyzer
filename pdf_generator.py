"""
PDF report generator using ReportLab.
"""

import os
import json
import tempfile
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, Image as RLImage, KeepTogether
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


EXPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports", "reports")


def generate_analysis_report(analysis_data: dict, extra_analyses: list = None) -> str:
    """
    Generate a PDF security report for a password analysis.
    Returns the file path of the generated PDF.
    """
    if not REPORTLAB_AVAILABLE:
        return ""

    os.makedirs(EXPORTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename  = f"security_report_{timestamp}.pdf"
    filepath  = os.path.join(EXPORTS_DIR, filename)

    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        rightMargin=1.5*cm, leftMargin=1.5*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    # Custom styles
    title_style = ParagraphStyle(
        "CyberTitle", parent=styles["Title"],
        textColor=colors.HexColor("#00d4ff"),
        fontSize=22, spaceAfter=6, spaceBefore=0,
        fontName="Helvetica-Bold"
    )
    h2_style = ParagraphStyle(
        "CyberH2", parent=styles["Heading2"],
        textColor=colors.HexColor("#7c3aed"),
        fontSize=14, spaceAfter=4, spaceBefore=12,
        fontName="Helvetica-Bold"
    )
    body_style = ParagraphStyle(
        "CyberBody", parent=styles["Normal"],
        textColor=colors.HexColor("#2d3748"),
        fontSize=9, spaceAfter=3, leading=14
    )
    rec_style = ParagraphStyle(
        "Rec", parent=styles["Normal"],
        textColor=colors.HexColor("#1a202c"),
        fontSize=9, spaceAfter=2, leftIndent=10, leading=14
    )

    story = []

    # ── Header ────────────────────────────────────────────────────────────────
    story.append(Paragraph("🔒 Password Security Intelligence Report", title_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M:%S')} | "
        f"Classification: CONFIDENTIAL",
        ParagraphStyle("sub", parent=styles["Normal"], textColor=colors.grey, fontSize=8)
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#00d4ff"), spaceAfter=12))

    # ── Executive Summary ─────────────────────────────────────────────────────
    story.append(Paragraph("Executive Summary", h2_style))

    score      = analysis_data.get("strength_score", 0)
    risk       = analysis_data.get("risk_level", "Unknown")
    entropy    = analysis_data.get("entropy_bits", 0)
    crack_time = analysis_data.get("crack_time_display", "Unknown")
    complexity = analysis_data.get("complexity_index", 0)
    masked     = analysis_data.get("password_masked", "****")

    risk_color_map = {
        "Critical": colors.HexColor("#ff3860"),
        "High":     colors.HexColor("#ff8c00"),
        "Medium":   colors.HexColor("#ffd700"),
        "Low":      colors.HexColor("#00d4ff"),
        "Safe":     colors.HexColor("#00ff88"),
    }

    summary_data = [
        ["Metric", "Value", "Status"],
        ["Password (masked)",  masked,                   "—"],
        ["Strength Score",     f"{score}/100",           _score_badge(score)],
        ["Risk Level",         risk,                     risk],
        ["Entropy",            f"{entropy:.1f} bits",    _entropy_label(entropy)],
        ["Estimated Crack Time", crack_time,             "—"],
        ["Complexity Index",   f"{complexity:.1f}/100",  "—"],
        ["Length",             str(analysis_data.get("length", 0)) + " characters", "—"],
    ]

    col_widths = [5*cm, 6*cm, 5*cm]
    tbl = Table(summary_data, colWidths=col_widths)
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  colors.HexColor("#0d1117")),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  colors.HexColor("#00d4ff")),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  10),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
        ("FONTSIZE",      (0, 1), (-1, -1), 9),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("ALIGN",         (1, 0), (1, -1),  "CENTER"),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.4*cm))

    # ── Character Analysis ────────────────────────────────────────────────────
    story.append(Paragraph("Character Composition Analysis", h2_style))

    checks = [
        ("Uppercase Letters (A–Z)", analysis_data.get("has_uppercase")),
        ("Lowercase Letters (a–z)", analysis_data.get("has_lowercase")),
        ("Numbers (0–9)",           analysis_data.get("has_numbers")),
        ("Special Characters",      analysis_data.get("has_special")),
        ("Repeated Characters",     not analysis_data.get("has_repeated")),
        ("Sequential Patterns",     not analysis_data.get("has_sequential")),
        ("Keyboard Patterns",       not analysis_data.get("has_keyboard_pattern")),
        ("Not in Breach List",      not analysis_data.get("is_common")),
    ]

    check_data = [["Check", "Result"]]
    for label, passed in checks:
        status = "✓ PASS" if passed else "✗ FAIL"
        check_data.append([label, status])

    tbl2 = Table(check_data, colWidths=[10*cm, 5*cm])
    row_colors = []
    for i, (label, passed) in enumerate(checks):
        c = colors.HexColor("#e6ffed") if passed else colors.HexColor("#fff0f0")
        row_colors.append(("BACKGROUND", (0, i+1), (-1, i+1), c))

    style_cmds = [
        ("BACKGROUND",    (0, 0), (-1, 0),  colors.HexColor("#0d1117")),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  colors.HexColor("#00d4ff")),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
    ] + row_colors
    tbl2.setStyle(TableStyle(style_cmds))
    story.append(tbl2)
    story.append(Spacer(1, 0.4*cm))

    # ── Recommendations ────────────────────────────────────────────────────────
    recs = analysis_data.get("recommendations", [])
    if recs:
        story.append(Paragraph("Security Recommendations", h2_style))
        for rec in recs:
            story.append(Paragraph(f"• {rec}", rec_style))
        story.append(Spacer(1, 0.3*cm))

    # ── Footer ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0")))
    story.append(Paragraph(
        "Password Security Intelligence Dashboard | Confidential Security Report",
        ParagraphStyle("footer", parent=styles["Normal"],
                       textColor=colors.grey, fontSize=7, alignment=TA_CENTER)
    ))

    doc.build(story)
    return filepath


def _score_badge(score: int) -> str:
    if score >= 80: return "Excellent"
    elif score >= 60: return "Good"
    elif score >= 40: return "Fair"
    elif score >= 20: return "Poor"
    return "Critical"


def _entropy_label(entropy: float) -> str:
    if entropy >= 80: return "Very Strong"
    elif entropy >= 60: return "Strong"
    elif entropy >= 40: return "Moderate"
    elif entropy >= 25: return "Weak"
    return "Very Weak"
