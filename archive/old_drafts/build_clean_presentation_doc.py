from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "Russian_English_Transliteration_Project_Clean.docx"


def set_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_border(cell, color="D8DEE9", size="6"):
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


def set_margins(cell, top=100, start=140, bottom=100, end=140):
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
        for i, width in enumerate(widths):
            cell = row.cells[i]
            cell.width = Inches(width)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        set_shading(cell, "EDF2F7")
        set_border(cell)
        set_margins(cell)
        for p in cell.paragraphs:
            for run in p.runs:
                run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_border(cells[i])
            set_margins(cells[i])
    set_widths(table, widths)
    return table


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)


def step(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.right_margin = Inches(1)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(7)
normal.paragraph_format.line_spacing = 1.12

title = styles["Title"]
title.font.name = "Calibri"
title.font.size = Pt(22)
title.font.bold = True
title.font.color.rgb = RGBColor.from_string("1F3A5F")
title.paragraph_format.space_after = Pt(8)

subtitle = styles["Subtitle"]
subtitle.font.name = "Calibri"
subtitle.font.size = Pt(12)
subtitle.font.color.rgb = RGBColor.from_string("555555")
subtitle.paragraph_format.space_after = Pt(16)

for name, size, color, before, after in [
    ("Heading 1", 16, "1F3A5F", 16, 8),
    ("Heading 2", 13, "2E5E7E", 12, 6),
    ("Heading 3", 12, "2E5E7E", 8, 4),
]:
    style = styles[name]
    style.font.name = "Calibri"
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = RGBColor.from_string(color)
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)

for name in ("List Bullet", "List Number"):
    style = styles[name]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(5)
    style.paragraph_format.line_spacing = 1.12

p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Russian-to-English Transliteration")
p = doc.add_paragraph(style="Subtitle")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("NLP Project")

doc.add_heading("Students", level=1)
add_table(
    doc,
    ["Student 1", "Student 2"],
    [("[Your name]", "[Groupmate name]")],
    [3.25, 3.25],
)

doc.add_heading("1. MP Project Topic", level=1)
doc.add_paragraph(
    "Our project topic is Russian-to-English transliteration. The system will take Russian text written in Cyrillic "
    "and convert it into Latin letters. The output is not a translation. It keeps the same word, but writes it with "
    "English/Latin characters."
)
doc.add_paragraph(
    "Example: книга becomes kniga, школа becomes shkola, and Москва becomes Moskva."
)

doc.add_heading("2. Introduction of the Topic", level=1)
doc.add_paragraph(
    "Transliteration is useful when people need to read or write Russian words without the Cyrillic alphabet. "
    "It is used in search systems, maps, language learning tools, online forms, passports, documents, and multilingual databases."
)
doc.add_paragraph(
    "This is an NLP task because the model works with a sequence of characters. One Russian character can become one Latin "
    "character, several Latin characters, or sometimes no character. For example, ш often becomes sh, ж becomes zh, and ь is "
    "usually removed or marked depending on the transliteration system."
)

doc.add_heading("3. Dataset Overview", level=1)
doc.add_paragraph(
    "We will use the Kaikki.org Russian machine-readable dictionary, which is extracted from Wiktionary with Wiktextract. "
    "This is an existing public dataset. It is better for our project than a name-only dataset because it contains many types "
    "of Russian words, not only personal names."
)
doc.add_paragraph(
    "The dataset page lists 426,477 Russian word forms. It also includes many parts of speech, for example nouns, verbs, "
    "adjectives, adverbs, phrases, and proper names. This gives the model a wider vocabulary and makes the project more useful."
)

add_table(
    doc,
    ["Dataset point", "Our choice"],
    [
        ("Dataset name", "Kaikki.org Russian machine-readable dictionary"),
        ("Source", "Russian entries extracted from Wiktionary using Wiktextract"),
        ("Size on website", "426,477 Russian word forms"),
        ("Data type", "Russian words, word forms, phrases, and some proper names"),
        ("Input for model", "Russian Cyrillic word"),
        ("Target for model", "Romanized / Latin transliteration from the dictionary data"),
        ("Why suitable", "It is existing, large, public, and not limited to names"),
    ],
    [2.05, 4.45],
)

