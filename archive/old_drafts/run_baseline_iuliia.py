import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, ".venv_deps")

import iuliia


TEST_PATH = Path("data/processed/test.csv")
OUT_PATH = Path("reports/iuliia_baseline_sample.csv")
SUMMARY_PATH = Path("reports/iuliia_baseline_summary.json")


def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            curr.append(
                min(
                    prev[j] + 1,
                    curr[j - 1] + 1,
                    prev[j - 1] + (ca != cb),
                )
            )
        prev = curr
    return prev[-1]


def load_test(limit=5000):
    rows = []
    with TEST_PATH.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(row)
            if len(rows) >= limit:
                break
    return rows


def evaluate(schema, rows):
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


def main():
    rows = load_test()
    schemas = [iuliia.WIKIPEDIA, iuliia.ICAO_DOC_9303, iuliia.BGN_PCGN]
    results = [evaluate(schema, rows) for schema in schemas]
    best = sorted(results, key=lambda x: (x["character_error_rate"], -x["exact_match_accuracy"]))[0]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["russian", "target", "prediction", "exact", "edit_distance"],
        )
        writer.writeheader()
        writer.writerows(best["examples"])
    SUMMARY_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    for result in results:
        print(
            result["schema"],
            "accuracy=", result["exact_match_accuracy"],
            "cer=", result["character_error_rate"],
        )
    print("best_schema=", best["schema"])
    print("sample_predictions=", OUT_PATH)
    print("summary=", SUMMARY_PATH)


if __name__ == "__main__":
    main()
