
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, Image, KeepTogether
)

NAVY = colors.HexColor("#14243A")
GOLD = colors.HexColor("#E8A51B")
LIGHT = colors.HexColor("#F3F6FA")

FIELD_LABELS = {
    "aadhaar": "Aadhaar Card",
    "pan": "PAN Card",
    "electricity": "Electricity Bill",
    "bank": "Cancelled Cheque / Bank Passbook",
    "mobile_number": "Mobile Number",
    "email_id": "Email ID",
    "home_location": "Home Current Location"
}

def generate_verification_pdf(
    verification_result,
    document_results,
    customer_details,
    logo_path=None,
    name_result=None
):
    """Generate a staff-review PDF from structured findings."""

    from verification_rules import explain_verification_status

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="SolVeraTitle",
        parent=styles["Heading1"],
        fontSize=19,
        leading=24,
        textColor=NAVY,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SolVeraBody",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=NAVY
    ))

    styles.add(ParagraphStyle(
        name="SolVeraSmall",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=NAVY
    ))

    story = []

    if logo_path and Path(logo_path).exists():
        logo = Image(str(logo_path), width=43*mm, height=25*mm)
        logo.hAlign = "LEFT"
        story.append(logo)

    story.append(Spacer(1, 6*mm))

    story.append(Paragraph(
        "Solar Sahayak AI - Document Verification Report",
        styles["SolVeraTitle"]
    ))

    story.append(Paragraph(
        "Rana Solar Solution | Pre-Submission Staff Review",
        styles["SolVeraBody"]
    ))

    story.append(Spacer(1, 7*mm))

    details = [
        ("Customer Name", customer_details.get("customer_name", "")),
        ("Mobile Number", customer_details.get("mobile_number", "")),
        ("Email ID", customer_details.get("email_id", "")),
        ("Home Current Location", customer_details.get("home_location", ""))
    ]

    for label, value in details:
        story.append(Paragraph(
            f"<b>{escape(label)}:</b> {escape(str(value))}",
            styles["SolVeraBody"]
        ))
        story.append(Spacer(1, 2*mm))

    story.append(Spacer(1, 5*mm))

    story.append(Paragraph(
        "Seven-Item Verification Checklist",
        styles["Heading2"]
    ))

    table_data = [[
        Paragraph("<b>Requirement</b>", styles["SolVeraSmall"]),
        Paragraph("<b>Status</b>", styles["SolVeraSmall"]),
        Paragraph("<b>Explanation</b>", styles["SolVeraSmall"])
    ]]

    for field, item in verification_result["checklist"].items():

        explanation = explain_verification_status(
            field,
            item,
            document_results.get(field)
        )

        table_data.append([
            Paragraph(
                escape(FIELD_LABELS.get(field, field)),
                styles["SolVeraSmall"]
            ),
            Paragraph(
                escape(item["status"]),
                styles["SolVeraSmall"]
            ),
            Paragraph(
                escape(explanation),
                styles["SolVeraSmall"]
            )
        ])

    table = Table(
        table_data,
        colWidths=[43*mm, 34*mm, 97*mm],
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, LIGHT
        ]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("LINEBELOW", (0, 0), (-1, 0), 2, GOLD)
    ]))

    story.append(table)
    story.append(Spacer(1, 8*mm))

    # SOLVERA NAME VERIFICATION REPORT

    if name_result is not None:

        story.append(Paragraph(
            "Customer Name Consistency",
            styles["Heading2"]
        ))

        story.append(Paragraph(
            "<b>Name Verification Status:</b> "
            + escape(name_result.get("overall_status", "UNKNOWN")),
            styles["SolVeraBody"]
        ))

        story.append(Spacer(1, 3*mm))

        for field, comparison in name_result.get(
            "comparisons", {}
        ).items():

            extracted = comparison.get("extracted_name") or "Not found"
            comparison_status = comparison.get("status", "UNKNOWN")

            story.append(Paragraph(
                escape(FIELD_LABELS.get(field, field))
                + ": "
                + escape(str(extracted))
                + " - "
                + escape(comparison_status),
                styles["SolVeraSmall"]
            ))

            story.append(Spacer(1, 2*mm))

        story.append(Spacer(1, 5*mm))

    status = verification_result["overall_status"]

    if name_result is not None:
        name_status = name_result.get("overall_status")

        if name_status != "NAMES_MATCH":
            if status == "READY_FOR_STAFF_REVIEW":
                status = "MANUAL_REVIEW_REQUIRED"

    story.append(Paragraph(
        f"<b>Overall Status:</b> {escape(status)}",
        styles["SolVeraBody"]
    ))

    story.append(Spacer(1, 5*mm))

    recommendations = {
        "READY_FOR_STAFF_REVIEW":
            "All seven checklist items were identified. "
            "Authorized staff must confirm the original "
            "documents before forwarding the application.",

        "CORRECTIONS_REQUIRED":
            "One or more checklist requirements are missing "
            "or incorrectly classified. Review the findings "
            "and obtain the appropriate documents or details.",

        "MANUAL_REVIEW_REQUIRED":
            "One or more documents require manual review. "
            "Staff must resolve the flagged findings before "
            "forwarding the application."
    }

    story.append(Paragraph(
        "<b>Recommended Action:</b> "
        + escape(recommendations.get(status, "Staff review required.")),
        styles["SolVeraBody"]
    ))

    story.append(Spacer(1, 9*mm))

    story.append(Paragraph(
        "<b>Important:</b> This is an AI-assisted preliminary "
        "checklist report. It does not authenticate Aadhaar, "
        "PAN or banking documents, establish identity, "
        "or guarantee acceptance by a banking partner. "
        "Final confirmation remains with authorized staff.",
        styles["SolVeraSmall"]
    ))

    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()
