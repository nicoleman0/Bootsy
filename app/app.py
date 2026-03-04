from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header, TabbedContent, TabPane

from app.config import AppConfig, load_config
from app.db import init_db
from app.screens import CredsLogPane, HashcatPane, PcapBrowserPane, SyncPane
from app.widgets import StatusBar


class BootsyApp(App):
    """Bootsy TUI - post-capture wifi cracking workflow."""

    TITLE = "Bootsy"
    SUB_TITLE = "Pwnagotchi pcap manager"

    CSS = """
    TabbedContent {
        height: 1fr;
    }
    TabPane {
        padding: 0;
    }
    .section-label {
        margin: 1 0 0 1;
        text-style: bold;
    }
    #pcap-hints, #creds-hints {
        dock: bottom;
        height: 1;
        background: $surface;
        color: $text-muted;
        padding: 0 1;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.config = load_config()
        self._ensure_dirs()
        init_db(self.config.paths.db_path)

    def _ensure_dirs(self) -> None:
        """Create data directories if they don't exist."""
        for d in (
            self.config.paths.pcap_dir,
            self.config.paths.hash_dir,
            self.config.paths.wordlist_dir,
            self.config.paths.db_path.parent,
        ):
            d.mkdir(parents=True, exist_ok=True)

    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent():
            with TabPane("PCAPs", id="tab-pcaps"):
                yield PcapBrowserPane(self.config)
            with TabPane("Hashcat", id="tab-hashcat"):
                yield HashcatPane(self.config)
            with TabPane("Creds", id="tab-creds"):
                yield CredsLogPane(self.config)
            with TabPane("Sync", id="tab-sync"):
                yield SyncPane(self.config)
        yield StatusBar(self.config.paths.db_path)
        yield Footer()
