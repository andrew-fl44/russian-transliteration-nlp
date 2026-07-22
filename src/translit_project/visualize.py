"""Create final project visualizations."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "figures"
REPORTS = ROOT / "reports"

NAVY = "#1F3A5F"
BLUE = "#2E5E7E"
GOLD = "#C48B36"
GREEN = "#3E7C59"
LIGHT = "#F1F5F8"
INK = "#22292F"
MUTED = "#65727E"


def font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def metric_card(draw, xy, title, value, color=BLUE):
    x, y, w, h = xy
    draw.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=LIGHT, outline="#D8DEE9", width=2)
    draw.text((x + 24, y + 20), str(value), fill=color, font=font(36, True))
    draw.text((x + 24, y + 70), title, fill=MUTED, font=font(19))


def make_comparison_chart():
    model = json.loads((REPORTS / "model_evaluation.json").read_text(encoding="utf-8"))
    baseline = json.loads((REPORTS / "iuliia_baseline_summary.json").read_text(encoding="utf-8"))
    best_baseline = sorted(baseline, key=lambda x: (x["character_error_rate"], -x["exact_match_accuracy"]))[0]
    rows = [
        ("iuliia baseline", best_baseline["exact_match_accuracy"], best_baseline["character_error_rate"], GOLD),
        ("trained model", model["test"]["exact_match_accuracy"], model["test"]["character_error_rate"], BLUE),
    ]
    img = Image.new("RGB", (1200, 700), "white")
    d = ImageDraw.Draw(img)
    d.text((70, 45), "Model Comparison", fill=NAVY, font=font(38, True))
    d.text((70, 92), "Exact match accuracy and character error rate on test samples", fill=MUTED, font=font(20))
    for i, (label, acc, cer, color) in enumerate(rows):
        y = 185 + i * 210
        d.text((80, y), label, fill=INK, font=font(25, True))
        d.text((80, y + 55), "Exact match accuracy", fill=MUTED, font=font(18))
        d.rounded_rectangle((300, y + 50, 950, y + 85), radius=12, fill="#E6EDF2")
        d.rounded_rectangle((300, y + 50, 300 + int(650 * acc), y + 85), radius=12, fill=color)
        d.text((980, y + 48), f"{acc:.1%}", fill=INK, font=font(22, True))
        d.text((80, y + 112), "Character error rate", fill=MUTED, font=font(18))
        d.rounded_rectangle((300, y + 110, 950, y + 145), radius=12, fill="#E6EDF2")
        inv = max(0, 1 - cer / 0.1)
        d.rounded_rectangle((300, y + 110, 300 + int(650 * inv), y + 145), radius=12, fill=GREEN)
        d.text((980, y + 108), f"{cer:.3f}", fill=INK, font=font(22, True))
    img.save(FIGURES / "model_comparison.png")


def make_dashboard():
    summary = json.loads((REPORTS / "eda_summary.json").read_text(encoding="utf-8"))
    model = json.loads((REPORTS / "model_evaluation.json").read_text(encoding="utf-8"))
    img = Image.new("RGB", (1600, 1000), "white")
    d = ImageDraw.Draw(img)
    d.text((70, 50), "Russian-to-English Transliteration Project", fill=NAVY, font=font(44, True))
    d.text((72, 108), "Final project dashboard: real data, preprocessing, EDA, trained model, and baseline comparison", fill=MUTED, font=font(22))
    metric_card(d, (70, 180, 330, 120), "raw dictionary entries", f"{summary['raw_entries_read']:,}", BLUE)
    metric_card(d, (430, 180, 330, 120), "cleaned pairs", f"{summary['valid_pairs']:,}", GOLD)
    metric_card(d, (790, 180, 330, 120), "training rows used", f"{model['train_rows_used']:,}", BLUE)
    metric_card(d, (1150, 180, 330, 120), "test exact match", f"{model['test']['exact_match_accuracy']:.1%}", GREEN)
    ld = Image.open(FIGURES / "length_distribution.png").resize((690, 402))
    pd = Image.open(FIGURES / "pos_distribution.png").resize((690, 402))
    d.rounded_rectangle((65, 350, 775, 785), radius=20, fill="white", outline="#D8DEE9", width=2)
    d.rounded_rectangle((825, 350, 1535, 785), radius=20, fill="white", outline="#D8DEE9", width=2)
    img.paste(ld, (75, 365))
    img.paste(pd, (835, 365))
    d.text((90, 835), "Key conclusion", fill=NAVY, font=font(28, True))
    conclusion = [
        "The dataset is not name-only: verbs, nouns, adjectives, phrases, and names are included.",
        "The trained character-context model reaches low character error rate on unseen test rows.",
        "iuliia remains a strong rule-based baseline; the learned model is competitive on character error rate.",
    ]
    for i, line in enumerate(conclusion):
        d.text((115, 885 + i * 32), "• " + line, fill=INK, font=font(22))
    img.save(FIGURES / "project_dashboard.png")


def main():
    FIGURES.mkdir(exist_ok=True)
    odd = ROOT / " .png"
    if odd.exists() and not (FIGURES / "pipeline_flow.png").exists():
        Image.open(odd).save(FIGURES / "pipeline_flow.png")
    make_comparison_chart()
    make_dashboard()
    print("created figures/model_comparison.png and figures/project_dashboard.png")


if __name__ == "__main__":
    main()
