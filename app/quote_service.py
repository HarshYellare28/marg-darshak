from __future__ import annotations

import datetime as dt
import sqlite3


def _today_iso() -> str:
    return dt.date.today().isoformat()


def get_or_create_quote_of_day(conn: sqlite3.Connection, date_iso: str | None = None) -> sqlite3.Row:
    date_iso = date_iso or _today_iso()
    cursor = conn.cursor()
    row = cursor.execute(
        "SELECT verse_id FROM quote_of_day WHERE date = ?",
        (date_iso,),
    ).fetchone()
    if row:
        verse_id = row["verse_id"]
    else:
        verse_row = cursor.execute(
            "SELECT id FROM verses ORDER BY RANDOM() LIMIT 1"
        ).fetchone()
        if not verse_row:
            raise RuntimeError("No verses available. Load data first.")
        verse_id = verse_row["id"]
        cursor.execute(
            "INSERT INTO quote_of_day (date, verse_id) VALUES (?, ?)",
            (date_iso, verse_id),
        )
        conn.commit()

    verse = cursor.execute(
        """
        SELECT id, chapter, verse, sanskrit, translation, commentary,
               source, source_url, license
        FROM verses
        WHERE id = ?
        """,
        (verse_id,),
    ).fetchone()
    if not verse:
        raise RuntimeError("Stored quote_of_day verse not found.")
    return verse
