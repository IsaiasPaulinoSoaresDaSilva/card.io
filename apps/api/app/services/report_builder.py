"""Build structured report content and render PDF.

The report is AI-assisted and MUST carry the non-diagnostic disclaimer on every
output path.
"""
from __future__ import annotations

import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.models.ai_prediction import AiPrediction
from app.models.finding import Finding
from app.models.study import Study

DISCLAIMER = (
    "AI-assisted analysis only. Not intended for autonomous diagnosis. "
    "All findings are suggestions requiring physician validation. "
    "This software is not approved medical software."
)


def build_content(
    study: Study, findings: list[Finding], prediction: AiPrediction | None
) -> dict:
    """Assemble the structured JSON content stored on the report."""
    return {
        "disclaimer": DISCLAIMER,
        "patient": {
            "mrn": study.patient.mrn,
            "name": study.patient.full_name,
            "sex": study.patient.sex,
        },
        "study": {
            "uid": study.study_instance_uid,
            "description": study.description,
            "modality": study.modality,
        },
        "cad_rads": prediction.cad_rads.value if prediction and prediction.cad_rads else None,
        "suggested_urgency": prediction.suggested_urgency.value if prediction else None,
        "overall_confidence": prediction.overall_confidence if prediction else None,
        "model": {
            "name": prediction.model_name if prediction else None,
            "version": prediction.model_version if prediction else None,
        },
        "vessels": [
            {
                "vessel": f.vessel.value.upper(),
                "stenosis_percent": f.stenosis_percent,
                "plaque_type": f.plaque_type.value,
                "calcium_score": f.calcium_score,
                "high_risk_features": f.high_risk_features,
                "confidence": f.confidence,
                "description": f.description,
                "physician_edited": f.physician_edited,
            }
            for f in findings
        ],
    }


def build_ai_summary(content: dict) -> str:
    cad = content.get("cad_rads")
    urgency = content.get("suggested_urgency")
    parts = [
        "AI-assisted pre-diagnostic summary (requires physician confirmation):",
    ]
    if cad:
        parts.append(f"Possible CAD-RADS category {cad}.")
    if urgency:
        parts.append(f"Suggested urgency: {urgency}.")
    for v in content.get("vessels", []):
        if v["stenosis_percent"]:
            parts.append(v["description"])
    return " ".join(parts)


def render_pdf(content: dict, physician_notes: str | None) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="CCTA Pre-Diagnostic Report")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Coronary CT Angiography — Pre-Diagnostic Report", styles["Title"]))
    story.append(Spacer(1, 4 * mm))

    disclaimer_style = styles["Normal"].clone("disc")
    disclaimer_style.textColor = colors.red
    disclaimer_style.fontSize = 8
    story.append(Paragraph(content["disclaimer"], disclaimer_style))
    story.append(Spacer(1, 6 * mm))

    p = content["patient"]
    story.append(Paragraph(f"<b>Patient:</b> {p['name']} (MRN {p['mrn']})", styles["Normal"]))
    if content.get("cad_rads"):
        story.append(Paragraph(f"<b>Possible CAD-RADS:</b> {content['cad_rads']}", styles["Normal"]))
    if content.get("suggested_urgency"):
        story.append(Paragraph(f"<b>Suggested urgency:</b> {content['suggested_urgency']}", styles["Normal"]))
    story.append(Spacer(1, 4 * mm))

    table_data = [["Vessel", "Stenosis %", "Plaque", "Calcium", "High-risk", "Conf."]]
    for v in content.get("vessels", []):
        table_data.append([
            v["vessel"],
            str(v["stenosis_percent"] or 0),
            v["plaque_type"],
            str(v["calcium_score"] or 0),
            "yes" if v["high_risk_features"] else "no",
            f"{(v['confidence'] or 0):.2f}",
        ])
    table = Table(table_data, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))
    story.append(table)
    story.append(Spacer(1, 6 * mm))

    story.append(Paragraph("<b>Physician notes</b>", styles["Heading3"]))
    story.append(Paragraph(physician_notes or "—", styles["Normal"]))

    doc.build(story)
    return buf.getvalue()
