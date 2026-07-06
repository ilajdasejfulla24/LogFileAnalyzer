from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .analyzer import LogAnalyzer
from .parser import LogParser
from .visualizer import LogVisualizer


class LogAnalyzerCLI:
    """Command-line interface for automated log analysis."""

    def build_parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(description="Parse .log files and generate summaries.")
        parser.add_argument("log_file", help="Path to a .log file")
        parser.add_argument("--json", default="reports/summary.json", help="Output JSON path")
        parser.add_argument("--chart", default="reports/levels.png", help="Output chart image path")
        parser.add_argument("--timeline", action="store_true", help="Create a timeline chart instead of a bar chart")
        parser.add_argument("--keyword", help="Filter messages by keyword")
        parser.add_argument("--start-date", type=date.fromisoformat, help="Filter from YYYY-MM-DD")
        parser.add_argument("--end-date", type=date.fromisoformat, help="Filter through YYYY-MM-DD")
        parser.add_argument("--level", action="append", choices=["INFO", "WARNING", "ERROR"], help="Filter by level")
        return parser

    def run(self, argv: list[str] | None = None) -> int:
        args = self.build_parser().parse_args(argv)
        entries = LogParser().parse_file(args.log_file)
        analyzer = LogAnalyzer(entries)
        filtered_entries = analyzer.filter(
            keyword=args.keyword,
            start_date=args.start_date,
            end_date=args.end_date,
            levels=args.level,
        )
        filtered_analyzer = LogAnalyzer(filtered_entries)
        json_path = filtered_analyzer.to_json(args.json)

        visualizer = LogVisualizer(filtered_entries)
        chart_path = (
            visualizer.save_timeline_chart(args.chart)
            if args.timeline
            else visualizer.save_level_bar_chart(args.chart)
        )

        summary = filtered_analyzer.summary()
        print(f"Analyzed: {Path(args.log_file)}")
        print(f"Total entries: {summary['total_entries']}")
        print(f"Counts: {summary['counts_by_level']}")
        print(f"JSON saved: {json_path}")
        print(f"Chart saved: {chart_path}")
        return 0


def main() -> int:
    return LogAnalyzerCLI().run()


if __name__ == "__main__":
    raise SystemExit(main())
