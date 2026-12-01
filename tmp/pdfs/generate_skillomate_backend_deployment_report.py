#!/usr/bin/env python3

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output" / "pdf" / "skillomate-backend-deployment-comparison-2026-12-01.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN_X = 18 * mm
MARGIN_TOP = 17 * mm
MARGIN_BOTTOM = 16 * mm

NAVY = colors.HexColor("#172554")
BLUE = colors.HexColor("#2563EB")
SKY = colors.HexColor("#EAF2FF")
GREEN = colors.HexColor("#15803D")
GREEN_BG = colors.HexColor("#ECFDF3")
AMBER = colors.HexColor("#B45309")
AMBER_BG = colors.HexColor("#FFF7E6")
TEXT = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#64748B")
BORDER = colors.HexColor("#D8E1EC")
LIGHT = colors.HexColor("#F8FAFC")
WHITE = colors.white


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=27,
        textColor=NAVY,
        alignment=TA_LEFT,
        spaceAfter=4 * mm,
    )
)
styles.add(
    ParagraphStyle(
        name="Subtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=MUTED,
        spaceAfter=5 * mm,
    )
)
styles.add(
    ParagraphStyle(
        name="Section",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12.5,
        leading=16,
        textColor=NAVY,
        spaceBefore=2.5 * mm,
        spaceAfter=2.5 * mm,
    )
)
styles.add(
    ParagraphStyle(
        name="BodySmall",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.7,
        leading=12.5,
        textColor=TEXT,
    )
)
styles.add(
    ParagraphStyle(
        name="BodySmallMuted",
        parent=styles["BodySmall"],
        textColor=MUTED,
    )
)
styles.add(
    ParagraphStyle(
        name="Cell",
        parent=styles["BodySmall"],
        fontSize=8.2,
        leading=11,
    )
)
styles.add(
    ParagraphStyle(
        name="CellBold",
        parent=styles["Cell"],
        fontName="Helvetica-Bold",
        textColor=NAVY,
    )
)
styles.add(
    ParagraphStyle(
        name="CellCenter",
        parent=styles["Cell"],
        alignment=TA_CENTER,
    )
)
styles.add(
    ParagraphStyle(
        name="HeaderCell",
        parent=styles["Cell"],
        fontName="Helvetica-Bold",
        textColor=WHITE,
    )
)
styles.add(
    ParagraphStyle(
        name="Badge",
        parent=styles["Cell"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=GREEN,
        alignment=TA_CENTER,
    )
)


def p(text, style="Cell"):
    return Paragraph(text, styles[style])


def draw_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_HEIGHT - 7 * mm, PAGE_WIDTH, 7 * mm, stroke=0, fill=1)
    canvas.setStrokeColor(BORDER)
    canvas.line(MARGIN_X, 12 * mm, PAGE_WIDTH - MARGIN_X, 12 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN_X, 7.5 * mm, "Skillomate Production - Backend Deployment Record")
    canvas.drawRightString(PAGE_WIDTH - MARGIN_X, 7.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc = BaseDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    leftMargin=MARGIN_X,
    rightMargin=MARGIN_X,
    topMargin=MARGIN_TOP,
    bottomMargin=MARGIN_BOTTOM,
    title="Skillomate Backend Deployment Comparison - 1 December 2026",
    author="OpenAI Codex",
    subject="Production backend deployment comparison and verification report",
)
frame = Frame(
    doc.leftMargin,
    doc.bottomMargin,
    doc.width,
    doc.height,
    id="content",
    leftPadding=0,
    rightPadding=0,
    topPadding=0,
    bottomPadding=0,
)
doc.addPageTemplates([PageTemplate(id="report", frames=[frame], onPage=draw_page)])

story = []
story.append(Paragraph("Skillomate Backend Deployment Comparison", styles["ReportTitle"]))
story.append(
    Paragraph(
        "Production rolling deployment executed on 1 December 2026 at 17:02 IST in AWS ap-south-1.",
        styles["Subtitle"],
    )
)

status = Table(
    [[p("SUCCESS - NO CODE DELTA", "Badge"), p("Production was already on the latest origin/main commit. The rollout revalidated every safety and health gate without changing application code.", "BodySmall")]],
    colWidths=[48 * mm, doc.width - 48 * mm],
)
status.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, -1), GREEN_BG),
            ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#86C89A")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]
    )
)
story.extend([status, Spacer(1, 4 * mm)])