doc.add_heading("Why This Dataset", level=2)
bullet(doc, "It is an existing dataset, so we are not creating the dataset from zero.")
bullet(doc, "It contains normal Russian words, not only names.")
bullet(doc, "It is large enough for training and testing an NLP model.")
bullet(doc, "It has different word types, so the model can learn more useful character patterns.")
bullet(doc, "It is machine-readable, so we can prepare the data with Python.")

doc.add_heading("Dataset Preview", level=2)
doc.add_paragraph(
    "The final training table will have two main columns: Russian input and Latin output. The examples below show the format."
)
add_table(
    doc,
    ["No.", "Russian input", "Latin output", "Word type"],
    [
        ("1", "книга", "kniga", "noun"),
        ("2", "школа", "shkola", "noun"),
        ("3", "работать", "rabotat", "verb"),
        ("4", "хороший", "khoroshii", "adjective"),
        ("5", "быстро", "bystro", "adverb"),
        ("6", "спасибо", "spasibo", "interjection"),
        ("7", "Москва", "Moskva", "proper name"),
        ("8", "русский язык", "russkii yazyk", "phrase"),
    ],
    [0.45, 1.75, 1.75, 2.55],
)

doc.add_heading("4. Model / Algorithm", level=1)
doc.add_paragraph(
    "We will use a character-level Transformer sequence-to-sequence model. The model reads the Russian word as a sequence "
    "of characters and predicts the Latin transliteration as another sequence of characters."
)
doc.add_paragraph(
    "We choose a character-level model because transliteration depends on letters, not on full word meaning. This also helps "
    "the model work with words that it has not seen before."
)

doc.add_heading("How the Model Works", level=2)
step(doc, "Split the Russian word into characters.")
step(doc, "Add special start and end tokens.")
step(doc, "Encode the Russian character sequence with a Transformer encoder.")
step(doc, "Generate the Latin characters with a Transformer decoder.")
step(doc, "Train the model on pairs from the dataset.")
step(doc, "Test the model on words that were not used during training.")

doc.add_heading("Why This Model", level=2)
bullet(doc, "It matches the task because transliteration is sequence-to-sequence conversion.")
bullet(doc, "It works at character level, so it can learn mappings like ш -> sh and ж -> zh.")
bullet(doc, "It can handle unknown words better than a word-level model.")
bullet(doc, "A small Transformer is strong but still possible to train for a student project.")
bullet(doc, "It is easy to compare with a rule-based baseline.")

doc.add_heading("Baseline", level=2)
doc.add_paragraph(
    "For comparison, we will use iuliia as a rule-based baseline. iuliia is a Russian transliteration library with many "
    "official and common transliteration systems. It does not learn from data, so it is a good baseline for our trained model."
)

doc.add_heading("5. Evaluation", level=1)
bullet(doc, "Exact match accuracy: how many full words are predicted exactly right.")
bullet(doc, "Character error rate: how many character edits are needed to fix the output.")
bullet(doc, "Examples of mistakes: show where the model confuses similar transliteration patterns.")
bullet(doc, "Baseline comparison: compare our Transformer model with iuliia.")

doc.add_heading("Sources", level=1)
bullet(doc, "Kaikki.org Russian dictionary: https://kaikki.org/dictionary/Russian/index.html")
bullet(doc, "Kaikki.org raw Wiktextract data: https://kaikki.org/dictionary/rawdata.html")
bullet(doc, "Wiktextract paper: https://www.lrec-conf.org/proceedings/lrec2022/")
bullet(doc, "iuliia GitHub repository: https://github.com/nalgeon/iuliia")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run("Russian-to-English Transliteration NLP Project")
run.font.size = Pt(9)
run.font.color.rgb = RGBColor.from_string("666666")

doc.save(OUT)
print(OUT)
