from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PathsConfig:
    pcap_dir: Path = Path("./pcaps")
    hash_dir: Path = Path("./hashes")
    wordlist_dir: Path = Path("./wordlists")
    db_path: Path = Path("./data/bootsy.db")


@dataclass
class WordlistsConfig:
    extra: list[str] = field(default_factory=list)


@dataclass
class HashcatConfig:
    binary: str = "hashcat"
    potfile: Path = Path("~/.hashcat/hashcat.potfile")
    extra_flags: list[str] = field(default_factory=list)


@dataclass
class PwnagotchiConfig:
    default_host: str = "10.0.0.2"
    default_user: str = "pi"
    default_key: Path = Path("~/.ssh/id_rsa")
    remote_pcap_dir: str = "/root/handshakes"
    auto_audit_on_sync: bool = True


@dataclass
class AppConfig:
    paths: PathsConfig = field(default_factory=PathsConfig)
    wordlists: WordlistsConfig = field(default_factory=WordlistsConfig)
    hashcat: HashcatConfig = field(default_factory=HashcatConfig)
    pwnagotchi: PwnagotchiConfig = field(default_factory=PwnagotchiConfig)
    project_root: Path = field(default_factory=lambda: Path.cwd())


def load_config(path: Path | None = None) -> AppConfig:
    """Load config from TOML file. Missing sections/keys use defaults."""
    if path is None:
        path = Path("config.toml")

    project_root = path.resolve().parent

    if not path.exists():
        return AppConfig(project_root=project_root)

    with open(path, "rb") as f:
        raw = tomllib.load(f)

    paths_raw = raw.get("paths", {})
    paths = PathsConfig(
        pcap_dir=project_root / paths_raw.get("pcap_dir", "./pcaps"),
        hash_dir=project_root / paths_raw.get("hash_dir", "./hashes"),
        wordlist_dir=project_root / paths_raw.get("wordlist_dir", "./wordlists"),
        db_path=project_root / paths_raw.get("db_path", "./data/bootsy.db"),
    )

    wl_raw = raw.get("wordlists", {})
    wordlists = WordlistsConfig(extra=wl_raw.get("extra", []))

    hc_raw = raw.get("hashcat", {})
    hashcat = HashcatConfig(
        binary=hc_raw.get("binary", "hashcat"),
        potfile=Path(hc_raw.get("potfile", "~/.hashcat/hashcat.potfile")).expanduser(),
        extra_flags=hc_raw.get("extra_flags", []),
    )

    pw_raw = raw.get("pwnagotchi", {})
    pwnagotchi = PwnagotchiConfig(
        default_host=pw_raw.get("default_host", "10.0.0.2"),
        default_user=pw_raw.get("default_user", "pi"),
        default_key=Path(pw_raw.get("default_key", "~/.ssh/id_rsa")).expanduser(),
        remote_pcap_dir=pw_raw.get("remote_pcap_dir", "/root/handshakes"),
        auto_audit_on_sync=pw_raw.get("auto_audit_on_sync", True),
    )

    return AppConfig(
        paths=paths,
        wordlists=wordlists,
        hashcat=hashcat,
        pwnagotchi=pwnagotchi,
        project_root=project_root,
    )
