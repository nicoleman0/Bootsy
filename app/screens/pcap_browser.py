from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.widget import Widget
from textual.widgets import DataTable, Static

from app.config import AppConfig


class PcapBrowserPane(Widget):
    """PCAP browser pane with audit table and actions."""

    BINDINGS = [
        Binding("r", "reaudit", "Re-audit"),
        Binding("e", "extract", "Extract hashes"),
        Binding("c", "crack", "Crack"),
        Binding("a", "audit_all", "Audit all"),
        Binding("s", "sync", "Sync"),
        Binding("slash", "filter", "Filter"),
    ]

    DEFAULT_CSS = """
    PcapBrowserPane {
        height: 1fr;
    }
    """

    def __init__(self, config: AppConfig, **kwargs) -> None:
        super().__init__(**kwargs)
        self.config = config

    def compose(self) -> ComposeResult:
        with Vertical():
            yield DataTable(id="pcap-table")
            yield Static("r=Re-audit  e=Extract  c=Crack  a=Audit all  s=Sync  /=Filter", id="pcap-hints")

    def on_mount(self) -> None:
        table = self.query_one("#pcap-table", DataTable)
        table.add_columns(
            "Filename", "Status", "EAPOL", "PMKID",
            "M1", "M2", "M3", "M4", "Hashfile", "Imported",
        )
        self._load_pcaps()

    def _load_pcaps(self) -> None:
        """Load pcap rows from DB into the table."""
        # TODO: query db and populate table

    def action_reaudit(self) -> None:
        """Re-audit the selected pcap."""
        # TODO

    def action_extract(self) -> None:
        """Extract hashes from the selected pcap."""
        # TODO

    def action_crack(self) -> None:
        """Send selected hashfile to the Hashcat pane."""
        # TODO

    def action_audit_all(self) -> None:
        """Audit all pcaps in the directory."""
        # TODO

    def action_sync(self) -> None:
        """Switch to the Sync tab."""
        # TODO

    def action_filter(self) -> None:
        """Open filter input."""
        # TODO
