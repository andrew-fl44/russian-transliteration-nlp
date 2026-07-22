import csv
import gzip
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


RAW_PATH = Path("data/raw/kaikki-russian.jsonl.gz")
PROCESSED_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")
FIGURES_DIR = Path("figures")

PAIRS_PATH = PROCESSED_DIR / "transliteration_pairs.csv"
SAMPLE_PATH = PROCESSED_DIR / "transliteration_pairs_sample.csv"
TRAIN_PATH = PROCESSED_DIR / "train.csv"
VAL_PATH = PROCESSED_DIR / "validation.csv"
TEST_PATH = PROCESSED_DIR / "test.csv"
EDA_MD_PATH = REPORTS_DIR / "eda_report.md"
SUMMARY_JSON_PATH = REPORTS_DIR / "eda_summary.json"

CYRILLIC_RE = re.compile(r"^[а-яё -]+$", re.IGNORECASE)
LATIN_RE = re.compile(r"^[a-zA-Z' -]+$")
KEEP_POS = {
    "noun",
    "verb",
    "adj",
    "adv",
    "name",
    "phrase",
    "pron",
    "num",
    "det",
    "intj",
}
SCIENTIFIC_TO_ENGLISH = [
    ("šč", "shch"),
    ("š", "sh"),
    ("ž", "zh"),
    ("č", "ch"),
    ("x", "kh"),
    ("c", "ts"),
    ("j", "y"),
    ("ʹ", ""),
    ("ʺ", ""),
    ("ʼ", ""),
    ("’", ""),
]


def ensure_dirs():
    for path in (PROCESSED_DIR, REPORTS_DIR, FIGURES_DIR):
        path.mkdir(parents=True, exist_ok=True)


def normalize_russian(text):
    text = text.strip().lower()
    text = text.replace("\u0301", "")
    text = re.sub(r"\s+", " ", text)
    return text


