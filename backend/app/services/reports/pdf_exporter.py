import io
from typing import Any, Dict, List
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_report_pdf(
    title: str,
    verdict: str,
    confidence_score: float,
    confidence_label: str,
    analysis_mode: str,
    sections: List[Dict[str, Any]],
    disclaimer: str,
) -> bytes:
    """Render a clean, structured multi-section PDF investigation report using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=f"FinGuard AI Report - {title}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "FGTitle",
        parent=styles["Heading1"],
        fontSize=17,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "FGSubtitle",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )
    sec_heading_style = ParagraphStyle(
        "FGSection",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=10,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "FGBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=5,
    )
    tag_style = ParagraphStyle(
        "FGTag",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=3,
    )

    story = [
        Paragraph(escape(f"FinGuard AI — Investigation Report"), title_style),
        Paragraph(
            escape(
                f"{title}  |  Verdict: {verdict}  |  Confidence: {confidence_score:.1f}% ({confidence_label})  |  Engine: {analysis_mode}"
            ),
            subtitle_style,
        ),
    ]

    summary_table = Table(
        [
            ["Final Verdict", verdict],
            ["Confidence Level", f"{confidence_score:.1f}% ({confidence_label})"],
            ["Analysis Engine", analysis_mode],
        ],
        colWidths=[45 * mm, 128 * mm],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F1F5F9")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 8))

    for sec in sections:
        story.append(
            Paragraph(
                escape(f"{sec['section_number']}. {sec['title']}"),
                sec_heading_style,
            )
        )
        story.append(
            Paragraph(
                escape(f"Classification: {sec.get('fact_vs_ai_label', 'Analysis')}"),
                tag_style,
            )
        )
        story.append(Paragraph(escape(str(sec.get("summary", ""))), body_style))

        details = sec.get("details")
        if isinstance(details, dict):
            for k, v in details.items():
                if v is None or v == [] or v == "":
                    continue
                val_str = "; ".join(str(x) for x in v) if isinstance(v, list) else str(v)
                story.append(Paragraph(escape(f"• {k.replace('_', ' ').title()}: {val_str[:700]}"), body_style))
        elif isinstance(details, list):
            for item in details[:8]:
                if isinstance(item, dict):
                    label = item.get("title") or item.get("source_title") or item.get("claim_text") or item.get("publisher") or "Item"
                    detail_txt = item.get("computed_summary") or item.get("explanation") or item.get("stance_summary") or item.get("why_suspicious") or item.get("url") or ""
                    story.append(Paragraph(escape(f"• {str(label)[:140]}: {str(detail_txt)[:360]}"), body_style))
                else:
                    story.append(Paragraph(escape(f"• {str(item)[:400]}"), body_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph(escape(f"Disclaimer: {disclaimer}"), tag_style))

    doc.build(story)
    return buffer.getvalue()
