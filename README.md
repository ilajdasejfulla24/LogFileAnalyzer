# Log File Analyzer

An object-oriented Python program that parses `.log` files, summarizes log activity, exports JSON, and generates matplotlib visualizations.

## Features

- Parses common log formats with timestamps and `INFO`, `WARNING`, and `ERROR` levels.
- Skips malformed lines without crashing.
- Counts logs by level.
- Filters by keyword, date range, and level.
- Saves parsed entries and summary statistics to JSON.
- Reports total entries, first/last log timestamp, and most common errors.
- Generates bar charts or timeline charts with matplotlib.
- Includes a CLI for automation and a small Tkinter GUI for manual analysis.

## Supported Log Examples

```text
2026-07-06 09:00:01 INFO Application started
2026-07-06 09:01:12 WARNING Cache miss for user profile
2026-07-06 09:02:44 ERROR Database connection failed
[INFO] 2026-07-06 09:03:10 - Health check passed
ERROR 2026/07/06 09:05:00 - Database connection failed
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux, activate with:

```bash
source .venv/bin/activate
```

## CLI Usage

Run the analyzer against the included sample log:

```bash
python main.py sample_logs/app.log --json reports/summary.json --chart reports/levels.png
```

Filter by keyword and date:

```bash
python main.py sample_logs/app.log --keyword database --start-date 2026-07-06 --level ERROR
```

Create a timeline chart:

```bash
python main.py sample_logs/app.log --timeline --chart reports/timeline.png
```

## GUI Usage

```bash
python -m log_analyzer.gui
```

Use **Open Log** to load a file, then save a JSON report or chart from the toolbar.

## Example Output

The JSON report includes:

```json
{
  "summary": {
    "total_entries": 7,
    "counts_by_level": {
      "INFO": 3,
      "WARNING": 2,
      "ERROR": 2
    },
    "first_log": "2026-07-06T09:00:01",
    "last_log": "2026-07-06T11:30:15",
    "common_errors": [
      {
        "message": "Database connection failed",
        "count": 2
      }
    ]
  }
}
```

## Screenshot

After running the sample CLI command, the generated bar chart is saved to `reports/levels.png`.

![Generated bar chart](screenshots/levels.png)

## Tests

```bash
python -m unittest discover -s tests
```

The tests cover parser formats, malformed lines, level counting, summaries, keyword filtering, date filtering, and level filtering.

## Project Structure

```text
log-file-analyzer/
  log_analyzer/
    analyzer.py
    cli.py
    gui.py
    models.py
    parser.py
    visualizer.py
  sample_logs/
    app.log
  tests/
    test_parser.py
  main.py
  requirements.txt
```
