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
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "pdf" / "skillomate-ios-build36-comparison-2026-11-28.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

PAGE_W, PAGE_H = A4
NAVY = colors.HexColor("#0B1739")
BLUE = colors.HexColor("#3157E6")
CYAN = colors.HexColor("#32C5D2")
INK = colors.HexColor("#172033")
MUTED = colors.HexColor("#5B6475")
PALE = colors.HexColor("#F4F7FC")
LINE = colors.HexColor("#DDE4F1")
GREEN = colors.HexColor("#16835A")
GREEN_BG = colors.HexColor("#EAF8F2")
AMBER = colors.HexColor("#9A6300")
AMBER_BG = colors.HexColor("#FFF6DE")
WHITE = colors.white


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=25, leading=29, textColor=WHITE, alignment=TA_LEFT, spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="ReportSubtitle", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=10.5, leading=15, textColor=colors.HexColor("#D7E2FF"),
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=15, leading=19, textColor=NAVY, spaceBefore=4, spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="Subsection", parent=styles["Heading3"], fontName="Helvetica-Bold",
    fontSize=11.5, leading=14, textColor=BLUE, spaceBefore=3, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="BodySmall", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=9, leading=13, textColor=INK, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="BulletSmall", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8.8, leading=12.4, textColor=INK, leftIndent=12, firstLineIndent=-7,
    bulletIndent=3, spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="Tiny", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=7.8, leading=10.8, textColor=MUTED,
))
styles.add(ParagraphStyle(
    name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=8, leading=10, textColor=WHITE,
))
styles.add(ParagraphStyle(
    name="TableCell", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8, leading=10.5, textColor=INK,
))
styles.add(ParagraphStyle(
    name="TableCellBold", parent=styles["TableCell"], fontName="Helvetica-Bold",
))
styles.add(ParagraphStyle(
    name="Kicker", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=8.5, leading=11, textColor=CYAN, spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="CardNumber", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=17, leading=19, textColor=NAVY, alignment=TA_CENTER,
))
styles.add(ParagraphStyle(
    name="CardLabel", parent=styles["Tiny"], fontName="Helvetica-Bold",
    alignment=TA_CENTER,
))


def P(text, style="BodySmall"):
    return Paragraph(text, styles[style])


def bullet(text):
    return Paragraph("- " + text, styles["BulletSmall"])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 14 * mm, PAGE_W - 18 * mm, 14 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 9.5 * mm, "Skillomate iOS build comparison - 28 Nov 2026")
    canvas.drawRightString(PAGE_W - 18 * mm, 9.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc = BaseDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=18 * mm, rightMargin=18 * mm,
    topMargin=17 * mm, bottomMargin=19 * mm,
    title="Skillomate iOS Build 36 Comparison Report",
    author="Codex",
    subject="Comparison of Skillomate iOS 1.0 build 33 and build 36",
)
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=footer)])


story = []

# Cover band
cover = Table([
    [P("RELEASE BUILD REPORT", "Kicker")],
    [P("Skillomate iOS<br/>Build 36", "ReportTitle")],
    [P("Version 1.0 | App Store export | Comparison with the last archived release, build 33", "ReportSubtitle")],
], colWidths=[doc.width - 20 * mm])
cover.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), NAVY),
    ("LEFTPADDING", (0, 0), (-1, -1), 10 * mm),
    ("RIGHTPADDING", (0, 0), (-1, -1), 10 * mm),
    ("TOPPADDING", (0, 0), (-1, 0), 9 * mm),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 1 * mm),
    ("TOPPADDING", (0, 1), (-1, 1), 1 * mm),
    ("BOTTOMPADDING", (0, 1), (-1, 1), 2 * mm),
    ("TOPPADDING", (0, 2), (-1, 2), 0),
    ("BOTTOMPADDING", (0, 2), (-1, 2), 9 * mm),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story += [cover, Spacer(1, 8 * mm)]

story += [P("Release outcome", "Section")]
outcome = Table([
    [P("36", "CardNumber"), P("217/217", "CardNumber"), P("18.71 MB", "CardNumber")],
    [P("iOS build", "CardLabel"), P("mobile tests passed", "CardLabel"), P("IPA size", "CardLabel")],
], colWidths=[doc.width / 3] * 3)
outcome.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), PALE),
    ("BOX", (0, 0), (-1, -1), 0.7, LINE),
    ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE),
    ("TOPPADDING", (0, 0), (-1, 0), 8),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 1),
    ("TOPPADDING", (0, 1), (-1, 1), 1),
    ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
]))
story += [outcome, Spacer(1, 5 * mm)]

status = Table([[P("READY", "TableCellBold"), P(
    "The Release archive and App Store Connect export both succeeded. The IPA metadata, archive integrity, distribution identity, entitlements, and bundle identifier were verified.",
    "TableCell")]], colWidths=[24 * mm, doc.width - 24 * mm])
