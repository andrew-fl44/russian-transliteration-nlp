from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "Russian_Transliteration_NLP_Mid_Exam.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_border(cell, color="DADCE0", size="6"):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:{}".format(edge)
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_width(table, widths):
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


def style_run(run, bold=False, italic=False, color=None, size=None):
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    if size:
        run.font.size = Pt(size)


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)
    return p


def add_kv_table(doc, rows):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr = table.rows[0].cells
    hdr[0].text = "Field"
    hdr[1].text = "Content"
    for cell in hdr:
        set_cell_shading(cell, "F2F4F7")
        set_cell_border(cell)
        set_cell_margins(cell)
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    for left, right in rows:
        cells = table.add_row().cells
        cells[0].text = left
        cells[1].text = right
        for c in cells:
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_border(c)
            set_cell_margins(c)
    set_table_width(table, [1.75, 4.75])
    return table


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.right_margin = Inches(1)
section.header_distance = Inches(0.492)
section.footer_distance = Inches(0.492)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.10

title = styles["Title"]
title.font.name = "Calibri"
title.font.size = Pt(22)
title.font.bold = True
title.font.color.rgb = RGBColor.from_string("0B2545")
title.paragraph_format.space_after = Pt(10)

subtitle = styles["Subtitle"]
subtitle.font.name = "Calibri"
subtitle.font.size = Pt(12)
subtitle.font.color.rgb = RGBColor.from_string("555555")
subtitle.paragraph_format.space_after = Pt(14)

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

for name in ["List Bullet", "List Number"]:
    st = styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    st.paragraph_format.space_after = Pt(8)
    st.paragraph_format.line_spacing = 1.167

p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Mid Exam NLP Project Proposal")

p = doc.add_paragraph(style="Subtitle")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Russian-to-English Transliteration")

doc.add_heading("1. MP Project Topic", level=1)
p = doc.add_paragraph()
p.add_run("Project topic: ").bold = True
p.add_run("Automatic Russian-to-English Transliteration using a character-level NLP model.")
p = doc.add_paragraph()
p.add_run("Goal: ").bold = True
p.add_run(
    "Build a model that converts Russian Cyrillic words, names, and place names into Latin-script English-style transliteration."
)

doc.add_heading("2. Name & Task", level=1)
add_kv_table(
    doc,
    [
        ("Student 1", "[Your name]"),
        ("Student 2", "[Groupmate name]"),
        ("Task / Role 1", "Dataset collection, preprocessing, train/validation/test split, and evaluation table."),
        ("Task / Role 2", "Model implementation, training experiments, baseline comparison, and presentation/demo."),
    ],
)

doc.add_heading("3. Introduction of the Topic", level=1)
doc.add_paragraph(
    "Transliteration is the process of representing text from one writing system in another writing system. "
    "In this project, the input is Russian Cyrillic and the output is Latin-script transliteration, for example "
    "“Москва” → “Moskva” or “Юлия” → “Iuliia”. This is different from translation: the meaning is not changed; "
    "only the writing system is converted."
)
doc.add_paragraph(
    "The topic is relevant because transliteration is used in passports, visas, international documents, maps, "
    "search systems, delivery forms, and multilingual databases. Russian transliteration is also interesting for NLP "
    "because one Cyrillic character can correspond to multiple Latin characters, and the output may depend on context "
    "or an official standard."
)

doc.add_heading("4. Selected Model / Algorithm", level=1)
doc.add_paragraph(
    "Recommended main model: a character-level sequence-to-sequence model with attention, implemented either as "
    "an encoder-decoder LSTM/GRU or as a small Transformer. The model treats transliteration as a sequence mapping task: "
    "the input sequence is Cyrillic characters and the output sequence is Latin characters."
)
add_number(doc, "Tokenize every Russian word into characters, including a start token and an end token.")
add_number(doc, "Encode the Cyrillic input characters into hidden representations.")
add_number(doc, "Decode the Latin output one character at a time.")
add_number(doc, "Use attention so the decoder can focus on the most relevant input character or character group.")
add_number(doc, "Evaluate with exact-match accuracy and character error rate.")

