from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widget import Widget
from textual.widgets import Button, Label, RichLog, Select, Static

from app.config import AppConfig

ATTACK_MODES = [
    ("Straight (wordlist)", 0),
    ("Combination", 1),
    ("Brute-force / mask", 3),
    ("Wordlist + mask", 6),
]


class HashcatPane(Widget):
    """Hashcat job configuration and live output pane."""

    DEFAULT_CSS = """
    HashcatPane {
        height: 1fr;
    }
    #hashcat-form {
        height: auto;
        padding: 1;
    }
    #hashcat-form Horizontal {
        height: auto;
        margin-bottom: 1;
    }
    #hashcat-form Label {
        width: 14;
        padding-top: 1;
    }
    #hashcat-form Select {
        width: 1fr;
    }
    #hashcat-buttons {
        height: 3;
        margin: 1 0;
    }
    #hashcat-output {
        height: 1fr;
        border: solid $accent;
    }
    """

    def __init__(self, config: AppConfig, **kwargs) -> None:
        super().__init__(**kwargs)
        self.config = config

    def compose(self) -> ComposeResult:
        with Vertical():
            with Vertical(id="hashcat-form"):
                with Horizontal():
                    yield Label("Hashfile:")
                    yield Select([], id="hashfile-select", prompt="Select hashfile")
                with Horizontal():
                    yield Label("Attack mode:")
                    yield Select(
                        [(label, val) for label, val in ATTACK_MODES],
                        id="attack-mode-select",
                        value=0,
                    )
                with Horizontal():
                    yield Label("Wordlist:")
                    yield Select([], id="wordlist-select", prompt="Select wordlist")
                with Horizontal(id="hashcat-buttons"):
                    yield Button("Start", variant="success", id="btn-start")
                    yield Button("Stop", variant="error", id="btn-stop", disabled=True)
            yield Static("Output:", classes="section-label")
            yield RichLog(id="hashcat-output", highlight=True, markup=True)

    def on_mount(self) -> None:
        self._refresh_hashfiles()
        self._refresh_wordlists()

    def _refresh_hashfiles(self) -> None:
        """Populate hashfile dropdown from hash_dir."""
        hash_dir = self.config.paths.hash_dir
        files = sorted(hash_dir.glob("*.22000")) if hash_dir.exists() else []
        select = self.query_one("#hashfile-select", Select)
        select.set_options([(f.name, str(f)) for f in files])

    def _refresh_wordlists(self) -> None:
        """Populate wordlist dropdown from wordlist_dir + extra paths."""
        options: list[tuple[str, str]] = []
        wl_dir = self.config.paths.wordlist_dir
        if wl_dir.exists():
            for f in sorted(wl_dir.iterdir()):
                if f.is_file():
                    options.append((f.name, str(f)))
        from pathlib import Path
        for extra in self.config.wordlists.extra:
            p = Path(extra)
            if p.exists():
                options.append((p.name, str(p)))
        select = self.query_one("#wordlist-select", Select)
        select.set_options(options)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-start":
            self._start_job()
        elif event.button.id == "btn-stop":
            self._stop_job()

    def _start_job(self) -> None:
        """Start a hashcat cracking job."""
        # TODO

    def _stop_job(self) -> None:
        """Stop the running hashcat job."""
        # TODO
