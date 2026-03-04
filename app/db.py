from __future__ import annotations

import sqlite3
from pathlib import Path

_SCHEMA = """\
CREATE TABLE IF NOT EXISTS pcaps (
    id          INTEGER PRIMARY KEY,
    filename    TEXT UNIQUE NOT NULL,
    path        TEXT NOT NULL,
    status      TEXT NOT NULL,
    eapol_count INTEGER DEFAULT 0,
    pmkid_count INTEGER DEFAULT 0,
    m1 INTEGER, m2 INTEGER, m3 INTEGER, m4 INTEGER,
    hashfile    TEXT,
    audited_at  DATETIME,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS networks (
    id      INTEGER PRIMARY KEY,
    bssid   TEXT UNIQUE NOT NULL,
    essid   TEXT,
    seen_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS creds (
    id           INTEGER PRIMARY KEY,
    bssid        TEXT NOT NULL,
    essid        TEXT,
    password     TEXT NOT NULL,
    cracked_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    hashcat_mode INTEGER,
    wordlist     TEXT,
    pcap_id      INTEGER REFERENCES pcaps(id)
);

CREATE TABLE IF NOT EXISTS crack_jobs (
    id            INTEGER PRIMARY KEY,
    hashfile      TEXT NOT NULL,
    status        TEXT NOT NULL,
    attack_mode   INTEGER,
    wordlist      TEXT,
    rules         TEXT,
    started_at    DATETIME,
    finished_at   DATETIME,
    results_count INTEGER DEFAULT 0
);
"""


def get_connection(db_path: Path) -> sqlite3.Connection:
    """Open a connection with WAL mode and foreign keys enabled."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(db_path: Path | str) -> None:
    """Create tables if they don't exist. Creates parent dirs as needed."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection(db_path)
    try:
        conn.executescript(_SCHEMA)
        conn.commit()
    finally:
        conn.close()


def get_pcap_summary(db_path: Path) -> dict[str, int]:
    """Return pcap counts grouped by status for the status bar."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT status, COUNT(*) as cnt FROM pcaps GROUP BY status"
        ).fetchall()
        summary = {row["status"]: row["cnt"] for row in rows}
        summary["total"] = sum(summary.values())
        return summary
    finally:
        conn.close()
