from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widget import Widget
from textual.widgets import Button, Input, Label, Log, RadioButton, RadioSet, Static

from app.config import AppConfig


class SyncPane(Widget):
    """Pwnagotchi sync / local import pane."""

    DEFAULT_CSS = """
    SyncPane {
        height: 1fr;
    }
    #sync-form {
        height: auto;
        padding: 1;
    }
    #sync-form Horizontal {
        height: auto;
        margin-bottom: 1;
    }
    #sync-form Label {
        width: 16;
        padding-top: 1;
    }
    #sync-form Input {
        width: 1fr;
    }
    #sync-output {
        height: 1fr;
        border: solid $accent;
    }
    """

    def __init__(self, config: AppConfig, **kwargs) -> None:
        super().__init__(**kwargs)
        self.config = config

    def compose(self) -> ComposeResult:
        with Vertical():
            with Vertical(id="sync-form"):
                yield Static("Sync Mode", classes="section-label")
                yield RadioSet(
                    RadioButton("SSH (Pwnagotchi)", value=True, id="mode-ssh"),
                    RadioButton("Local directory", id="mode-local"),
                    id="sync-mode",
                )

                yield Static("SSH Settings", id="ssh-header", classes="section-label")
                with Horizontal(id="ssh-fields"):
                    with Vertical():
                        with Horizontal():
                            yield Label("Host:")
                            yield Input(
                                value=self.config.pwnagotchi.default_host,
                                id="ssh-host",
                            )
                        with Horizontal():
                            yield Label("Port:")
                            yield Input(value="22", id="ssh-port")
                        with Horizontal():
                            yield Label("Username:")
                            yield Input(
                                value=self.config.pwnagotchi.default_user,
                                id="ssh-user",
                            )
                        with Horizontal():
                            yield Label("Key file:")
                            yield Input(
                                value=str(self.config.pwnagotchi.default_key),
                                id="ssh-key",
                            )
                        with Horizontal():
                            yield Label("Remote dir:")
                            yield Input(
                                value=self.config.pwnagotchi.remote_pcap_dir,
                                id="ssh-remote-dir",
                            )

                yield Static("Local Settings", id="local-header", classes="section-label")
                with Horizontal(id="local-fields"):
                    yield Label("Source dir:")
                    yield Input(placeholder="/path/to/pcaps", id="local-source-dir")

                yield Button("Sync", variant="primary", id="btn-sync")

            yield Static("Output:", classes="section-label")
            yield Log(id="sync-output", highlight=True)

    def on_mount(self) -> None:
        self._update_field_visibility()

    def on_radio_set_changed(self, event: RadioSet.Changed) -> None:
        self._update_field_visibility()

    def _update_field_visibility(self) -> None:
        """Show/hide SSH vs local fields based on mode selection."""
        ssh_mode = self.query_one("#mode-ssh", RadioButton).value
        self.query_one("#ssh-header").display = ssh_mode
        self.query_one("#ssh-fields").display = ssh_mode
        self.query_one("#local-header").display = not ssh_mode
        self.query_one("#local-fields").display = not ssh_mode

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-sync":
            self._start_sync()

    def _start_sync(self) -> None:
        """Start sync operation."""
        # TODO
