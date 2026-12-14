"""SQLite schema for the lab. One file, no migrations framework: this is
a demonstration, not a product. See the README's Limitations section."""

from __future__ import annotations

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS crm_members (
    external_id TEXT PRIMARY KEY,
    email TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    status TEXT NOT NULL,
    version INTEGER NOT NULL,
    modified_at TEXT NOT NULL,
    eligibility_dirty INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS downstream_members (
    external_id TEXT PRIMARY KEY,
    email TEXT NOT NULL,
    billing_status TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    source_version INTEGER NOT NULL
);

-- Unlinked legacy downstream rows (external_id IS NULL) break the
-- PRIMARY KEY uniqueness for NULL in SQLite (NULL != NULL), which is
-- exactly the behavior this lab wants: more than one legacy row with
-- a NULL external_id and the same email is allowed to exist, and
-- identity.py is what decides whether that is safely resolvable.

CREATE TABLE IF NOT EXISTS processed_events (
    idempotency_key TEXT PRIMARY KEY,
    external_id TEXT NOT NULL,
    applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sync_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    correlation_id TEXT NOT NULL,
    external_id TEXT,
    outcome TEXT NOT NULL,
    attempts INTEGER NOT NULL,
    detail TEXT,
    logged_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS quarantine (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    external_id TEXT,
    reason TEXT NOT NULL,
    raw_value TEXT,
    quarantined_at TEXT NOT NULL,
    resolved INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sync_cursor (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    last_modified_at TEXT NOT NULL,
    last_tie_breaker TEXT NOT NULL
);
"""


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def reset_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        DROP TABLE IF EXISTS crm_members;
        DROP TABLE IF EXISTS downstream_members;
        DROP TABLE IF EXISTS processed_events;
        DROP TABLE IF EXISTS sync_log;
        DROP TABLE IF EXISTS quarantine;
        DROP TABLE IF EXISTS sync_cursor;
        """
    )
    init_schema(conn)


def get_cursor(conn: sqlite3.Connection) -> tuple[str, str]:
    row = conn.execute(
        "SELECT last_modified_at, last_tie_breaker FROM sync_cursor WHERE id = 1"
    ).fetchone()
    if row is None:
        return ("1970-01-01T00:00:00Z", "")
    return (row["last_modified_at"], row["last_tie_breaker"])


def set_cursor(conn: sqlite3.Connection, modified_at: str, tie_breaker: str) -> None:
    conn.execute(
        """
        INSERT INTO sync_cursor (id, last_modified_at, last_tie_breaker)
        VALUES (1, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            last_modified_at = excluded.last_modified_at,
            last_tie_breaker = excluded.last_tie_breaker
        """,
        (modified_at, tie_breaker),
    )
