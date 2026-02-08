from __future__ import annotations

import sqlite3
from typing import Iterable

from .config import DB_PATH


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    statements: Iterable[str] = [
        """
        CREATE TABLE IF NOT EXISTS verses (
            id INTEGER PRIMARY KEY,
            chapter INTEGER NOT NULL,
            verse INTEGER NOT NULL,
            sanskrit TEXT,
            translation TEXT,
            commentary TEXT,
            source TEXT,
            source_url TEXT,
            license TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE UNIQUE INDEX IF NOT EXISTS verses_unique_idx
        ON verses (chapter, verse, source)
        """,
        """
        CREATE TABLE IF NOT EXISTS quote_of_day (
            date TEXT PRIMARY KEY,
            verse_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (verse_id) REFERENCES verses(id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            email TEXT UNIQUE,
            timezone TEXT,
            language TEXT,
            notifications_enabled INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            quote_date TEXT NOT NULL,
            status TEXT NOT NULL,
            sent_at TEXT,
            error TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """,
    ]
    cursor = conn.cursor()
    for stmt in statements:
        cursor.execute(stmt)
    conn.commit()
