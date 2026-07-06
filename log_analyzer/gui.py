from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .analyzer import LogAnalyzer
from .parser import LogParser
from .visualizer import LogVisualizer


class LogAnalyzerGUI:
    """Small desktop GUI for manual log analysis."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Log File Analyzer")
        self.root.geometry("780x520")
        self.entries = []
        self._build()

    def _build(self) -> None:
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        toolbar = ttk.Frame(frame)
        toolbar.pack(fill=tk.X)
        ttk.Button(toolbar, text="Open Log", command=self.open_log).pack(side=tk.LEFT)
        ttk.Button(toolbar, text="Save JSON", command=self.save_json).pack(side=tk.LEFT, padx=8)
        ttk.Button(toolbar, text="Save Chart", command=self.save_chart).pack(side=tk.LEFT)

        self.summary = tk.StringVar(value="Open a .log file to begin.")
        ttk.Label(frame, textvariable=self.summary).pack(anchor=tk.W, pady=10)

        columns = ("line", "timestamp", "level", "message")
        self.table = ttk.Treeview(frame, columns=columns, show="headings")
        for column in columns:
            self.table.heading(column, text=column.title())
        self.table.column("line", width=60, anchor=tk.CENTER)
        self.table.column("timestamp", width=170)
        self.table.column("level", width=90, anchor=tk.CENTER)
        self.table.column("message", width=430)
        self.table.pack(fill=tk.BOTH, expand=True)

    def open_log(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Log files", "*.log"), ("All files", "*.*")])
        if not path:
            return
        self.entries = LogParser().parse_file(path)
        analyzer = LogAnalyzer(self.entries)
        summary = analyzer.summary()
        self.summary.set(f"{summary['total_entries']} entries | {summary['counts_by_level']}")
        self.table.delete(*self.table.get_children())
        for entry in self.entries:
            timestamp = entry.timestamp.isoformat(sep=" ") if entry.timestamp else ""
            self.table.insert("", tk.END, values=(entry.line_number, timestamp, entry.level, entry.message))

    def save_json(self) -> None:
        if not self.entries:
            messagebox.showinfo("No log loaded", "Open a log file first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if path:
            LogAnalyzer(self.entries).to_json(path)

    def save_chart(self) -> None:
        if not self.entries:
            messagebox.showinfo("No log loaded", "Open a log file first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if path:
            LogVisualizer(self.entries).save_level_bar_chart(Path(path))

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    LogAnalyzerGUI().run()


if __name__ == "__main__":
    main()
