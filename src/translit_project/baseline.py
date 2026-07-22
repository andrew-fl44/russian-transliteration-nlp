"""Rule-based iuliia baseline evaluation."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
try:
    import iuliia
except ImportError:  # fallback for the bundled local project dependencies
    sys.path.insert(0, str(ROOT / ".venv_deps"))
    import iuliia


def levenshtein(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = curr
    return prev[-1]


def load_test(limit: int = 5000) -> list[dict]:
    rows = []
    with (ROOT / "data/processed/test.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(row)
            if len(rows) >= limit:
                break
    return rows


def evaluate(schema, rows: list[dict]) -> dict:
    exact = 0
    total_edits = 0
    total_chars = 0
    examples = []
    for row in rows:
        pred = schema.translate(row["russian"]).lower()
        target = row["latin"].lower()
        edits = levenshtein(pred, target)
        exact += int(pred == target)
        total_edits += edits
        total_chars += max(1, len(target))
        if len(examples) < 50:
            examples.append(
                {
                    "russian": row["russian"],
                    "target": target,
                    "prediction": pred,
                    "exact": pred == target,
                    "edit_distance": edits,
                }
            )
    return {
        "schema": schema.name,
        "rows": len(rows),
        "exact_match_accuracy": round(exact / len(rows), 4),
        "character_error_rate": round(total_edits / total_chars, 4),
        "examples": examples,
    }


def run_baseline(limit: int = 5000) -> list[dict]:
    rows = load_test(limit)
    results = [evaluate(schema, rows) for schema in [iuliia.WIKIPEDIA, iuliia.ICAO_DOC_9303, iuliia.BGN_PCGN]]

    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "iuliia_baseline_summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    best = sorted(results, key=lambda x: (x["character_error_rate"], -x["exact_match_accuracy"]))[0]
    with (reports / "iuliia_baseline_sample.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["russian", "target", "prediction", "exact", "edit_distance"])
        writer.writeheader()
        writer.writerows(best["examples"])
    return results


if __name__ == "__main__":
    for result in run_baseline():
        print(result["schema"], result["exact_match_accuracy"], result["character_error_rate"])