def normalize_latin(text):
    text = text.strip().lower()
    text = text.replace("\u0301", "")
    for old, new in SCIENTIFIC_TO_ENGLISH:
        text = text.replace(old, new)
    text = "".join(
        ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch)
    )
    text = re.sub(r"[^a-z' -]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def form_tags(form):
    tags = form.get("tags", [])
    if isinstance(tags, list):
        return [str(tag) for tag in tags]
    return []


def find_romanization_pairs(entry):
    pairs = []
    entry_word = entry.get("word", "")
    for form in entry.get("forms", []) or []:
        if not isinstance(form, dict):
            continue
        tags = form_tags(form)
        form_value = form.get("form")
        roman = form.get("roman")
        if "romanization" in tags and isinstance(form_value, str):
            pairs.append((entry_word, form_value, "lemma", "romanization"))
        elif isinstance(form_value, str) and isinstance(roman, str):
            pairs.append((form_value, roman, "form", ",".join(tags[:6])))
    return pairs


def extract_pairs():
    seen = set()
    rows = []
    stats = Counter()
    pos_counter = Counter()
    skipped_examples = defaultdict(list)

    with gzip.open(RAW_PATH, "rt", encoding="utf-8") as f:
        for line in f:
            stats["raw_entries"] += 1
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                stats["json_errors"] += 1
                continue

            pos = entry.get("pos", "unknown") or "unknown"
            pos_counter[pos] += 1

            if pos not in KEEP_POS:
                stats["skip_pos_not_used"] += 1
                continue

            romanization_pairs = find_romanization_pairs(entry)
            if not romanization_pairs:
                stats["skip_no_romanization"] += 1
                continue

            kept_for_entry = False
            for raw_word, roman, source, tags in romanization_pairs:
                word = normalize_russian(raw_word)
                if not word or not CYRILLIC_RE.match(word) or word.startswith("-") or word.endswith("-"):
                    stats["skip_non_cyrillic_input"] += 1
                    if len(skipped_examples["non_cyrillic"]) < 5:
                        skipped_examples["non_cyrillic"].append(raw_word)
                    continue
                target = normalize_latin(roman)
                if not target:
                    stats["skip_empty_target"] += 1
                    continue
                if target.startswith("-") or target.endswith("-"):
                    stats["skip_affix_target"] += 1
                    continue
                if not LATIN_RE.match(target):
                    stats["skip_bad_target"] += 1
                    if len(skipped_examples["bad_target"]) < 5:
                        skipped_examples["bad_target"].append(target)
                    continue
                key = (word, target)
                if key in seen:
                    stats["skip_duplicate_pair"] += 1
                    continue
                seen.add(key)
                rows.append(
                    {
                        "russian": word,
                        "latin": target,
                        "pos": pos,
                        "source": source,
                        "form_tags": tags,
                        "input_len": len(word),
                        "target_len": len(target),
                    }
                )
                kept_for_entry = True
            if kept_for_entry:
                stats["entries_with_pairs"] += 1

    rows.sort(key=lambda row: (row["russian"], row["latin"], row["pos"]))
    return rows, stats, pos_counter, skipped_examples


def split_rows(rows):
    train, val, test = [], [], []
    for idx, row in enumerate(rows):
        bucket = idx % 10
        if bucket < 8:
            train.append(row)
        elif bucket == 8:
            val.append(row)
        else:
            test.append(row)
    return train, val, test


def write_csv(path, rows):
    fields = ["russian", "latin", "pos", "source", "form_tags", "input_len", "target_len"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def char_counter(rows, key):
    counter = Counter()
    for row in rows:
        counter.update(row[key])
    return counter


def describe_lengths(rows, key):
    values = sorted(row[key] for row in rows)
    if not values:
        return {}
    n = len(values)
    return {
        "min": values[0],
        "max": values[-1],
        "mean": round(sum(values) / n, 2),
        "median": values[n // 2],
        "p90": values[math.floor(n * 0.90)],
        "p95": values[math.floor(n * 0.95)],
    }


def make_plots(rows):
    input_lengths = [row["input_len"] for row in rows]
    target_lengths = [row["target_len"] for row in rows]
    pos_counts = Counter(row["pos"] for row in rows)

    draw_histogram(
        input_lengths,
        target_lengths,
        FIGURES_DIR / "length_distribution.png",
        "Word Length Distribution",
    )
    draw_bar_chart(
        pos_counts.most_common(12),
        FIGURES_DIR / "pos_distribution.png",
        "Top Part-of-Speech Categories",
    )


def load_font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def draw_histogram(input_lengths, target_lengths, path, title):
    width, height = 1200, 700
    margin_l, margin_r, margin_t, margin_b = 90, 40, 80, 90
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    title_font = load_font(34, True)
    label_font = load_font(22)
    small_font = load_font(18)
    d.text((margin_l, 25), title, fill="#1F3A5F", font=title_font)

    max_len = max(input_lengths + target_lengths) if input_lengths or target_lengths else 1
    bins = list(range(1, min(max_len, 40) + 2))

    def counts(values):
        counter = Counter(min(v, 40) for v in values)
        return [counter.get(i, 0) for i in range(1, 41)]

    a = counts(input_lengths)
    b = counts(target_lengths)
    max_count = max(a + b) if a or b else 1
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b
    d.line((margin_l, margin_t, margin_l, height - margin_b), fill="#333333", width=2)
    d.line((margin_l, height - margin_b, width - margin_r, height - margin_b), fill="#333333", width=2)
    bar_w = plot_w / 40
    for i, (av, bv) in enumerate(zip(a, b), start=1):
        x = margin_l + (i - 1) * bar_w
        ah = (av / max_count) * plot_h
        bh = (bv / max_count) * plot_h
        d.rectangle((x + 2, height - margin_b - ah, x + bar_w / 2, height - margin_b), fill="#2E5E7E")
        d.rectangle((x + bar_w / 2, height - margin_b - bh, x + bar_w - 2, height - margin_b), fill="#C88A2D")
        if i % 5 == 0:
            d.text((x - 5, height - margin_b + 10), str(i), fill="#333333", font=small_font)
    d.text((margin_l, height - 45), "Length in characters (40 means 40+)", fill="#333333", font=label_font)
    d.text((margin_l + 650, 35), "Russian input", fill="#2E5E7E", font=label_font)
    d.text((margin_l + 830, 35), "Latin target", fill="#C88A2D", font=label_font)
    img.save(path)


def draw_bar_chart(items, path, title):
    width, height = 1200, 700
    margin_l, margin_r, margin_t, margin_b = 230, 60, 80, 55
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    title_font = load_font(34, True)
    label_font = load_font(20)
    d.text((margin_l, 25), title, fill="#1F3A5F", font=title_font)
    max_value = max([count for _, count in items] or [1])
    row_h = (height - margin_t - margin_b) / max(len(items), 1)
    for i, (label, count) in enumerate(items):
        y = margin_t + i * row_h + 8
        bar_w = (count / max_value) * (width - margin_l - margin_r - 120)
        d.text((30, y + 5), str(label), fill="#333333", font=label_font)
        d.rectangle((margin_l, y, margin_l + bar_w, y + row_h - 14), fill="#2E5E7E")
        d.text((margin_l + bar_w + 12, y + 5), f"{count:,}", fill="#333333", font=label_font)
    img.save(path)


def write_report(rows, stats, pos_counter, train, val, test):
    pair_pos = Counter(row["pos"] for row in rows)
    ru_chars = char_counter(rows, "russian")
    lat_chars = char_counter(rows, "latin")
    summary = {
        "raw_entries_read": stats["raw_entries"],
        "valid_pairs": len(rows),
        "entries_with_pairs": stats["entries_with_pairs"],
        "train_pairs": len(train),
        "validation_pairs": len(val),
        "test_pairs": len(test),
        "input_length": describe_lengths(rows, "input_len"),
        "target_length": describe_lengths(rows, "target_len"),
        "top_pos_in_pairs": pair_pos.most_common(15),
        "top_russian_chars": ru_chars.most_common(20),
        "top_latin_chars": lat_chars.most_common(20),
        "skips": dict(stats),
    }
    SUMMARY_JSON_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    sample_rows = rows[:10]
    md = []
    md.append("# EDA Report: Russian-to-English Transliteration\n")
    md.append("## Dataset\n")
    md.append("- Source: Kaikki.org Russian machine-readable dictionary / Wiktextract.\n")
    md.append(f"- Raw JSONL entries read: {stats['raw_entries']:,}.\n")
    md.append(f"- Valid transliteration pairs extracted: {len(rows):,}.\n")
    md.append(f"- Train / validation / test split: {len(train):,} / {len(val):,} / {len(test):,}.\n")
    md.append("\n## Pre-processing Done\n")
    md.append("- Kept only Cyrillic Russian inputs.\n")
    md.append("- Kept rows with available Latin romanized forms.\n")
    md.append("- Lowercased input and target text.\n")
    md.append("- Removed stress marks and normalized common Latin diacritics.\n")
    md.append("- Removed duplicate Russian-Latin pairs.\n")
    md.append("- Added input and target length columns.\n")
    md.append("\n## Length Summary\n")
    md.append(f"- Russian input length: {summary['input_length']}.\n")
    md.append(f"- Latin target length: {summary['target_length']}.\n")
    md.append("\n## Top Part-of-Speech Categories in Extracted Pairs\n")
    for pos, count in pair_pos.most_common(12):
        md.append(f"- {pos}: {count:,}\n")
    md.append("\n## Top Russian Characters\n")
    md.append(", ".join(f"{ch}:{count}" for ch, count in ru_chars.most_common(20)) + "\n")
    md.append("\n## Top Latin Characters\n")
    md.append(", ".join(f"{ch}:{count}" for ch, count in lat_chars.most_common(20)) + "\n")
    md.append("\n## Dataset Preview\n")
    md.append("| Russian | Latin | POS | Source | Input length | Target length |\n")
    md.append("|---|---|---|---|---:|---:|\n")
    for row in sample_rows:
        md.append(
            f"| {row['russian']} | {row['latin']} | {row['pos']} | {row['source']} | {row['input_len']} | {row['target_len']} |\n"
        )
    md.append("\n## First Conclusion\n")
    md.append(
        "The first extraction produced a real supervised dataset for the transliteration task. "
        "The next step is to inspect more examples manually, confirm the target romanization quality, "
        "and then train a baseline model.\n"
    )
    EDA_MD_PATH.write_text("".join(md), encoding="utf-8")


def main():
    ensure_dirs()
    rows, stats, pos_counter, skipped = extract_pairs()
    train, val, test = split_rows(rows)
    write_csv(PAIRS_PATH, rows)
    write_csv(SAMPLE_PATH, rows[:500])
    write_csv(TRAIN_PATH, train)
    write_csv(VAL_PATH, val)
    write_csv(TEST_PATH, test)
    make_plots(rows)
    write_report(rows, stats, pos_counter, train, val, test)

    print(f"raw_entries={stats['raw_entries']}")
    print(f"valid_pairs={len(rows)}")
    print(f"train={len(train)} validation={len(val)} test={len(test)}")
    print(f"report={EDA_MD_PATH}")


if __name__ == "__main__":
    main()
