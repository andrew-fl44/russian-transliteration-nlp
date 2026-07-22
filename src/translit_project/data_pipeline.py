"""Data loading, preprocessing, EDA, and split creation.

This module processes the Kaikki.org Russian Wiktionary JSONL dataset into
Russian-to-English transliteration pairs for a character-level NLP model.
"""

from __future__ import annotations

import csv
import gzip
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
RAW_PATH = ROOT / "data/raw/kaikki-russian.jsonl.gz"
PROCESSED_DIR = ROOT / "data/processed"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = ROOT / "figures"

CYRILLIC_RE = re.compile(r"^[а-яё -]+$", re.IGNORECASE)
LATIN_RE = re.compile(r"^[a-zA-Z' -]+$")
KEEP_POS = {"noun", "verb", "adj", "adv", "name", "phrase", "pron", "num", "det", "intj"}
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


def normalize_russian(text: str) -> str:
    text = text.strip().lower().replace("\u0301", "")
    return re.sub(r"\s+", " ", text)


def normalize_latin(text: str) -> str:
    text = text.strip().lower().replace("\u0301", "")
    for old, new in SCIENTIFIC_TO_ENGLISH:
        text = text.replace(old, new)
    text = "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z' -]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _form_tags(form: dict) -> list[str]:
    tags = form.get("tags", [])
    return [str(tag) for tag in tags] if isinstance(tags, list) else []


def find_romanization_pairs(entry: dict) -> list[tuple[str, str, str, str]]:
    pairs = []
    entry_word = entry.get("word", "")
    for form in entry.get("forms", []) or []:
        if not isinstance(form, dict):
            continue
        tags = _form_tags(form)
        form_value = form.get("form")
        roman = form.get("roman")
        if "romanization" in tags and isinstance(form_value, str):
            pairs.append((entry_word, form_value, "lemma", "romanization"))
        elif isinstance(form_value, str) and isinstance(roman, str):
            pairs.append((form_value, roman, "form", ",".join(tags[:6])))
    return pairs


def extract_pairs(raw_path: Path = RAW_PATH) -> tuple[list[dict], Counter, Counter]:
    seen = set()
    rows: list[dict] = []
    stats: Counter = Counter()
    pos_counter: Counter = Counter()
    skipped_examples = defaultdict(list)

    with gzip.open(raw_path, "rt", encoding="utf-8") as f:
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
    return rows, stats, pos_counter


def split_rows(rows: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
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


def write_csv(path: Path, rows: list[dict]) -> None:
    fields = ["russian", "latin", "pos", "source", "form_tags", "input_len", "target_len"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def describe_lengths(rows: list[dict], key: str) -> dict:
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


def char_counter(rows: list[dict], key: str) -> Counter:
    counter = Counter()
    for row in rows:
        counter.update(row[key])
    return counter


def _font(size: int, bold: bool = False):
    paths = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_bar_chart(items: list[tuple[str, int]], path: Path, title: str) -> None:
    width, height = 1200, 700
    margin_l, margin_r, margin_t, margin_b = 230, 60, 80, 55
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.text((margin_l, 25), title, fill="#1F3A5F", font=_font(34, True))
    max_value = max([count for _, count in items] or [1])
    row_h = (height - margin_t - margin_b) / max(len(items), 1)
    for i, (label, count) in enumerate(items):
        y = margin_t + i * row_h + 8
        bar_w = (count / max_value) * (width - margin_l - margin_r - 120)
        d.text((30, y + 5), str(label), fill="#333333", font=_font(20))
        d.rectangle((margin_l, y, margin_l + bar_w, y + row_h - 14), fill="#2E5E7E")
        d.text((margin_l + bar_w + 12, y + 5), f"{count:,}", fill="#333333", font=_font(20))
    img.save(path)


def draw_histogram(input_lengths: list[int], target_lengths: list[int], path: Path) -> None:
    width, height = 1200, 700
    margin_l, margin_r, margin_t, margin_b = 90, 40, 80, 90
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.text((margin_l, 25), "Word Length Distribution", fill="#1F3A5F", font=_font(34, True))
    max_len = max(input_lengths + target_lengths) if input_lengths or target_lengths else 1
    max_bin = min(max_len, 40)

    def counts(values):
        counter = Counter(min(v, max_bin) for v in values)
        return [counter.get(i, 0) for i in range(1, max_bin + 1)]

    a, b = counts(input_lengths), counts(target_lengths)
    max_count = max(a + b) if a or b else 1
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b
    d.line((margin_l, margin_t, margin_l, height - margin_b), fill="#333333", width=2)
    d.line((margin_l, height - margin_b, width - margin_r, height - margin_b), fill="#333333", width=2)
    bar_w = plot_w / max_bin
    for i, (av, bv) in enumerate(zip(a, b), start=1):
        x = margin_l + (i - 1) * bar_w
        d.rectangle((x + 2, height - margin_b - (av / max_count) * plot_h, x + bar_w / 2, height - margin_b), fill="#2E5E7E")
        d.rectangle((x + bar_w / 2, height - margin_b - (bv / max_count) * plot_h, x + bar_w - 2, height - margin_b), fill="#C88A2D")
        if i % 5 == 0:
            d.text((x - 5, height - margin_b + 10), str(i), fill="#333333", font=_font(18))
    d.text((margin_l, height - 45), "Length in characters", fill="#333333", font=_font(22))
    d.text((margin_l + 650, 35), "Russian input", fill="#2E5E7E", font=_font(22))
    d.text((margin_l + 830, 35), "Latin target", fill="#C88A2D", font=_font(22))
    img.save(path)


def run_pipeline() -> dict:
    for path in (PROCESSED_DIR, REPORTS_DIR, FIGURES_DIR):
        path.mkdir(parents=True, exist_ok=True)

    rows, stats, pos_counter = extract_pairs()
    train, val, test = split_rows(rows)

    write_csv(PROCESSED_DIR / "transliteration_pairs.csv", rows)
    write_csv(PROCESSED_DIR / "transliteration_pairs_sample.csv", rows[:500])
    write_csv(PROCESSED_DIR / "train.csv", train)
    write_csv(PROCESSED_DIR / "validation.csv", val)
    write_csv(PROCESSED_DIR / "test.csv", test)

    pair_pos = Counter(row["pos"] for row in rows)
    ru_chars = char_counter(rows, "russian")
    lat_chars = char_counter(rows, "latin")
    draw_histogram([row["input_len"] for row in rows], [row["target_len"] for row in rows], FIGURES_DIR / "length_distribution.png")
    draw_bar_chart(pair_pos.most_common(12), FIGURES_DIR / "pos_distribution.png", "Top Part-of-Speech Categories")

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
    (REPORTS_DIR / "eda_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = run_pipeline()
    print(json.dumps(result, ensure_ascii=False, indent=2)[:2000])

