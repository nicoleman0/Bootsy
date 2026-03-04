from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.widget import Widget
from textual.widgets import DataTable, Static

from app.config import AppConfig


class CredsLogPane(Widget):
    """Cracked credentials viewer pane."""

    BINDINGS = [
        Binding("x", "export", "Export CSV"),
        Binding("slash", "filter", "Filter"),
        Binding("d", "delete", "Delete"),
    ]

    DEFAULT_CSS = """
    CredsLogPane {
        height: 1fr;
    }
    """

    def __init__(self, config: AppConfig, **kwargs) -> None:
        super().__init__(**kwargs)
        self.config = config

    def compose(self) -> ComposeResult:
        with Vertical():
            yield DataTable(id="creds-table")
            yield Static("x=Export CSV  /=Filter  d=Delete", id="creds-hints")

    def on_mount(self) -> None:
        table = self.query_one("#creds-table", DataTable)
        table.add_columns("ESSID", "BSSID", "Password", "Cracked At", "Wordlist")
        self._load_creds()

    def _load_creds(self) -> None:
        """Load credentials from DB into the table."""
        # TODO

    def action_export(self) -> None:
        """Export visible rows to CSV."""
        # TODO

    def action_filter(self) -> None:
        """Open filter input."""
        # TODO

    def action_delete(self) -> None:
        """Delete selected credential with confirmation."""
        # TODO
