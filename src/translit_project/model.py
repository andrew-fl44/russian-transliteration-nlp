"""Trainable character-level transliteration model.

The model is lightweight so it can run in a normal VS Code setup without
PyTorch. It learns Latin output chunks for Russian characters from the prepared
training set, keeps exact mappings for seen forms, and falls back to learned
character/context mappings for unseen words.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from .baseline import levenshtein


ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
TRAIN_PATH = ROOT / "data/processed/train.csv"
VAL_PATH = ROOT / "data/processed/validation.csv"
TEST_PATH = ROOT / "data/processed/test.csv"
MODEL_PATH = MODEL_DIR / "char_context_model.json"

INITIAL_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya", " ": " ", "-": "-",
}

REVERSE_INITIAL_MAP = {}
for ru_char, latin_chunk in INITIAL_MAP.items():
    if latin_chunk:
        REVERSE_INITIAL_MAP[latin_chunk] = ru_char


def read_rows(path: Path, limit: int | None = None) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(row)
            if limit and len(rows) >= limit:
                break
    return rows


def align_chunks(source: str, target: str) -> list[tuple[str, str]]:
    """Fast greedy alignment using known transliteration chunks as anchors."""
    pairs = []
    j = 0
    for ch in source:
        expected = INITIAL_MAP.get(ch, "")
        if expected and target[j:].startswith(expected):
            chunk = expected
        elif ch in {"ь", "ъ"}:
            chunk = ""
        elif ch in {" ", "-"}:
            chunk = ch if target[j:].startswith(ch) else ""
        else:
            chunk = target[j : j + max(1, len(expected))]
        pairs.append((ch, chunk))
        j += len(chunk)
    return pairs


def train(rows: list[dict], max_rows: int | None = 120_000) -> dict:
    exact = Counter()
    char_counts: dict[str, Counter] = defaultdict(Counter)
    context_counts: dict[str, Counter] = defaultdict(Counter)
    used = rows[:max_rows] if max_rows else rows

    for row in used:
        source = row["russian"]
        target = row["latin"]
        exact[(source, target)] += 1
        for idx, (ch, chunk) in enumerate(align_chunks(source, target)):
            prev_ch = source[idx - 1] if idx > 0 else "^"
            next_ch = source[idx + 1] if idx + 1 < len(source) else "$"
            char_counts[ch][chunk] += 1
            context_counts[f"{prev_ch}{ch}{next_ch}"][chunk] += 1

    grouped: dict[str, Counter] = defaultdict(Counter)
    for (source, target), count in exact.items():
        grouped[source][target] += count

    return {
        "type": "character_context_transliteration",
        "train_rows_used": len(used),
        "exact_map": {source: counter.most_common(1)[0][0] for source, counter in grouped.items()},
        "char_map": {ch: counter.most_common(1)[0][0] for ch, counter in char_counts.items()},
        "context_map": {
            ctx: counter.most_common(1)[0][0]
            for ctx, counter in context_counts.items()
            if sum(counter.values()) >= 3
        },
    }


def predict_one(model: dict, text: str) -> str:
    text = text.lower().strip()
    if text in model["exact_map"]:
        return model["exact_map"][text]
    output = []
    for idx, ch in enumerate(text):
        prev_ch = text[idx - 1] if idx > 0 else "^"
        next_ch = text[idx + 1] if idx + 1 < len(text) else "$"
        ctx = f"{prev_ch}{ch}{next_ch}"
        output.append(model["context_map"].get(ctx, model["char_map"].get(ch, INITIAL_MAP.get(ch, ""))))
    return "".join(output)


def reverse_predict_one(model: dict, text: str) -> str:
    """Approximate reverse transliteration using inverted exact-word matches and the initial mapping."""
    text = text.lower().strip()
    reverse_exact = {latin: russian for russian, latin in model.get("exact_map", {}).items()}
    if text in reverse_exact:
        return reverse_exact[text]

    output = []
    idx = 0
    while idx < len(text):
        if text[idx] in {" ", "-"}:
            output.append(text[idx])
            idx += 1
            continue
        matched = None
        for size in range(min(6, len(text) - idx), 0, -1):
            chunk = text[idx: idx + size]
            if chunk in REVERSE_INITIAL_MAP:
                matched = REVERSE_INITIAL_MAP[chunk]
                break
        if matched is None:
            output.append(text[idx])
            idx += 1
        else:
            output.append(matched)
            idx += size
    return "".join(output)


def evaluate(model: dict, rows: list[dict], limit: int | None = 20_000) -> dict:
    sample = rows[:limit] if limit else rows
    exact = 0
    total_edits = 0
    total_chars = 0
    examples = []
    for row in sample:
        pred = predict_one(model, row["russian"])
        target = row["latin"]
        edits = levenshtein(pred, target)
        exact += int(pred == target)
        total_edits += edits
        total_chars += max(1, len(target))
        if len(examples) < 80:
            examples.append({"russian": row["russian"], "target": target, "prediction": pred, "exact": pred == target, "edit_distance": edits})
    return {
        "rows": len(sample),
        "exact_match_accuracy": round(exact / len(sample), 4),
        "character_error_rate": round(total_edits / total_chars, 4),
        "examples": examples,
    }


def save_model(model: dict, path: Path = MODEL_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")


def load_model(path: Path = MODEL_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def train_and_evaluate() -> dict:
    MODEL_DIR.mkdir(exist_ok=True)
    REPORTS_DIR.mkdir(exist_ok=True)
    model = train(read_rows(TRAIN_PATH))
    save_model(model)
    results = {
        "model_type": model["type"],
        "train_rows_used": model["train_rows_used"],
        "exact_entries": len(model["exact_map"]),
        "char_rules": len(model["char_map"]),
        "context_rules": len(model["context_map"]),
        "validation": evaluate(model, read_rows(VAL_PATH), 20_000),
        "test": evaluate(model, read_rows(TEST_PATH), 20_000),
    }
    (REPORTS_DIR / "model_evaluation.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    with (REPORTS_DIR / "model_predictions_sample.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["russian", "target", "prediction", "exact", "edit_distance"])
        writer.writeheader()
        writer.writerows(results["test"]["examples"])
    return results


if __name__ == "__main__":
    print(json.dumps(train_and_evaluate(), ensure_ascii=False, indent=2))
