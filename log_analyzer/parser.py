from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, Iterator, Sequence

from .models import LogEntry


class LogParser:
    """Parse common .log formats into LogEntry objects."""

    DEFAULT_LEVELS = ("INFO", "ERROR", "WARNING")
    DEFAULT_PATTERNS = (
        re.compile(
            r"^\s*(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:,\d{3})?)"
            r"\s+(?:\[(?P<level_a>INFO|ERROR|WARNING)\]|(?P<level_b>INFO|ERROR|WARNING))"
            r"\s*(?:[-:])?\s*(?P<message>.*)$",
            re.IGNORECASE,
        ),
        re.compile(
            r"^\s*\[(?P<level_a>INFO|ERROR|WARNING)\]\s+"
            r"(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})"
            r"\s*(?:[-:])?\s*(?P<message>.*)$",
            re.IGNORECASE,
        ),
        re.compile(
            r"^\s*(?P<level_a>INFO|ERROR|WARNING)\s+"
            r"(?P<timestamp>\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}:\d{2})"
            r"\s*(?:[-:])?\s*(?P<message>.*)$",
            re.IGNORECASE,
        ),
    )
    TIMESTAMP_FORMATS = (
        "%Y-%m-%d %H:%M:%S,%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S,%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y/%m/%d %H:%M:%S",
    )

    def __init__(self, levels: Sequence[str] | None = None) -> None:
        self.levels = tuple(level.upper() for level in (levels or self.DEFAULT_LEVELS))

    def parse_file(self, path: str | Path) -> list[LogEntry]:
        log_path = Path(path)
        with log_path.open("r", encoding="utf-8", errors="replace") as handle:
            return list(self.parse_lines(handle))

    def parse_lines(self, lines: Iterable[str]) -> Iterator[LogEntry]:
        for line_number, raw_line in enumerate(lines, start=1):
            entry = self.parse_line(raw_line.rstrip("\n"), line_number)
            if entry is not None:
                yield entry

    def parse_line(self, raw_line: str, line_number: int) -> LogEntry | None:
        for pattern in self.DEFAULT_PATTERNS:
            match = pattern.match(raw_line)
            if not match:
                continue
            level = (match.groupdict().get("level_a") or match.groupdict().get("level_b") or "").upper()
            if level not in self.levels:
                return None
            return LogEntry(
                timestamp=self._parse_timestamp(match.group("timestamp")),
                level=level,
                message=match.group("message").strip(),
                raw_line=raw_line,
                line_number=line_number,
            )
        return None

    def _parse_timestamp(self, value: str) -> datetime | None:
        normalized = value.replace("T", " ")
        for timestamp_format in self.TIMESTAMP_FORMATS:
            try:
                return datetime.strptime(normalized, timestamp_format)
            except ValueError:
                continue
        return None
