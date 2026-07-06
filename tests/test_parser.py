import unittest
from datetime import date

from log_analyzer import LogAnalyzer, LogParser


class LogParserTests(unittest.TestCase):
    def test_parser_supports_common_formats_and_skips_malformed_lines(self):
        lines = [
            "2026-07-06 09:00:01 INFO Application started",
            "2026-07-06 09:01:12 WARNING Cache miss",
            "2026-07-06 09:02:44 ERROR Database failed",
            "not a valid log line",
            "[INFO] 2026-07-06 09:03:10 - Health check passed",
            "ERROR 2026/07/06 09:05:00 - Database failed",
        ]

        entries = list(LogParser().parse_lines(lines))

        self.assertEqual(len(entries), 5)
        self.assertEqual(entries[0].level, "INFO")
        self.assertEqual(entries[1].level, "WARNING")
        self.assertEqual(entries[2].level, "ERROR")
        self.assertEqual(entries[-1].message, "Database failed")

    def test_analyzer_counts_summary_and_filters(self):
        entries = list(
            LogParser().parse_lines(
                [
                    "2026-07-06 09:00:01 INFO Application started",
                    "2026-07-06 09:02:44 ERROR Database failed",
                    "2026-07-07 09:02:44 ERROR Database failed",
                    "2026-07-07 09:05:44 WARNING Queue depth high",
                ]
            )
        )
        analyzer = LogAnalyzer(entries)

        self.assertEqual(analyzer.count_by_level(), {"INFO": 1, "WARNING": 1, "ERROR": 2})
        self.assertEqual(analyzer.summary()["common_errors"], [{"message": "Database failed", "count": 2}])

        filtered = analyzer.filter(keyword="database", start_date=date(2026, 7, 7), levels=["ERROR"])

        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].line_number, 3)


if __name__ == "__main__":
    unittest.main()
