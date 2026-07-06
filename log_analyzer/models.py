from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class LogEntry:
    """A normalized representation of one parsed log line."""

    timestamp: Optional[datetime]
    level: str
    message: str
    raw_line: str
    line_number: int

    def to_dict(self) -> dict:
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat() if self.timestamp else None
        return data
