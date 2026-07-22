"""Preset examples and demo data for the Tkinter presentation app."""

from __future__ import annotations

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


PRESET_EXAMPLES = [
    {"label": "School", "russian": "школа", "latin": "shkola"},
    {"label": "Capital", "russian": "Москва", "latin": "moskva"},
    {"label": "Adjective", "russian": "хороший", "latin": "khoroshiy"},
    {"label": "Phrase", "russian": "русский язык", "latin": "russkiy yazyk"},
    {"label": "Verb", "russian": "любить", "latin": "lyubit"},
    {"label": "Name", "russian": "Александр", "latin": "aleksandr"},
]


def load_random_training_pair() -> dict[str, str]:
    """Return a random processed-row sample for live Q&A."""
    for candidate in [
        ROOT / "data/processed/train.csv",
        ROOT / "data/processed/validation.csv",
        ROOT / "data/processed/test.csv",
        ROOT / "data/processed/transliteration_pairs_sample.csv",
    ]:
        if candidate.exists():
            with candidate.open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            if rows:
                row = random.choice(rows)
                return {"russian": row["russian"], "latin": row["latin"]}
    return PRESET_EXAMPLES[0]
