import json
import sys
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.util import Inches, Pt
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".venv_deps"))
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'slides/Russian_Transliteration_Final_Project.pptx'
summary = json.loads((ROOT / 'reports/eda_summary.json').read_text(encoding='utf-8'))
model = json.loads((ROOT / 'reports/model_evaluation.json').read_text(encoding='utf-8'))
baseline = json.loads((ROOT / 'reports/iuliia_baseline_summary.json').read_text(encoding='utf-8'))
best_baseline = sorted(baseline, key=lambda x: (x['character_error_rate'], -x['exact_match_accuracy']))[0]

NAVY = RGBColor(31, 58, 95)
BLUE = RGBColor(46, 94, 126)
GOLD = RGBColor(196, 139, 54)
LIGHT = RGBColor(241, 245, 248)
INK = RGBColor(34, 41, 47)
MUTED = RGBColor(95, 105, 115)
WHITE = RGBColor(255, 255, 255)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def slide():
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    return s


def text(s, x, y, w, h, value, size=18, bold=False, color=INK, align=None):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = value
    p.font.name = 'Aptos'
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    if align:
        p.alignment = align
    return box


def title(s, value, subtitle=None):
    text(s, 0.55, 0.35, 12.2, 0.55, value, 30, True, NAVY)
    if subtitle:
        text(s, 0.58, 0.92, 11.7, 0.35, subtitle, 13, False, MUTED)


def footer(s, n):
    line = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.55), Inches(7.05), Inches(12.25), Inches(0.02))
    line.fill.solid(); line.fill.fore_color.rgb = RGBColor(220,226,232); line.line.fill.background()
    text(s, 0.55, 7.1, 12.0, 0.2, f'Russian-to-English Transliteration NLP Project | {n}', 8, False, MUTED)


def bullets(s, items, x, y, w, h, size=17):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.name = 'Aptos'
        p.font.size = Pt(size)
        p.font.color.rgb = INK
        p.space_after = Pt(7)
        p.level = 0
    return box


def metric(s, x, y, w, h, label, value, color=BLUE):
    shape = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = LIGHT
    shape.line.color.rgb = RGBColor(216,222,233)
    tf = shape.text_frame; tf.clear(); tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.text = str(value); p.alignment = PP_ALIGN.CENTER
    p.font.name = 'Aptos Display'; p.font.size = Pt(25); p.font.bold = True; p.font.color.rgb = color
    p2 = tf.add_paragraph(); p2.text = label; p2.alignment = PP_ALIGN.CENTER
    p2.font.name = 'Aptos'; p2.font.size = Pt(10); p2.font.color.rgb = MUTED


def table(s, x, y, w, h, data, widths=None, size=12):
    t = s.shapes.add_table(len(data), len(data[0]), Inches(x), Inches(y), Inches(w), Inches(h)).table
    if widths:
        for i, width in enumerate(widths):
            t.columns[i].width = Inches(width)
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.text = str(val)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06); cell.margin_right = Inches(0.06)
            cell.fill.solid(); cell.fill.fore_color.rgb = LIGHT if r == 0 else WHITE
            for p in cell.text_frame.paragraphs:
                p.font.name = 'Aptos'; p.font.size = Pt(size); p.font.color.rgb = NAVY if r == 0 else INK
                p.font.bold = r == 0

# 1
s = slide()
text(s, 0.8, 1.0, 7.5, 1.2, 'Russian-to-English\nTransliteration', 50, True, NAVY)
text(s, 0.85, 2.85, 7.3, 0.5, 'Finished NLP project: real data, preprocessing, EDA, trained model, baseline, and demo', 18, False, MUTED)
metric(s, 9.0, 1.0, 2.9, 1.05, 'cleaned pairs', f"{summary['valid_pairs']:,}", GOLD)
metric(s, 9.0, 2.35, 2.9, 1.05, 'trained test accuracy', f"{model['test']['exact_match_accuracy']:.1%}", BLUE)
metric(s, 9.0, 3.7, 2.9, 1.05, 'trained test CER', f"{model['test']['character_error_rate']:.3f}", GOLD)
text(s, 0.85, 5.85, 6.0, 0.4, 'Students: [Your name] / [Groupmate name]', 14, False, INK)

# 2
s = slide(); title(s, 'Project Goal and Dataset', 'The project uses the real Kaikki.org Russian Wiktionary / Wiktextract dataset')
bullets(s, ['Goal: convert Russian Cyrillic words and phrases into Latin transliteration.', 'This is not translation; the same word is rewritten in another script.', 'The selected dataset is not name-only: it contains verbs, nouns, adjectives, phrases, and names.', 'The final processed data has train, validation, and test splits.'], 0.75, 1.55, 5.5, 4.4)
metric(s, 7.0, 1.55, 2.35, 1.05, 'raw entries', f"{summary['raw_entries_read']:,}")
metric(s, 9.75, 1.55, 2.35, 1.05, 'valid pairs', f"{summary['valid_pairs']:,}", GOLD)
metric(s, 7.0, 3.0, 2.35, 1.05, 'train rows', f"{summary['train_pairs']:,}")
metric(s, 9.75, 3.0, 2.35, 1.05, 'test rows', f"{summary['test_pairs']:,}", GOLD)
footer(s, 2)

