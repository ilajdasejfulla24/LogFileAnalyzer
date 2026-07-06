from __future__ import annotations

import json
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

from .models import LogEntry


class LogAnalyzer:
    """Analyze parsed log entries and export machine-readable summaries."""

    def __init__(self, entries: Iterable[LogEntry]) -> None:
        self.entries = list(entries)

    def count_by_level(self) -> dict[str, int]:
        counts = Counter(entry.level for entry in self.entries)
        return {level: counts.get(level, 0) for level in ("INFO", "WARNING", "ERROR")}

    def filter(
        self,
        keyword: str | None = None,
        start_date: date | datetime | None = None,
        end_date: date | datetime | None = None,
        levels: Iterable[str] | None = None,
    ) -> list[LogEntry]:
        requested_levels = {level.upper() for level in levels} if levels else None
        results: list[LogEntry] = []
        for entry in self.entries:
            if requested_levels and entry.level not in requested_levels:
                continue
            if keyword and keyword.lower() not in entry.message.lower() and keyword.lower() not in entry.raw_line.lower():
                continue
            if entry.timestamp and start_date and entry.timestamp < self._as_datetime(start_date, end_of_day=False):
                continue
            if entry.timestamp and end_date and entry.timestamp > self._as_datetime(end_date, end_of_day=True):
                continue
            results.append(entry)
        return results

    def summary(self, top_errors: int = 5) -> dict:
        dated_entries = [entry for entry in self.entries if entry.timestamp]
        error_messages = Counter(entry.message for entry in self.entries if entry.level == "ERROR")
        return {
            "total_entries": len(self.entries),
            "counts_by_level": self.count_by_level(),
            "first_log": min((entry.timestamp for entry in dated_entries), default=None).isoformat()
            if dated_entries
            else None,
            "last_log": max((entry.timestamp for entry in dated_entries), default=None).isoformat()
            if dated_entries
            else None,
            "common_errors": [
                {"message": message, "count": count}
                for message, count in error_messages.most_common(top_errors)
            ],
        }

    def to_json(self, output_path: str | Path) -> Path:
        path = Path(output_path)
        payload = {
            "summary": self.summary(),
            "entries": [entry.to_dict() for entry in self.entries],
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return path

    @staticmethod
    def _as_datetime(value: date | datetime, end_of_day: bool) -> datetime:
        if isinstance(value, datetime):
            return value
        if end_of_day:
            return datetime.combine(value, datetime.max.time())
        return datetime.combine(value, datetime.min.time())