doc.add_paragraph(
    "Baseline algorithm: the iuliia transliteration rules library. It supports many official Russian transliteration "
    "schemas and is useful as a rule-based benchmark, but it is not itself a trainable NLP model. For the final project, "
    "we should compare the neural model against iuliia rather than use iuliia as the only solution."
)

doc.add_heading("Why this choice is better", level=2)
add_bullet(doc, "It fits the NLP course because the model learns character-level sequence transformation.")
add_bullet(doc, "It is realistic for a student project: the input and output sequences are short, so training is manageable.")
add_bullet(doc, "It allows a clear experiment: neural model vs. rule-based transliteration baseline.")
add_bullet(doc, "The result can be demonstrated easily with names, cities, and short words.")

doc.add_heading("5. Dataset Overview", level=1)
doc.add_paragraph(
    "Dataset plan: create a paired transliteration dataset with two columns: Russian Cyrillic input and Latin "
    "transliteration target. The dataset will focus on names, surnames, and geographic names because these are common "
    "real-world transliteration cases."
)
add_bullet(doc, "Input column: Russian Cyrillic word or phrase.")
add_bullet(doc, "Target column: Latin transliteration according to one selected standard, preferably ICAO Doc 9303 / passport-style transliteration.")
add_bullet(doc, "Initial size target: 5,000–20,000 pairs for the first full experiment.")
add_bullet(doc, "Split: 80% training, 10% validation, 10% testing.")
add_bullet(doc, "Cleaning: lowercase/uppercase normalization, removal of duplicates, consistent handling of ё/е and spaces/hyphens.")

doc.add_paragraph(
    "For the mid exam, the dataset can be presented as a planned custom dataset. For the final project, we can collect "
    "Russian names and places from open sources and generate/verify targets using a fixed transliteration standard. "
    "The iuliia schemas can help generate consistent labels and provide a strong baseline."
)

doc.add_heading("Dataset Preview", level=2)
table = doc.add_table(rows=1, cols=4)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False
headers = ["No.", "Russian input", "Target transliteration", "Comment"]
for i, h in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = h
    set_cell_shading(cell, "F2F4F7")
    set_cell_border(cell)
    set_cell_margins(cell)
    for p in cell.paragraphs:
        for r in p.runs:
            r.bold = True

preview_rows = [
    ("1", "Москва", "Moskva", "City name"),
    ("2", "Санкт-Петербург", "Sankt-Peterburg", "Hyphenated place name"),
    ("3", "Юлия", "Iuliia", "First name"),
    ("4", "Алексей", "Aleksei", "First name"),
    ("5", "Чайковский", "Chaikovskii", "Surname"),
    ("6", "Нижний Новгород", "Nizhnii Novgorod", "Multi-word place name"),
    ("7", "Екатеринбург", "Ekaterinburg", "City name"),
    ("8", "Жуков", "Zhukov", "Surname"),
]
for row in preview_rows:
    cells = table.add_row().cells
    for i, value in enumerate(row):
        cells[i].text = value
        set_cell_border(cells[i])
        set_cell_margins(cells[i])
        cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
set_table_width(table, [0.45, 1.65, 2.05, 2.35])

doc.add_heading("6. Expected Output", level=1)
doc.add_paragraph("By the final submission, the project should include:")
add_bullet(doc, "A cleaned transliteration dataset with train/validation/test split.")
add_bullet(doc, "A trained character-level model.")
add_bullet(doc, "A rule-based iuliia baseline.")
add_bullet(doc, "Evaluation results using exact-match accuracy and character error rate.")
add_bullet(doc, "A short demo where the user enters Russian text and receives Latin transliteration.")

doc.add_heading("7. Sources", level=1)
sources = [
    "Iuliia GitHub repository: https://github.com/nalgeon/iuliia",
    "Iuliia documentation/site: https://iuliia.ru/",
    "Li et al. (2009), Report of NEWS 2009 Machine Transliteration Shared Task: https://aclanthology.org/W09-3501/",
]
for s in sources:
    add_bullet(doc, s)

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.add_run("Mid Exam NLP Project Proposal - Russian-to-English Transliteration").font.size = Pt(9)

doc.save(OUT)
print(OUT)
