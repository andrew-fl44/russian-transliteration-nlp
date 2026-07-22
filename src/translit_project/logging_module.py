"""Session logging for the Tkinter presentation UI."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any


class SessionLogger:
    """Store transliteration events for the current presentation session."""

    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []

    def add_entry(self, *, input_text: str, output_text: str, direction: str, level: str, timestamp: str | None = None) -> None:
        self.entries.append(
            {
                "timestamp": timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "direction": direction,
                "input": input_text,
                "output": output_text,
                "level": level,
            }
        )

    def get_filtered(self, *, direction: str | None = None, search: str | None = None) -> list[dict[str, Any]]:
        filtered = self.entries
        if direction:
            filtered = [entry for entry in filtered if entry["direction"] == direction]
        if search:
            needle = search.lower()
            filtered = [entry for entry in filtered if needle in entry["input"].lower() or needle in entry["output"].lower()]
        return list(filtered)

    def clear(self) -> None:
        self.entries.clear()

    def export_csv(self, path: str | Path) -> None:
        with Path(path).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "direction", "input", "output", "level"])
            writer.writeheader()
            writer.writerows(self.entries)

    def export_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.entries, ensure_ascii=False, indent=2), encoding="utf-8")
