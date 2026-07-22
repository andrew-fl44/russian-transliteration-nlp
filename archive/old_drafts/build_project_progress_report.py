import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "Russian_Transliteration_Project_Progress_Report.docx"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def border(cell, color="D8DEE9"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "6")
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)


def margins(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in {"top": 95, "start": 130, "bottom": 95, "end": 130}.items():
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def widths(table, vals):
    table.autofit = False
    for row in table.rows:
        for i, val in enumerate(vals):
            cell = row.cells[i]
            cell.width = Inches(val)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(val * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def table(doc, headers, rows, col_widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = h
        shade(c, "EDF2F7")
        border(c)
        margins(c)
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            border(cells[i])
            margins(cells[i])
    widths(t, col_widths)
    return t


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)


summary = json.loads(Path("reports/eda_summary.json").read_text(encoding="utf-8"))
baseline = json.loads(Path("reports/iuliia_baseline_summary.json").read_text(encoding="utf-8"))
best = sorted(baseline, key=lambda x: (x["character_error_rate"], -x["exact_match_accuracy"]))[0]

doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.85)
section.bottom_margin = Inches(0.85)
section.left_margin = Inches(0.9)
section.right_margin = Inches(0.9)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.12

for name, size, color, before, after in [
    ("Title", 22, "1F3A5F", 0, 8),
    ("Subtitle", 12, "555555", 0, 14),
    ("Heading 1", 16, "1F3A5F", 14, 7),
    ("Heading 2", 13, "2E5E7E", 10, 5),
]:
    st = styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor.from_string(color)
    if name != "Subtitle":
        st.font.bold = True
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)

p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Russian-to-English Transliteration")
p = doc.add_paragraph(style="Subtitle")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Project Progress: Data Loading, Pre-processing, EDA, and Baseline")

doc.add_heading("Students", level=1)
table(doc, ["Student 1", "Student 2"], [("[Your name]", "[Groupmate name]")], [3.25, 3.25])

doc.add_heading("1. What We Completed", level=1)
bullet(doc, "Downloaded the real Kaikki.org Russian dictionary JSONL dataset.")
bullet(doc, "Parsed 441,629 raw Russian dictionary entries.")
bullet(doc, "Extracted Russian-to-Latin transliteration pairs from lemma and word-form romanization fields.")
bullet(doc, "Cleaned the text and converted scientific romanization to English-style transliteration.")
bullet(doc, "Created train, validation, and test CSV files.")
bullet(doc, "Ran EDA and produced charts.")
bullet(doc, "Ran a first rule-based baseline using iuliia.")

doc.add_heading("2. Dataset Result", level=1)
table(
    doc,
    ["Item", "Result"],
    [
        ("Raw entries read", f"{summary['raw_entries_read']:,}"),
        ("Valid pairs after cleaning", f"{summary['valid_pairs']:,}"),
        ("Train pairs", f"{summary['train_pairs']:,}"),
        ("Validation pairs", f"{summary['validation_pairs']:,}"),
        ("Test pairs", f"{summary['test_pairs']:,}"),
        ("Input length mean", summary["input_length"]["mean"]),
        ("Target length mean", summary["target_length"]["mean"]),
    ],
    [2.4, 4.1],
)

doc.add_heading("3. Pre-processing Done", level=1)
bullet(doc, "Kept only Cyrillic Russian inputs.")
bullet(doc, "Kept only rows with a Latin romanized target.")
bullet(doc, "Removed duplicate Russian-Latin pairs.")
bullet(doc, "Lowercased all text.")
bullet(doc, "Removed Russian stress marks.")
bullet(doc, "Converted scientific romanization to English-style output: š to sh, ž to zh, č to ch, x to kh, j to y.")
bullet(doc, "Removed invalid symbols from targets.")
bullet(doc, "Added input length, target length, POS, source, and form tag columns.")

doc.add_heading("4. EDA Findings", level=1)
table(
    doc,
    ["Question", "Finding"],
    [
        ("Is the dataset only names?", "No. Most pairs are verbs, nouns, and adjectives. Names are only one category."),
        ("Largest POS groups", ", ".join(f"{pos}: {count:,}" for pos, count in summary["top_pos_in_pairs"][:5])),
        ("Input length", str(summary["input_length"])),
        ("Target length", str(summary["target_length"])),
        ("Common Russian letters", ", ".join(f"{ch}" for ch, _ in summary["top_russian_chars"][:10])),
        ("Common Latin letters", ", ".join(f"{ch}" for ch, _ in summary["top_latin_chars"][:10])),
    ],
    [2.1, 4.4],
)

for title, image in [
    ("Length Distribution", "figures/length_distribution.png"),
    ("Part-of-Speech Distribution", "figures/pos_distribution.png"),
]:
    doc.add_heading(title, level=2)
    doc.add_picture(image, width=Inches(6.2))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading("5. Baseline Result", level=1)
doc.add_paragraph(
    "We used iuliia as the first rule-based baseline. We tested three schemas on the first 5,000 rows from the test set."
)
table(
    doc,
    ["Schema", "Exact match accuracy", "Character error rate"],
    [
        (r["schema"], r["exact_match_accuracy"], r["character_error_rate"])
        for r in baseline
    ],
    [2.2, 2.1, 2.2],
)
doc.add_paragraph(
    f"The best first baseline is {best['schema']} with exact match accuracy {best['exact_match_accuracy']} "
    f"and character error rate {best['character_error_rate']}."
)

doc.add_heading("6. Model Selection", level=1)
doc.add_paragraph(
    "The main model will still be a character-level Transformer sequence-to-sequence model. "
    "This is the correct next step because the dataset is now prepared as input character sequences and target character sequences."
)
bullet(doc, "Input: Russian character sequence.")
bullet(doc, "Output: Latin transliteration character sequence.")
bullet(doc, "Baseline: iuliia rule-based transliteration.")
bullet(doc, "Main metrics: exact match accuracy and character error rate.")

doc.add_heading("7. Next Steps", level=1)
bullet(doc, "Manually review a larger random sample to remove noisy rows if needed.")
bullet(doc, "Build character vocabularies for Russian input and Latin target.")
bullet(doc, "Train a small Transformer on the training set.")
bullet(doc, "Evaluate on validation and test sets.")
bullet(doc, "Compare the trained model with the iuliia baseline.")

doc.add_heading("Output Files", level=1)
bullet(doc, "data/raw/kaikki-russian.jsonl.gz")
bullet(doc, "data/processed/transliteration_pairs.csv")
bullet(doc, "data/processed/train.csv, validation.csv, test.csv")
bullet(doc, "reports/eda_report.md and reports/eda_summary.json")
bullet(doc, "figures/length_distribution.png and figures/pos_distribution.png")
bullet(doc, "reports/iuliia_baseline_summary.json")

doc.add_heading("Sources", level=1)
bullet(doc, "Kaikki.org Russian dictionary: https://kaikki.org/dictionary/Russian/index.html")
bullet(doc, "Kaikki.org raw data page: https://kaikki.org/dictionary/rawdata.html")
bullet(doc, "iuliia GitHub repository: https://github.com/nalgeon/iuliia")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run("Russian-to-English Transliteration NLP Project")
run.font.size = Pt(9)
run.font.color.rgb = RGBColor.from_string("666666")

doc.save(OUT)
print(OUT)
