# CLAUDE.md - Bootsy

A Python + Textual TUI for managing the post-capture wifi cracking workflow:
sync pcaps from Pwnagotchi (SSH or local), audit them, extract hashes,
run hashcat, and store cracked credentials.

---

## Commands

```bash
# Run the app
python main.py

# Install dependencies
pip install -r requirements.txt

# Init DB manually (also runs on first launch)
python -c "from app.db import init_db; init_db('data/bootsy.db')"
```

---

## External Tool Dependencies

Must be installed and on PATH:

- `hcxpcapngtool` - pcap auditing and hash extraction
- `hashcat` - password cracking

The TUI requires no root. Document any permission issues with pcap files
owned by root in README.

---

## Tech Stack

| Component | Choice | Notes |
|---|---|---|
| TUI framework | `textual>=0.70.0` | Async, good widget set - pin this version |
| DB | `sqlite3` (stdlib) | Cracked creds + pcap audit log |
| Pcap processing | `asyncio.subprocess` → `hcxpcapngtool` | Wrap existing tool |
| Cracking | `asyncio.subprocess` → `hashcat` | Parse `--machine-readable` output |
| SSH sync | `paramiko` | Preferred over rsync for status feedback |
| Config | `tomllib` (stdlib 3.11+) or `tomli` | Single `config.toml` |

---

## Directory Layout

```
bootsy/
├── main.py                  # Entry point, launches Textual app
├── config.toml              # User config (paths, SSH creds, wordlists)
├── CLAUDE.md
├── data/
│   └── bootsy.db            # SQLite database
├── pcaps/                   # Default local pcap storage
├── hashes/                  # Extracted .22000 hashfiles
├── wordlists/               # Wordlist storage (rockyou etc.)
├── app/
│   ├── __init__.py
│   ├── app.py               # Main Textual App class, screen routing
│   ├── db.py                # All SQLite logic (init, queries, inserts)
│   ├── pcap_audit.py        # hcxpcapngtool wrapper, mirrors bash script logic
│   ├── hashcat.py           # hashcat wrapper, job management, output parsing
│   ├── sync.py              # Pwnagotchi SSH sync + local directory import
│   ├── screens/
│   │   ├── __init__.py
│   │   ├── pcap_browser.py  # Screen 1: pcap table + actions
│   │   ├── hashcat_panel.py # Screen 2: crack job config + live output
│   │   ├── creds_log.py     # Screen 3: cracked credentials viewer
│   │   └── sync_panel.py    # Screen 4: Pwnagotchi sync / local import
│   └── widgets/
│       ├── __init__.py
│       ├── status_bar.py    # Bottom bar: active job, counts
│       └── confirm_modal.py # Reusable confirm dialog
└── requirements.txt
```

---

## Database Schema