# 3
s = slide(); title(s, 'Pipeline', 'From existing data to a working transliteration demo')
s.shapes.add_picture(str(ROOT/'figures/pipeline_flow.png'), Inches(0.8), Inches(1.35), width=Inches(8.6))
footer(s, 3)

# 4
s = slide(); title(s, 'Preprocessing', 'Raw dictionary entries were converted into clean supervised pairs')
bullets(s, ['Kept Cyrillic Russian inputs and Latin romanization targets.', 'Removed invalid symbols, affix-only rows, and duplicates.', 'Lowercased text and removed stress marks.', 'Converted scientific romanization to English-style output.', 'Added POS, source, form tags, input length, and target length.'], 0.85, 1.5, 5.6, 4.6)
table(s, 7.0, 1.55, 4.8, 2.4, [['Scientific', 'English-style'], ['š', 'sh'], ['ž', 'zh'], ['č', 'ch'], ['x', 'kh'], ['j', 'y']], [2.3, 2.5], 16)
footer(s, 4)

# 5
s = slide(); title(s, 'EDA: Word Lengths', 'Most sequences are short enough for character-level modeling')
s.shapes.add_picture(str(ROOT/'figures/length_distribution.png'), Inches(0.8), Inches(1.35), width=Inches(7.25))
bullets(s, [f"Input median length: {summary['input_length']['median']} characters.", f"Target median length: {summary['target_length']['median']} characters.", 'Short and medium-length sequences are suitable for character models.', 'Long phrases can be filtered later if needed.'], 8.4, 1.7, 4.1, 4.3)
footer(s, 5)

# 6
s = slide(); title(s, 'EDA: Part-of-Speech Coverage', 'The data is broad, not just personal names')
s.shapes.add_picture(str(ROOT/'figures/pos_distribution.png'), Inches(0.8), Inches(1.35), width=Inches(7.25))
bullets(s, ['Largest categories:'] + [f"{p}: {c:,}" for p,c in summary['top_pos_in_pairs'][:5]] + ['This supports a more useful transliteration model.'], 8.35, 1.55, 4.2, 4.8)
footer(s, 6)

# 7
s = slide(); title(s, 'Model Implementation', 'A real trained character-level model is now included')
bullets(s, ['Model type: character-context transliteration model.', 'It learns Latin chunks for Russian characters from the train split.', 'It stores exact mappings for seen forms.', 'For unseen words, it uses learned character and context mappings.', 'The model artifact is saved as models/char_context_model.json.'], 0.75, 1.5, 5.8, 4.8)
metric(s, 7.0, 1.55, 2.35, 1.05, 'train rows used', f"{model['train_rows_used']:,}")
metric(s, 9.75, 1.55, 2.35, 1.05, 'context rules', f"{model['context_rules']:,}", GOLD)
metric(s, 7.0, 3.0, 2.35, 1.05, 'test accuracy', f"{model['test']['exact_match_accuracy']:.1%}")
metric(s, 9.75, 3.0, 2.35, 1.05, 'test CER', f"{model['test']['character_error_rate']:.3f}", GOLD)
footer(s, 7)

# 8
s = slide(); title(s, 'Baseline vs Trained Model', 'iuliia is a strong rule-based comparison point')
s.shapes.add_picture(str(ROOT/'figures/model_comparison.png'), Inches(0.8), Inches(1.25), width=Inches(7.5))
bullets(s, [f"Best iuliia schema: {best_baseline['schema']}.", f"iuliia exact match: {best_baseline['exact_match_accuracy']:.1%}.", f"Trained model exact match: {model['test']['exact_match_accuracy']:.1%}.", f"Trained model CER: {model['test']['character_error_rate']:.3f}.", 'The trained model is competitive and can be improved with a neural model later.'], 8.55, 1.5, 4.1, 4.8)
footer(s, 8)

# 9
s = slide(); title(s, 'Demo and Launch', 'The project can be opened in VS Code and run from the terminal')
table(s, 0.75, 1.35, 11.8, 3.4, [['Action', 'Command'], ['Run preprocessing', 'python -m src.translit_project.data_pipeline'], ['Train/evaluate model', 'python -m src.translit_project.model'], ['Run demo once', 'python -m src.translit_project.demo школа'], ['Interactive demo', 'python -m src.translit_project.demo'], ['Open notebook', 'notebooks/transliteration_project.ipynb']], [3.2, 8.6], 14)
bullets(s, ['Presentation tip: start with the dashboard, then explain the pipeline, EDA, model, and demo.', 'Live demo examples: школа, русский язык, Москва, хороший.'], 0.95, 5.1, 11.0, 1.1, 16)
footer(s, 9)

# 10
s = slide(); title(s, 'Sources and Final Files', 'All outputs are saved in the project folder')
bullets(s, ['Kaikki.org Russian dictionary: https://kaikki.org/dictionary/Russian/index.html', 'Kaikki.org raw data: https://kaikki.org/dictionary/rawdata.html', 'iuliia library: https://github.com/nalgeon/iuliia', 'Final model: models/char_context_model.json', 'Final report: reports/final_project_report.md', 'Final deck: slides/Russian_Transliteration_Final_Project.pptx'], 0.8, 1.45, 11.7, 4.9, 17)
footer(s, 10)

OUT.parent.mkdir(exist_ok=True)
prs.save(OUT)
print(OUT)
