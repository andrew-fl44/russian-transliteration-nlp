from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "Russian_Transliteration_NLP_Mid_Exam_Final.docx"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def border(cell, color="DADCE0", size="6"):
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
        node.set(qn("w:sz"), size)
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)


def margins(cell, top=90, start=120, bottom=90, end=120):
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


def set_widths(table, widths):
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = Inches(width)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def make_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        shade(cell, "F2F4F7")
        border(cell)
        margins(cell)
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
            border(cells[i])
            margins(cells[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_widths(table, widths)
    return table


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p


def numbered(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)
    return p


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(section, attr, Inches(1))

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.10

styles["Title"].font.name = "Calibri"
styles["Title"].font.size = Pt(22)
styles["Title"].font.bold = True
styles["Title"].font.color.rgb = RGBColor.from_string("0B2545")

styles["Subtitle"].font.name = "Calibri"
styles["Subtitle"].font.size = Pt(12)
styles["Subtitle"].font.color.rgb = RGBColor.from_string("555555")

for name, size, color, before, after in [
    ("Heading 1", 16, "2E74B5", 16, 8),
    ("Heading 2", 13, "2E74B5", 12, 6),
    ("Heading 3", 12, "1F4D78", 8, 4),
]:
    st = styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(color)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)

p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Mid Exam NLP Project Proposal")
p = doc.add_paragraph(style="Subtitle")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Russian-to-English Transliteration with an Existing Benchmark Dataset")

doc.add_heading("1. MP Project Topic", level=1)
doc.add_paragraph(
    "Project topic: automatic Russian-to-English transliteration of names using a supervised character-level NLP model."
)
doc.add_paragraph(
    "The system will take a Russian Cyrillic name as input and produce a Latin-script English-style transliteration as output."
)

doc.add_heading("2. Name & Task", level=1)
make_table(
    doc,
    ["Student", "Task"],
    [
        ("[Your name]", "Dataset preparation, preprocessing, train/dev/test split verification, evaluation table."),
        ("[Groupmate name]", "Model implementation, training experiments, iuliia baseline, demo/presentation."),
    ],
    [2.0, 4.5],
)

doc.add_heading("3. Introduction of the Topic", level=1)
doc.add_paragraph(
    "Transliteration converts text from one writing system into another while preserving pronunciation as much as possible. "
    "In this project, the source script is Russian Cyrillic and the target script is Latin. For example, Александр can be "
    "represented as Aleksandr, and Москва can be represented as Moskva."
)
doc.add_paragraph(
    "This task is important in passports, visas, international forms, search engines, maps, delivery systems, and multilingual "
    "databases. It is an NLP task because the output is a sequence of characters, not a simple one-letter replacement: several "
    "Russian letters map to multi-character Latin sequences, and names can have more than one acceptable transliteration."
)

doc.add_heading("4. Selected Dataset", level=1)
doc.add_paragraph(
    "We will use the NEWS 2009 Machine Transliteration Shared Task English-Russian corpus, task ID EnRu. "
    "This is an existing benchmark corpus of paired names released for a shared task on machine transliteration. "
    "For our project direction, we will reverse the pairs: the Russian side becomes the input and the English side becomes the target."
)
make_table(
    doc,
    ["Dataset decision", "Concrete choice"],
    [
        ("Dataset name", "NEWS 2009 Machine Transliteration Shared Task corpus"),
        ("Language pair", "English-Russian EnRu, used in reverse direction as Russian-to-English"),
        ("Data type", "Paired proper names / named entities"),
        ("Official split size", "5,977 training pairs, 943 development pairs, 1,000 testing pairs"),
        ("Main use", "Supervised training and evaluation of Russian-to-English transliteration"),
    ],
    [2.1, 4.4],
)

doc.add_heading("Why this dataset", level=2)
bullet(doc, "It is an existing dataset, not a manually invented dataset.")
bullet(doc, "It was created for a machine transliteration shared task, so it matches the project topic directly.")
bullet(doc, "It already has train, development, and test splits, which makes the experiment clear and fair.")
bullet(doc, "It contains names, which are one of the most common real-world use cases for transliteration.")
bullet(doc, "The size is realistic for a student NLP project: large enough to train a model, but small enough to finish in one semester.")

doc.add_heading("Dataset Preview", level=2)
doc.add_paragraph(
    "The selected corpus is a paired-name dataset. The table below shows the exact format we will use after reversing the EnRu pairs."
)
make_table(
    doc,
    ["No.", "Russian input", "English target", "Type"],
    [
        ("1", "Александр", "Aleksandr", "Person name"),
        ("2", "Михаил", "Mikhail", "Person name"),
        ("3", "Юлия", "Yulia / Iuliia", "Person name; variant spellings possible"),
        ("4", "Владимир", "Vladimir", "Person name"),
        ("5", "Екатерина", "Ekaterina", "Person name"),
        ("6", "Николай", "Nikolai", "Person name"),
    ],
    [0.45, 1.8, 2.0, 2.25],
)

doc.add_heading("5. Selected Model / Algorithm", level=1)
doc.add_paragraph(
    "We will use a character-level encoder-decoder LSTM model with attention as the main model. "
    "The model receives a sequence of Cyrillic characters and generates a sequence of Latin characters."
)
numbered(doc, "Preprocess each name into character tokens.")
numbered(doc, "Add start-of-sequence and end-of-sequence tokens.")
numbered(doc, "Encode the Russian character sequence with an LSTM encoder.")
numbered(doc, "Decode the English transliteration character by character with attention.")
numbered(doc, "Train using cross-entropy loss and evaluate on the official development and test splits.")

doc.add_heading("Why this model", level=2)
bullet(doc, "Transliteration is a sequence-to-sequence task, so encoder-decoder modeling fits the problem directly.")
bullet(doc, "Character-level modeling is better than word-level modeling because the system can handle unseen names.")
bullet(doc, "Attention helps the decoder align Cyrillic characters or character groups with Latin output characters.")
bullet(doc, "An LSTM with attention is strong enough for the dataset size and easier to train than a large Transformer.")
bullet(doc, "The model is explainable for a midterm presentation because we can show input characters, output characters, and alignment examples.")

doc.add_heading("6. Baseline Model", level=1)
doc.add_paragraph(
    "We will use iuliia as the rule-based baseline. iuliia is not the main trainable model and not the dataset. "
    "It is a library of Russian transliteration schemas, including official standards such as ICAO Doc 9303, GOST, ISO 9, "
    "BGN/PCGN, Wikipedia, Yandex Maps, and others."
)
doc.add_paragraph(
    "The baseline will produce transliterations without training. We will compare the neural model against iuliia using the same test names."
)

doc.add_heading("7. Evaluation Plan", level=1)
bullet(doc, "Exact-match accuracy: percentage of names where the predicted transliteration exactly matches the reference.")
bullet(doc, "Character error rate: edit distance between prediction and reference divided by reference length.")
bullet(doc, "Qualitative examples: show correct predictions, near-correct predictions, and common mistakes.")
bullet(doc, "Baseline comparison: neural LSTM-attention model vs. iuliia rule-based transliteration.")

doc.add_heading("8. Final Project Output", level=1)
bullet(doc, "Cleaned reversed NEWS 2009 EnRu dataset for Russian-to-English transliteration.")
bullet(doc, "Trained character-level LSTM-attention model.")
bullet(doc, "iuliia rule-based baseline.")
bullet(doc, "Evaluation table with accuracy and character error rate.")
bullet(doc, "Simple demo: user enters a Russian name and receives the predicted English transliteration.")

doc.add_heading("9. Sources", level=1)
bullet(doc, "NEWS 2009 shared task report: https://aclanthology.org/W09-3501/")
bullet(doc, "NEWS 2009 PDF with EnRu dataset size table: https://aclanthology.org/W09-3501.pdf")
bullet(doc, "iuliia GitHub repository: https://github.com/nalgeon/iuliia")
bullet(doc, "iuliia documentation: https://iuliia.ru/")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.add_run("Mid Exam NLP Project Proposal - Russian-to-English Transliteration").font.size = Pt(9)

doc.save(OUT)
print(OUT)