### `pcaps`
```sql
CREATE TABLE pcaps (
    id          INTEGER PRIMARY KEY,
    filename    TEXT UNIQUE NOT NULL,
    path        TEXT NOT NULL,
    status      TEXT NOT NULL,  -- 'crackable' | 'partial' | 'empty'
    eapol_count INTEGER DEFAULT 0,
    pmkid_count INTEGER DEFAULT 0,
    m1 INTEGER, m2 INTEGER, m3 INTEGER, m4 INTEGER,
    hashfile    TEXT,            -- path to extracted .22000, if any
    audited_at  DATETIME,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### `networks`
```sql
CREATE TABLE networks (
    id      INTEGER PRIMARY KEY,
    bssid   TEXT UNIQUE NOT NULL,
    essid   TEXT,
    seen_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### `creds`
```sql
CREATE TABLE creds (
    id           INTEGER PRIMARY KEY,
    bssid        TEXT NOT NULL,
    essid        TEXT,
    password     TEXT NOT NULL,
    cracked_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    hashcat_mode INTEGER,
    wordlist     TEXT,
    pcap_id      INTEGER REFERENCES pcaps(id)
);
```

### `crack_jobs`
```sql
CREATE TABLE crack_jobs (
    id            INTEGER PRIMARY KEY,
    hashfile      TEXT NOT NULL,
    status        TEXT NOT NULL,  -- 'running' | 'done' | 'exhausted' | 'failed'
    attack_mode   INTEGER,        -- hashcat -a value
    wordlist      TEXT,
    rules         TEXT,
    started_at    DATETIME,
    finished_at   DATETIME,
    results_count INTEGER DEFAULT 0
);
```

---

## Module Responsibilities

### `app/pcap_audit.py`
- `audit_pcap(path) -> dict` — runs hcxpcapngtool, returns parsed stats
- `extract_hashes(path, output_dir) -> str | None` — writes .22000, returns path
- `audit_directory(dir_path) -> list[dict]` — batch audit, upserts to `pcaps` table

### `app/hashcat.py`
- `build_command(hashfile, mode, wordlist, rules) -> list[str]`
- `run_job(job_id, command) -> AsyncGenerator` — streams hashcat output
- `parse_status_line(line) -> dict` — parse `--machine-readable` status updates
- `parse_potfile(potfile_path, hashfile) -> list[dict]` — extract cracked creds after job

### `app/sync.py`
- `ssh_sync(host, user, key_path, remote_dir, local_dir) -> SyncResult`
- `local_import(source_dir, dest_dir) -> SyncResult` — copy + deduplicate pcaps
- `SyncResult` dataclass: `new_files`, `duplicates`, `errors`

### `app/db.py`
- `init_db(path)` — create tables if not exists
- CRUD functions for each table, no ORM
- `get_pcap_summary() -> dict` — counts by status for status bar

---

## Screens

Navigation via tab bar across the top. Four screens.

### Screen 1: PCAP Browser (`pcap_browser.py`)
**Widgets:** `DataTable`, action buttons, filter bar

**Columns:** Filename | Status | EAPOL | PMKID | M1-M4 | Hashfile | Imported

**Key bindings:**
- `r` — re-audit selected row
- `e` — extract hashes from selected pcap
- `c` — send hashfile to crack panel (switches screen)
- `a` — audit all / re-audit all
- `s` — go to sync panel
- `/` — filter by ESSID or filename
- `Enter` — show detail modal for selected pcap

**Behavior:**
- On load: populate from DB, not disk (fast)
- Audit runs async, updates rows live

### Screen 2: Hashcat Panel (`hashcat_panel.py`)
**Widgets:** `Select` (hashfile), `Select` (attack mode), `Select` (wordlist),
`Input` (rules file, optional), `Button` (Start/Stop), `RichLog` (live output),
progress bar

**Attack modes exposed:**
- 0 — Straight (wordlist)
- 1 — Combination
- 3 — Brute-force / mask
- 6 — Wordlist + mask

**Behavior:**
- Wordlist dropdown auto-populated from `wordlists/` dir + config extra paths
- hashcat launched with `--machine-readable --status --status-timer=3`
- On completion: parse potfile, write to `creds` table, show count of new creds

### Screen 3: Creds Log (`creds_log.py`)
**Widgets:** `DataTable`, export button, filter bar

**Columns:** ESSID | BSSID | Password | Cracked At | Wordlist Used

**Key bindings:**
- `x` — export visible rows to CSV
- `/` — filter
- `d` — delete row (with confirm modal)

### Screen 4: Sync Panel (`sync_panel.py`)
**Widgets:** mode toggle (SSH / Local), conditional form fields,
`Button` (Sync), `Log` (output), post-sync summary

**SSH mode fields:** Host, Port, Username, Key file path, Remote pcap dir

**Local mode fields:** Source directory path

**Behavior:**
- SSH: paramiko, list remote pcaps, compare against DB, download new files
- Local: copy new pcaps into `pcaps/`, skip duplicates by filename+size
- Optionally auto-triggers audit on new files after sync (see config)

---

## `config.toml`

```toml
[paths]
pcap_dir     = "./pcaps"
hash_dir     = "./hashes"
wordlist_dir = "./wordlists"
db_path      = "./data/bootsy.db"

[wordlists]
# Paths outside wordlist_dir to also include in the dropdown
extra = [
    "/usr/share/wordlists/rockyou.txt"
]

[hashcat]
binary      = "hashcat"
potfile     = "~/.hashcat/hashcat.potfile"
extra_flags = []

[pwnagotchi]
default_host       = "10.0.0.2"
default_user       = "pi"
default_key        = "~/.ssh/id_rsa"
remote_pcap_dir    = "/root/handshakes"
auto_audit_on_sync = true
```

---

## Implementation Rules

1. **Async is mandatory.** All `hcxpcapngtool` and `hashcat` calls must use
   `asyncio.create_subprocess_exec`. Never `subprocess.run()` from the Textual
   main thread - it freezes the UI.

2. **Textual workers.** Wrap long-running tasks in `@work`. Use
   `self.post_message()` to communicate results back to the UI from workers.

3. **DB writes from async context.** Use `asyncio.to_thread` for sqlite3 writes
   inside async workers. Reads are fine on the main thread.

4. **hcxpcapngtool output is fragile.** Port the grep logic from the bash
   script using the `re` module. Add a raw output fallback log so users can
   see what happened if parsing fails.

5. **potfile is the source of truth.** After every hashcat job, re-parse
   `~/.hashcat/hashcat.potfile` filtered to hashes from the current hashfile.
   Do not rely solely on stdout.

6. **Deduplication.** Check by filename AND file size. Pwnagotchi reuses
   filenames when a network is seen again.

7. **No ORM.** Raw `sqlite3` only. All queries in `app/db.py`.

8. **Type hints on all function signatures.** Use dataclasses for structured
   return values (`SyncResult`, audit result dicts, etc.).

9. **Keep screens thin.** Business logic belongs in `pcap_audit.py`,
   `hashcat.py`, `sync.py`, `db.py`. Screens handle UI only.
