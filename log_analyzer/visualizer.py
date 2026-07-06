from __future__ import annotations

from collections import Counter
import os
from pathlib import Path

from .models import LogEntry


class LogVisualizer:
    """Create matplotlib charts from parsed log entries."""

    def __init__(self, entries: list[LogEntry]) -> None:
        self.entries = entries

    def save_level_bar_chart(self, output_path: str | Path) -> Path:
        self._configure_matplotlib()
        import matplotlib.pyplot as plt

        path = Path(output_path)
        counts = Counter(entry.level for entry in self.entries)
        levels = ["INFO", "WARNING", "ERROR"]
        values = [counts.get(level, 0) for level in levels]

        path.parent.mkdir(parents=True, exist_ok=True)
        plt.figure(figsize=(8, 5))
        plt.bar(levels, values, color=["#2f80ed", "#f2c94c", "#eb5757"])
        plt.title("Log Entries by Level")
        plt.xlabel("Level")
        plt.ylabel("Entries")
        plt.tight_layout()
        plt.savefig(path)
        plt.close()
        return path

    def save_timeline_chart(self, output_path: str | Path) -> Path:
        self._configure_matplotlib()
        import matplotlib.pyplot as plt

        path = Path(output_path)
        dated_entries = [entry for entry in self.entries if entry.timestamp]
        buckets = Counter(entry.timestamp.strftime("%Y-%m-%d %H:00") for entry in dated_entries)
        labels = sorted(buckets)
        values = [buckets[label] for label in labels]

        path.parent.mkdir(parents=True, exist_ok=True)
        plt.figure(figsize=(10, 5))
        plt.plot(labels, values, marker="o", color="#27ae60")
        plt.title("Log Frequency Timeline")
        plt.xlabel("Hour")
        plt.ylabel("Entries")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(path)
        plt.close()
        return path

    @staticmethod
    def _configure_matplotlib() -> None:
        cache_dir = Path.cwd() / ".matplotlib"
        cache_dir.mkdir(exist_ok=True)
        os.environ.setdefault("MPLCONFIGDIR", str(cache_dir))
        import matplotlib

        matplotlib.use("Agg")