status.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), GREEN_BG),
    ("TEXTCOLOR", (0, 0), (0, 0), GREEN),
    ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#B8E3D2")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))
story += [status, Spacer(1, 5 * mm)]

story += [P("Version and artifact comparison", "Section")]
comparison_data = [
    [P("Item", "TableHead"), P("Previous archived release", "TableHead"), P("New release", "TableHead")],
    [P("Marketing version", "TableCellBold"), P("1.0", "TableCell"), P("1.0", "TableCell")],
    [P("Build number", "TableCellBold"), P("33", "TableCell"), P("36", "TableCell")],
    [P("Source baseline", "TableCellBold"), P("d8f98a5a (28 Oct 2026)", "TableCell"), P("e03da4c3 + build 36 metadata", "TableCell")],
    [P("Bundle identifier", "TableCellBold"), P("com.alihussainkhan.edunexfinal", "TableCell"), P("com.alihussainkhan.edunexfinal", "TableCell")],
    [P("IPA size", "TableCellBold"), P("19,563,768 bytes", "TableCell"), P("19,616,129 bytes", "TableCell")],
    [P("Distribution", "TableCellBold"), P("App Store export", "TableCell"), P("App Store Connect export", "TableCell")],
]
comparison = Table(comparison_data, colWidths=[39 * mm, 65 * mm, 68 * mm], repeatRows=1)
comparison.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), BLUE),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
    ("GRID", (0, 0), (-1, -1), 0.5, LINE),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))
story += [comparison, Spacer(1, 4 * mm)]
story += [P(
    "Build 35 existed as project configuration but no build 35 archive was present. This report therefore compares build 36 with build 33, the latest verifiable prior archived release. The release request itself advanced the configured build number from 35 to 36 without changing version 1.0.",
    "Tiny")]

story.append(PageBreak())

story += [P("What changed since build 33", "Section")]
story += [P("Scope: 40 mobile files changed, 4,153 insertions and 662 deletions between source commit d8f98a5a and the synchronized build baseline e03da4c3.", "BodySmall")]

changes = [
    ("Playback, navigation, and artwork", [
        "Seeking now preserves the user\'s play or pause intent, including skip controls, drag commits, buffering, source reloads, and status changes.",
        "Only the active lesson and its controls remain exposed to accessibility; hidden chrome, inactive cells, and obscured sheets are excluded.",
        "Lecture picker and notes navigation were hardened, and invalid lesson selections can no longer move or dismiss the active view.",
        "Thumbnail selection rejects video manifests and media files, then advances through valid portrait, provider, and course artwork fallbacks.",
    ]),
    ("Learning, loading, and recovery", [
        "Continue Learning now prioritizes the most recent unfinished course and resumes the correct lesson and position.",
        "Course, Wishlist, and AI availability requests now handle timeouts, malformed responses, retries, cancellation, and stale responses without corrupting usable cached state.",
        "Profile statistics display verified counts and use N/A for unavailable or malformed values instead of fabricating zero.",
    ]),
    ("Downloads and account isolation", [
        "Downloads are account-scoped, reject ownerless legacy data, cancel safely at logout, and prevent late callbacks from crossing account sessions.",
        "Preparation, transfer, segmented HLS cancellation, final verification, retry, and saved-state presentation were expanded and tested.",
    ]),
]
for heading, items in changes:
    block = [P(heading, "Subsection")] + [bullet(item) for item in items]
    story.append(KeepTogether(block))

story += [Spacer(1, 2 * mm), P("Privacy, AI, authentication, and subscriptions", "Subsection")]
for item in [
    "AI disclosure now requires explicit consent, persists and re-reads the decision, supports withdrawal, and fails closed for malformed, offline, or legacy responses.",
    "AI answers gained structured Markdown rendering and a custom report-reason flow with duplicate-submit and late-response protection.",
    "Indian mobile numbers are normalized consistently across sign-in, registration, OTP, resend, verification, and password reset paths.",
    "Membership actions, subscription presentation, and verified entitlement display were hardened so stale or invalid billing state cannot imply active access.",
    "Progress-save failures now retain actionable retry feedback and protect the next account from late success or failure callbacks.",
]:
    story.append(bullet(item))

story.append(PageBreak())

