"""Build the one-file PDF: significance, path and data source.

Run from the project folder:  python scripts/make_pdf.py
Writes: docs/PharmaSignal_Data_Path.pdf
"""

import json
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import data  # noqa: E402

OUT = ROOT / "docs" / "PharmaSignal_Data_Path.pdf"
TOTALS = json.loads((ROOT / "data" / "processed" / "totals.json").read_text(encoding="utf-8"))

BLUE = colors.HexColor("#1f4e79")
LIGHT = colors.HexColor("#eef2f7")
GREY = colors.HexColor("#6b7280")
RED = colors.HexColor("#c0392b")

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold",
                    fontSize=17, textColor=BLUE, spaceBefore=10, spaceAfter=6)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold",
                    fontSize=12, textColor=BLUE, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("BODY", parent=styles["BodyText"], fontName="Helvetica",
                      fontSize=9.5, leading=13.5, alignment=TA_LEFT, spaceAfter=5)
SMALL = ParagraphStyle("SMALL", parent=BODY, fontSize=8, leading=11, textColor=GREY)
CELL = ParagraphStyle("CELL", parent=BODY, fontSize=8.2, leading=11, spaceAfter=0)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Helvetica-Bold")
BOX = ParagraphStyle("BOX", parent=CELL, fontSize=7.6, leading=9.6, alignment=1)


def p(text, style=BODY):
    return Paragraph(text, style)


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BLUE)
    canvas.rect(0, A4[1] - 14 * mm, A4[0], 14 * mm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(20 * mm, A4[1] - 9.5 * mm, "PharmaSignal  ·  significance, path and data source")
    canvas.setFillColor(GREY)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(20 * mm, 12 * mm, "MCA data science project  ·  research tool only")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(colors.HexColor("#d5dbe2"))
    canvas.line(20 * mm, 16 * mm, A4[0] - 20 * mm, 16 * mm)
    canvas.restoreState()


def flow_box(title, sub):
    return Table(
        [[p(f"<b>{title}</b>", BOX)], [p(sub, BOX)]],
        colWidths=[30 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.6, BLUE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ]),
    )


