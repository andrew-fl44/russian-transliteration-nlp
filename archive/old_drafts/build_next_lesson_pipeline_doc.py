from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


OUT = "Russian_Transliteration_Pipeline_Next_Lesson.docx"
DIAGRAM = "transliteration_pipeline_flow.png"


def font(size, bold=False):
    paths = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Supplemental/DejaVu Sans Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/DejaVu Sans.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap_text(draw, text, max_width, fnt):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def make_flow_diagram():
    img = Image.new("RGB", (1800, 1120), "white")
    draw = ImageDraw.Draw(img)
    title_font = font(46, True)
    box_font = font(25, True)
    small_font = font(22)
    arrow_color = "#52616B"
    box_fill = "#EEF5F9"
    box_outline = "#2E5E7E"
    accent_fill = "#F7F3E8"
    accent_outline = "#8A6D2F"

    draw.text((90, 55), "Russian-to-English Transliteration Pipeline", fill="#1F3A5F", font=title_font)

    boxes = [
        (90, 170, 400, 300, "1. Dataset", "Kaikki Russian dictionary"),
        (520, 170, 830, 300, "2. Extract pairs", "Cyrillic word + Latin form"),
        (950, 170, 1260, 300, "3. Pre-process", "Clean, normalize, tokenize"),
        (1380, 170, 1690, 300, "4. Split data", "Train / validation / test"),
        (90, 520, 400, 650, "5. EDA", "Lengths, letters, POS, missing data"),
        (520, 520, 830, 650, "6. Baseline", "iuliia rule-based output"),
        (950, 520, 1260, 650, "7. Train model", "Character-level Transformer"),
        (1380, 520, 1690, 650, "8. Evaluate", "Accuracy + CER + examples"),
        (735, 850, 1055, 980, "9. Demo", "User enters Russian word; model returns Latin output"),
    ]

    for x1, y1, x2, y2, title, desc in boxes:
        fill = accent_fill if title.startswith(("5.", "6.", "8.", "9.")) else box_fill
        outline = accent_outline if fill == accent_fill else box_outline
        draw.rounded_rectangle((x1, y1, x2, y2), radius=22, fill=fill, outline=outline, width=4)
        draw.text((x1 + 24, y1 + 22), title, fill="#13293D", font=box_font)
        for i, line in enumerate(wrap_text(draw, desc, x2 - x1 - 48, small_font)):
            draw.text((x1 + 24, y1 + 66 + i * 28), line, fill="#263238", font=small_font)

    def arrow(start, end):
        draw.line((start, end), fill=arrow_color, width=6)
        ex, ey = end
        sx, sy = start
        if ex > sx:
            points = [(ex, ey), (ex - 18, ey - 12), (ex - 18, ey + 12)]
        elif ex < sx:
            points = [(ex, ey), (ex + 18, ey - 12), (ex + 18, ey + 12)]
        elif ey > sy:
            points = [(ex, ey), (ex - 12, ey - 18), (ex + 12, ey - 18)]
        else:
            points = [(ex, ey), (ex - 12, ey + 18), (ex + 12, ey + 18)]
        draw.polygon(points, fill=arrow_color)

    arrow((400, 235), (520, 235))
    arrow((830, 235), (950, 235))
    arrow((1260, 235), (1380, 235))
    arrow((1535, 300), (1535, 520))
    arrow((1380, 585), (1260, 585))
    arrow((950, 585), (830, 585))
    arrow((520, 585), (400, 585))
    arrow((245, 650), (735, 915))
    arrow((675, 650), (830, 850))
    arrow((1105, 650), (950, 850))
    arrow((1535, 650), (1055, 915))

    img.save(DIAGRAM, quality=95)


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


def margins(cell, top=95, start=130, bottom=95, end=130):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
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
            cells[i].text = val
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            border(cells[i])
            margins(cells[i])
    widths(t, col_widths)
    return t


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)


def numbered(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)


make_flow_diagram()

doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.8)
section.bottom_margin = Inches(0.8)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)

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
    ("Heading 3", 12, "2E5E7E", 8, 4),
]:
    st = styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor.from_string(color)
    if name != "Subtitle":
        st.font.bold = True
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)

for name in ("List Bullet", "List Number"):
    st = styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.line_spacing = 1.12

p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Russian-to-English Transliteration")
p = doc.add_paragraph(style="Subtitle")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Project Pipeline, Diagram Analysis, and Model Selection")

doc.add_heading("Students", level=1)
table(doc, ["Student 1", "Student 2"], [("[Your name]", "[Groupmate name]")], [3.3, 3.3])

doc.add_heading("1. Project Pipeline", level=1)
doc.add_paragraph(
    "The project builds a system that changes Russian Cyrillic words into Latin transliteration. "
    "The pipeline starts with an existing Russian dictionary dataset and ends with a trained model and a simple demo."
)
numbered(doc, "Download the Kaikki.org Russian Wiktionary / Wiktextract data.")
numbered(doc, "Extract Russian words and their available Latin romanized forms.")
numbered(doc, "Clean and normalize the pairs.")
numbered(doc, "Tokenize every word into characters.")
numbered(doc, "Split the data into training, validation, and test sets.")
numbered(doc, "Do EDA to understand the data before training.")
numbered(doc, "Train a character-level Transformer model.")
numbered(doc, "Compare the model with the iuliia rule-based baseline.")
numbered(doc, "Evaluate the results and build a small demo.")