story += [P("Build and configuration changes", "Section")]
config_data = [
    [P("Area", "TableHead"), P("Change", "TableHead")],
    [P("Versioning", "TableCellBold"), P("app.json ios.buildNumber and both Xcode CURRENT_PROJECT_VERSION values changed from 35 to 36. MARKETING_VERSION remains 1.0.", "TableCell")],
    [P("Privacy", "TableCellBold"), P("The app privacy manifest was updated in the post-build-33 source line; App Store privacy resources are present in the exported app.", "TableCell")],
    [P("Dependencies", "TableCellBold"), P("The iOS Pod lockfile changed with the synchronized source. The build used the checked-in workspace and installed Pods.", "TableCell")],
    [P("Signing", "TableCellBold"), P("App Store export uses team LJ48CVC23W, Apple Distribution identity SHA-1 1D8AE260BA39ECBF5ABCCDB36F46431314B6DDB2, and get-task-allow=false.", "TableCell")],
    [P("Target", "TableCellBold"), P("Release configuration, generic iOS device, arm64, minimum deployment target iOS 16.4.", "TableCell")],
]
config = Table(config_data, colWidths=[34 * mm, 138 * mm], repeatRows=1)
config.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), BLUE),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
    ("GRID", (0, 0), (-1, -1), 0.5, LINE),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [config, Spacer(1, 6 * mm)]

story += [P("Testing and verification", "Section")]
checks = [
    ("PASS", "Mobile regression suite", "node --test tests/*.test.js: 217 passed, 0 failed, 0 skipped."),
    ("PASS", "Release archive", "xcodebuild archive completed successfully for the ProtectedVideo workspace and Release scheme."),
    ("PASS", "App Store export", "xcodebuild -exportArchive completed successfully and produced Skillomate.ipa."),
    ("PASS", "Metadata", "Archive and IPA both report version 1.0, build 36, and bundle ID com.alihussainkhan.edunexfinal."),
    ("PASS", "Signing", "Deep strict code-sign verification passed under keychain access; the Apple Distribution identity is valid and the designated requirement is satisfied."),
    ("PASS", "Packaging", "unzip tested every IPA entry with no compressed-data errors; app architecture is arm64."),
    ("PASS", "Configuration", "Info.plist and both export option plists passed plutil validation; git diff --check passed."),
]
check_rows = [[P("Status", "TableHead"), P("Check", "TableHead"), P("Result", "TableHead")]]
for status_text, check, result in checks:
    check_rows.append([P(status_text, "TableCellBold"), P(check, "TableCellBold"), P(result, "TableCell")])
checks_table = Table(check_rows, colWidths=[20 * mm, 43 * mm, 109 * mm], repeatRows=1)
checks_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), BLUE),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
    ("TEXTCOLOR", (0, 1), (0, -1), GREEN),
    ("GRID", (0, 0), (-1, -1), 0.5, LINE),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))
story += [checks_table]

story.append(PageBreak())

story += [P("Release artifacts and audit data", "Section")]
artifact_data = [
    [P("Artifact", "TableHead"), P("Location / value", "TableHead")],
    [P("Archive", "TableCellBold"), P("appcopyai/releases/ios/Skillomate-1.0-build36.xcarchive", "TableCell")],
    [P("IPA", "TableCellBold"), P("appcopyai/releases/ios/Skillomate-1.0-build36-app-store-export/Skillomate.ipa", "TableCell")],
    [P("IPA SHA-256", "TableCellBold"), P("fae24ea33e723bccbdbebd2f906da94c21eb5f0e77911afd70491d5bd84e0746", "TableCell")],
    [P("IPA size", "TableCellBold"), P("19,616,129 bytes (18.71 MiB)", "TableCell")],
    [P("Distribution profile", "TableCellBold"), P("iOS Team Store Provisioning Profile: com.alihussainkhan.edunexfinal", "TableCell")],
    [P("Profile expiry", "TableCellBold"), P("19 Oct 2027", "TableCell")],
    [P("Build log", "TableCellBold"), P("tmp/build36/ios-archive.log", "TableCell")],
    [P("Export log", "TableCellBold"), P("tmp/build36/ios-export.log", "TableCell")],
]
artifacts = Table(artifact_data, colWidths=[39 * mm, 133 * mm], repeatRows=1)
artifacts.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
    ("GRID", (0, 0), (-1, -1), 0.5, LINE),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [artifacts, Spacer(1, 7 * mm)]

story += [P("Operational notes", "Section")]
note = Table([[P("DISK SPACE", "TableCellBold"), P(
    "The first archive attempt stopped when the volume reached zero free space. Only reproducible Xcode DerivedData directories for builds 31, 32, and the failed build 36 attempt were removed (about 3.7 GB). Existing release archives were preserved. The clean retry then archived and exported successfully.",
    "TableCell")]], colWidths=[31 * mm, doc.width - 31 * mm])
note.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
    ("TEXTCOLOR", (0, 0), (0, 0), AMBER),
    ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#EBCB82")),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))
story += [note, Spacer(1, 6 * mm)]
story += [P("Handoff", "Section")]
for item in [
    "The IPA is prepared for upload to App Store Connect; this task did not upload or submit it.",
    "The build-number edits remain as local working-tree changes and were not committed or pushed.",
    "Keep the IPA and archive together with this report for traceability.",
]:
    story.append(bullet(item))

story += [Spacer(1, 10 * mm), P("Prepared 28 Nov 2026, Asia/Kolkata", "Tiny")]

doc.build(story)
print(OUT)