metadata = [
    [p("Scope", "CellBold"), p("Backend only"), p("Transport", "CellBold"), p("AWS Systems Manager Run Command")],
    [p("Region", "CellBold"), p("ap-south-1"), p("Fleet", "CellBold"), p("skillomate-backend-asg - 3 instances")],
    [p("Previous version", "CellBold"), p("e03da4c3"), p("Deployment target", "CellBold"), p("e03da4c3")],
    [p("Commit date", "CellBold"), p("21 Nov 2026, 14:21 IST"), p("Configuration", "CellBold"), p("105 SSM parameters validated")],
]
meta_table = Table(metadata, colWidths=[29 * mm, 51 * mm, 29 * mm, doc.width - 109 * mm])
meta_table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]
    )
)
story.extend([meta_table, Spacer(1, 4 * mm)])

story.append(Paragraph("Previous vs deployed state", styles["Section"]))
comparison = [
    [p("Area", "HeaderCell"), p("Previous production", "HeaderCell"), p("Deployment result", "HeaderCell")],
    [p("Git commit", "CellBold"), p("e03da4c3"), p("Same commit - no source delta")],
    [p("Code changes", "CellBold"), p("Current origin/main"), p("None")],
    [p("Features / bug fixes", "CellBold"), p("Already deployed"), p("None introduced by this rollout")],
    [p("Build / dependencies", "CellBold"), p("Existing production runtime"), p("No build or dependency install required")],
    [p("Configuration", "CellBold"), p("SSM-backed production configuration"), p("105 parameters revalidated successfully")],
    [p("Runtime", "CellBold"), p("Healthy on all three instances"), p("Remained healthy; no application restart required")],
]
comparison_table = Table(comparison, colWidths=[35 * mm, 65 * mm, doc.width - 100 * mm], repeatRows=1)
comparison_table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]
    )
)
story.extend([comparison_table, Spacer(1, 4 * mm)])

story.append(Paragraph("Rolling deployment execution", styles["Section"]))
instances = [
    [p("Instance", "HeaderCell"), p("Preflight", "HeaderCell"), p("Deploy result", "HeaderCell"), p("Application checks", "HeaderCell")],
    [p("i-08e304a60b70ff3ad"), p("SSM connected"), p("Success - already latest"), p("Health, readiness, courses passed")],
    [p("i-0c57f3f6ef4337f6b"), p("SSM connected"), p("Success - already latest"), p("Health, readiness, courses passed")],
    [p("i-0f517d19c35d0830a"), p("SSM connected"), p("Success - already latest"), p("Health, readiness, courses passed")],
]
instance_table = Table(instances, colWidths=[43 * mm, 34 * mm, 45 * mm, doc.width - 122 * mm], repeatRows=1)
instance_table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, SKY]),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]
    )
)
story.extend([instance_table, Spacer(1, 4 * mm)])

verification_cards = Table(
    [
        [
            p("<b>ASG</b><br/>3/3 InService and Healthy", "CellCenter"),
            p("<b>Load balancer</b><br/>3/3 targets healthy", "CellCenter"),
            p("<b>Public readiness</b><br/>MongoDB and Redis connected", "CellCenter"),
            p("<b>Courses API</b><br/>HTTP 200 - 10 records", "CellCenter"),
        ]
    ],
    colWidths=[doc.width / 4.0] * 4,
)
verification_cards.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, -1), GREEN_BG),
            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#86C89A")),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B7DFC2")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]
    )
)
story.append(KeepTogether([Paragraph("Post-deployment verification", styles["Section"]), verification_cards]))
story.append(Spacer(1, 4 * mm))

notes = Table(
    [[p("Operational conclusion", "CellBold"), p("The requested backend deployment completed successfully. Because the previous and target commits were identical, the correct outcome was a no-op rollout with full configuration and health verification. No feature, bug-fix, dependency, or build change was introduced.", "BodySmall")]],
    colWidths=[38 * mm, doc.width - 38 * mm],
)
notes.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
            ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#E8BC73")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]
    )
)
story.append(notes)

doc.build(story)
print(OUTPUT)