def flow_row(items):
    cells, widths = [], []
    for i, (title, sub) in enumerate(items):
        cells.append(flow_box(title, sub))
        widths.append(30 * mm)
        if i < len(items) - 1:
            cells.append(p("<b>→</b>", ParagraphStyle("arrow", parent=BOX, fontSize=12,
                                                      textColor=BLUE)))
            widths.append(6 * mm)
    t = Table([cells], colWidths=widths)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def facts_table(rows, widths=(46 * mm, 124 * mm)):
    data = [[p(k, CELLB), p(v, CELL)] for k, v in rows]
    t = Table(data, colWidths=list(widths))
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d5dbe2")),
        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def build():
    doc = BaseDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=22 * mm, bottomMargin=20 * mm,
        title="PharmaSignal — significance, path and data source",
        author="Danush Devanandan",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=header_footer)])

    n = TOTALS["n_total"]
    cls = TOTALS["class_total"]
    story = []

    # ---------------------------------------------------------------- title
    story += [
        p("Significance, path and data source", H1),
        p("PharmaSignal — adverse drug reaction signal detection for immune checkpoint "
          "inhibitors. MCA data science project by Danush Devanandan (MES25MCA2015).", BODY),
        p("This tool compares how often a medicine–event pair is <i>reported</i>. It does not "
          "prove that a medicine caused an event, does not give a risk per patient, and does "
          "not recommend treatment. A flag is an early warning for a reviewer.", SMALL),
        Spacer(1, 4),
    ]

    # ---------------------------------------------------------------- 1
    story += [
        p("1. Why this project matters", H2),
        p("A medicine is tested on a limited number of people for a limited time before it is "
          "sold. A rare or delayed harmful effect can appear only after many more people use "
          "it. Pharmacovigilance is the work of finding these effects after approval. The main "
          "source of clues is the spontaneous report: a doctor, a patient or a company reports "
          "a health problem that followed a medicine.", BODY),
        p("The FDA Adverse Event Reporting System (FAERS) holds millions of these reports. No "
          "person can read them all. A computer can count them and point to the pairs that are "
          "reported more often than expected. That is what this project does.", BODY),
        p("<b>Why immune checkpoint inhibitors.</b> These cancer drugs switch off the brakes of "
          "the immune system. The same mechanism that attacks the tumour can attack healthy "
          "organs. The eight events in this project — rash, colitis, pneumonitis, thyroid "
          "problems, liver injury, hypophysitis, adrenal insufficiency and new-onset diabetes — "
          "come from the drug mechanism, not from the cancer. Tumour growth, metastasis and "
          "death are not scored. This removes the largest source of false signals before the "
          "statistics run.", BODY),
        p("<b>What a reviewer gets.</b> For each pair: the four counts (a, b, c, d), the "
          "proportional reporting ratio (PRR), the reporting odds ratio (ROR), the 95% "
          "confidence interval, chi-square, a rank and a flag. The counts sit next to the score, "
          "so a small count is visible and not hidden.", BODY),
        Spacer(1, 2),
    ]

    # ---------------------------------------------------------------- 2
    story += [
        p("2. The path: from a report to a ranked signal", H2),
        flow_row([
            ("1  FAERS", "reports sent by doctors, patients and companies"),
            ("2  openFDA API", "counts for one exact search"),
            ("3  Saved answer", "one JSON file per query"),
        ]),
        Spacer(1, 3),
        flow_row([
            ("4  Tables", "totals, pairs, trends, profile"),
            ("5  Scores", "PRR, ROR, interval, chi-square"),
            ("6  Website", "3 pages: home, inputs, visualisation"),
        ]),
        Spacer(1, 6),
        p("<b>Step 1 — Reports.</b> FAERS stores each report as a case with a version, patient "
          "details, a list of medicines with a role (suspect or concomitant) and a list of "
          "reaction terms from MedDRA.", BODY),
        p("<b>Step 2 — Query.</b> The script sends one search per question to the openFDA drug "
          "event API. A search fixes the period, the medicine (generic name plus brand names, "
          "suspect role) and the event (a fixed list of MedDRA terms).", BODY),
        p("<b>Step 3 — Saved answer.</b> Each answer is written to "
          "<font face='Courier'>data/raw/openfda/</font> as a small JSON file with the search "
          "string, the count and the time of the call. This is the audit trail: anyone can "
          "rebuild the numbers.", BODY),
        p("<b>Step 4 — Tables.</b> The answers become four files: <font face='Courier'>totals.json</font> "
          "(the denominators), <font face='Courier'>pairs.csv</font> (the a count for each pair), "
          "<font face='Courier'>trends.csv</font> (reports per year) and "
          "<font face='Courier'>demographics.csv</font> (age, sex, seriousness).", BODY),
        p("<b>Step 5 — Scores.</b> For each pair the other three cells are built from the totals: "
          "b = reports with the medicine − a, c = reports with the event − a, "
          "d = all reports − a − b − c. Then PRR, ROR, the ROR 95% interval and chi-square are "
          "calculated, and the pair is flagged when a ≥ 5, PRR ≥ 2 and the lower interval bound "
          "is above 1. The check a + b + c + d = all reports proves the table is sound.", BODY),
        p("<b>Step 6 — Website.</b> A three-page site shows the scope, the inputs and the "
          "visualisation: number cards, the 2×2 table, the ranked list with CSV download, two "
          "PRR charts, the yearly trend and the reporting profile.", BODY),
    ]

    # ---------------------------------------------------------------- 3
    story += [
        p("3. Where the data comes from", H2),
        facts_table([
            ("System", "FDA Adverse Event Reporting System (FAERS), the public US database of "
                       "side-effect reports"),
            ("Access", "openFDA drug event API: https://api.fda.gov/drug/event.json"),
            ("Why the API", "The FDA quarterly zip files downloaded at about 30 KB/s (about 40 "
                            "minutes per quarter). The API serves the same reports in seconds."),
            ("Period", "receivedate 2015-01-01 to 2026-12-31"),
            ("Collected", TOTALS.get("collected", "n/a")),
            ("Queries saved", "261 JSON answers in data/raw/openfda/"),
            ("Eligible reports", f"{n:,} reports in the period"),
            ("Reports with a checkpoint inhibitor", f"{cls:,} (suspect role)"),
            ("Medicines", "ipilimumab, nivolumab, pembrolizumab, atezolizumab, durvalumab, "
                          "avelumab, cemiplimab — generic name plus brand names"),
            ("Events", "8 immune-related events, each a fixed list of MedDRA preferred terms"),
            ("Comparison group", "All other eligible reports in the same period"),
        ]),
        Spacer(1, 6),
        p("The four files the website reads:", BODY),
        facts_table([
            ("totals.json", f"All eligible reports ({n:,}), reports per medicine (7), reports "
                            f"per event (8), all seven medicines pooled ({cls:,})"),
            ("pairs.csv", "56 rows (7 medicines × 8 events): drug, event, a"),
            ("trends.csv", "96 rows (8 events × 12 years): event, year, count, all_reports"),
            ("demographics.csv", "72 rows (8 events × 9 slices): event, dimension, value, count"),
        ]),
        Spacer(1, 4),
        p("A saved answer looks like this:", BODY),
        p("<font face='Courier' size='7'>search: (patient.drug.openfda.generic_name:\"PEMBROLIZUMAB\" "
          "OR patient.drug.medicinalproduct:\"KEYTRUDA\") AND patient.drug.drugcharacterization:\"1\" "
          "AND (patient.reaction.reactionmeddrapt:\"ADRENAL INSUFFICIENCY\" OR …) AND "
          "receivedate:[20150101 TO 20261231]  →  total: 2,472</font>", SMALL),
    ]

    # ---------------------------------------------------------------- 4
    story += [
        p("4. What the numbers mean, and what they do not", H2),
        p("A high PRR means the event is <i>reported</i> more often for this medicine than for "
          "other medicines. It does not mean the medicine causes the event, and it does not give "
          "a risk per patient. Spontaneous reports have no denominator of treated people, many "
          "events are never reported, and news or label changes can raise counts.", BODY),
        p("Limits to state with the results:", BODY),
        p("1. Reports are not rates. 2. Under-reporting hides real signals. 3. Publicity can "
          "raise counts. 4. Cancer patients take many medicines at once. 5. The comparison group "
          "contains other cancer drugs, which weakens real signals. 6. Pooling the class hides "
          "differences between anti-CTLA-4 and anti-PD-1 drugs. 7. The thresholds are project "
          "choices. 8. The API applies the suspect filter to the whole report, not to one drug "
          "row.", BODY),
        Spacer(1, 4),
        KeepTogether([
            p("5. Rebuild and check", H2),
            p("From the project folder: <font face='Courier'>python -m src.collect</font> rebuilds "
              "the tables (cached answers make a second run free), "
              "<font face='Courier'>python -m streamlit run src/app.py</font> opens the website, and "
              "<font face='Courier'>pytest -q</font> checks the ratios, the zero cells, the flag "
              "rule and the ranking. The worked example from the guide (a=100, b=900, c=200, "
              "d=9,800) gives PRR 5.00 and ROR 5.44, as expected.", BODY),
        ]),
        Spacer(1, 8),
        p("6. What the tool found", H2),
        p("All seven medicines pooled, suspect role, 2015 to 2026. The flag rule is a ≥ 5, "
          "PRR ≥ 2 and the lower 95% ROR bound above 1.", BODY),
    ]

    scored = data.scored_pairs(TOTALS)
    cls_rows = scored[scored["drug"] == data.CLASS].sort_values("prr", ascending=False)
    head = [p("Event", CELLB), p("Reports (a)", CELLB), p("PRR", CELLB), p("ROR", CELLB),
            p("ROR 95% CI", CELLB), p("Flag", CELLB)]
    rows = [head]
    for r in cls_rows.itertuples(index=False):
        rows.append([
            p(r.event, CELL),
            p(f"{r.a:,}", CELL),
            p(f"{r.prr:.1f}", CELL),
            p(f"{r.ror:.1f}", CELL),
            p(f"{r.ci_low:.1f}–{r.ci_high:.1f}", CELL),
            p("review" if r.flag else "no", CELL),
        ])
    t = Table(rows, colWidths=[42 * mm, 24 * mm, 18 * mm, 18 * mm, 34 * mm, 22 * mm])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d5dbe2")),
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story += [
        t,
        Spacer(1, 6),
        p("Seven events are flagged, which matches the immune-related reactions on the drug "
          "labels. Rash is not flagged even though it is reported very often: rashes are common "
          "for almost all medicines, so the ratio is close to 1. The tool shows that result "
          "instead of hiding it.", BODY),
        p("Example pair: pembrolizumab with colitis gives a = 4,088, b = 103,755, c = 95,720 and "
          "d = 15,859,992. PRR = 6.32, ROR = 6.53 (95% CI 6.32–6.74). The four cells add up to "
          "the 16,063,555 eligible reports, so the table is sound.", BODY),
        Spacer(1, 4),
        p("Sources: openFDA drug event API and documentation; FDA FAERS quarterly data and data "
          "dictionary; WHO pharmacovigilance overview; Schreier et al. (2024), machine "
          "learning-based ADR detection.", SMALL),
    ]

    doc.build(story)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
