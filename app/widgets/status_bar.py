from __future__ import annotations

from pathlib import Path

from textual.app import ComposeResult
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static

from app.db import get_pcap_summary


class StatusBar(Widget):
    """Bottom status bar showing pcap counts and active job info."""

    DEFAULT_CSS = """
    StatusBar {
        dock: bottom;
        height: 1;
        background: $accent;
        color: $text;
        padding: 0 1;
    }
    StatusBar Static {
        width: 1fr;
    }
    """

    active_job: reactive[str] = reactive("")

    def __init__(self, db_path: Path, **kwargs) -> None:
        super().__init__(**kwargs)
        self.db_path = db_path

    def compose(self) -> ComposeResult:
        yield Static("", id="status-text")

    def on_mount(self) -> None:
        self.refresh_counts()

    def refresh_counts(self) -> None:
        """Update the status bar with current pcap counts."""
        summary = get_pcap_summary(self.db_path)
        total = summary.get("total", 0)
        crackable = summary.get("crackable", 0)
        partial = summary.get("partial", 0)
        empty = summary.get("empty", 0)

        parts = [f"PCAPs: {total}"]
        if total > 0:
            parts.append(f"crackable: {crackable} | partial: {partial} | empty: {empty}")

        if self.active_job:
            parts.append(f"Job: {self.active_job}")

        text = "  |  ".join(parts)
        self.query_one("#status-text", Static).update(text)

    def watch_active_job(self, value: str) -> None:
        self.refresh_counts()