doc.add_heading("Flow Diagram", level=2)
doc.add_picture(DIAGRAM, width=Inches(6.8))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading("2. Diagram Analysis", level=1)
table(
    doc,
    ["Step", "What happens", "Why it matters"],
    [
        ("Dataset", "Use Kaikki.org Russian dictionary data.", "It is existing, public, and contains many normal words, not only names."),
        ("Extract pairs", "Take Russian Cyrillic words and Latin romanized forms.", "The model needs input-output pairs for supervised learning."),
        ("Pre-process", "Clean text, normalize spelling, remove invalid rows, and tokenize characters.", "Bad rows can confuse the model and reduce accuracy."),
        ("Split data", "Create train, validation, and test sets.", "We need fair evaluation on unseen words."),
        ("EDA", "Analyze word length, character frequency, part of speech, and missing values.", "EDA shows if the dataset is balanced and usable."),
        ("Baseline", "Run iuliia on the same test words.", "A baseline shows whether the neural model is actually useful."),
        ("Train model", "Train a character-level Transformer.", "The model learns character patterns like sh, zh, ch, ya, yu."),
        ("Evaluate", "Use exact match accuracy, character error rate, and examples.", "These metrics show both full-word quality and character-level mistakes."),
        ("Demo", "Input a Russian word and output Latin transliteration.", "This makes the project easy to present."),
    ],
    [1.15, 2.7, 2.75],
)

doc.add_heading("3. Pre-processing Planning", level=1)
doc.add_paragraph(
    "Pre-processing is important because the raw dictionary data is rich, but not every row is ready for model training."
)
bullet(doc, "Keep rows where the Russian word is written in Cyrillic.")
bullet(doc, "Keep rows that have a Latin romanized form.")
bullet(doc, "Remove duplicate input-output pairs.")
bullet(doc, "Convert text to lowercase for the first model version.")
bullet(doc, "Keep important Russian letters such as ё, because they can change transliteration.")
bullet(doc, "Remove stress marks and extra pronunciation symbols from the Latin target.")
bullet(doc, "Decide how to handle spaces and hyphens; for the first model, keep them as normal characters.")
bullet(doc, "Create character vocabularies for Russian input and Latin output.")
bullet(doc, "Add start and end tokens for the output sequence.")
bullet(doc, "Use padding and masks so words with different lengths can be trained in batches.")

doc.add_heading("4. EDA Plan", level=1)
doc.add_paragraph(
    "EDA means exploratory data analysis. We will use it before training to understand the dataset and find possible problems."
)
table(
    doc,
    ["EDA question", "What we will check", "Expected result"],
    [
        ("How large is the data?", "Count all valid Russian-Latin pairs.", "Enough data for training and testing."),
        ("Are there duplicates?", "Count repeated words and repeated pairs.", "Duplicates should be removed before split."),
        ("How long are the words?", "Plot input and target length distribution.", "Most words should be short or medium length."),
        ("Which letters are common?", "Count Russian and Latin character frequency.", "Common letters should dominate, rare symbols should be reviewed."),
        ("Are all parts of speech present?", "Count nouns, verbs, adjectives, adverbs, phrases, and proper names.", "The data should not be only names."),
        ("Are targets clean?", "Check accents, special symbols, empty targets, and mixed scripts.", "Invalid or noisy rows should be removed or normalized."),
        ("Is the split fair?", "Compare length and character distribution in train/validation/test.", "The test set should look similar to training data."),
    ],
    [1.65, 2.65, 2.3],
)

doc.add_heading("5. Model Selection", level=1)
doc.add_paragraph(
    "The selected model is a small character-level Transformer sequence-to-sequence model. "
    "It reads Russian characters and predicts Latin characters."
)
table(
    doc,
    ["Option", "Strength", "Weakness", "Decision"],
    [
        ("Rule-based iuliia", "Fast and stable.", "Does not learn from data.", "Use as baseline."),
        ("Character LSTM", "Simple and good for sequence tasks.", "Can be slower and less flexible than Transformer.", "Good backup option."),
        ("Character Transformer", "Learns character patterns well and trains efficiently on batches.", "Needs careful tuning.", "Main model."),
    ],
    [1.35, 1.85, 1.85, 1.45],
)

doc.add_heading("Why the Transformer is selected", level=2)
bullet(doc, "Transliteration is a sequence-to-sequence task, and Transformer models are designed for sequence conversion.")
bullet(doc, "Character-level input helps the model work with new words that are not in the training set.")
bullet(doc, "The model can learn multi-character outputs like ш -> sh, ж -> zh, ч -> ch, ю -> yu, and я -> ya.")
bullet(doc, "The dataset is large enough for a small Transformer.")
bullet(doc, "The model can be compared clearly with iuliia using the same test set.")

doc.add_heading("Evaluation Metrics", level=2)
bullet(doc, "Exact match accuracy: the full predicted word is exactly the same as the target.")
bullet(doc, "Character error rate: the number of edits needed to fix the prediction.")
bullet(doc, "Example analysis: show correct outputs, close outputs, and common mistakes.")

doc.add_heading("Sources", level=1)
bullet(doc, "Kaikki.org Russian dictionary: https://kaikki.org/dictionary/Russian/index.html")
bullet(doc, "Kaikki.org raw Wiktextract data: https://kaikki.org/dictionary/rawdata.html")
bullet(doc, "iuliia GitHub repository: https://github.com/nalgeon/iuliia")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run("Russian-to-English Transliteration NLP Project")
run.font.size = Pt(9)
run.font.color.rgb = RGBColor.from_string("666666")

doc.save(OUT)
print(OUT)
