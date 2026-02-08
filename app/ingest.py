from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from .config import GITA_JSON_PATH


REQUIRED_KEYS = {"chapter", "verse", "translation", "source"}


def _validate_row(row: dict[str, Any]) -> None:
    missing = REQUIRED_KEYS - set(row.keys())
    if missing:
        raise ValueError(f"Missing required keys: {sorted(missing)}")


def load_json(path: Path | None = None) -> Iterable[dict[str, Any]]:
    path = path or GITA_JSON_PATH
    if not path.exists():
        raise FileNotFoundError(f"Source JSON not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Gita JSON must be a list of verse objects.")
    for row in data:
        if not isinstance(row, dict):
            raise ValueError("Each verse entry must be an object.")
        _validate_row(row)
        yield row


def upsert_verses(conn, rows: Iterable[dict[str, Any]]) -> int:
    cursor = conn.cursor()
    count = 0
    for row in rows:
        cursor.execute(
            """
            INSERT INTO verses (
                chapter,
                verse,
                sanskrit,
                translation,
                commentary,
                source,
                source_url,
                license
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(chapter, verse, source) DO UPDATE SET
                sanskrit=excluded.sanskrit,
                translation=excluded.translation,
                commentary=excluded.commentary,
                source_url=excluded.source_url,
                license=excluded.license
            """,
            (
                row.get("chapter"),
                row.get("verse"),
                row.get("sanskrit"),
                row.get("translation"),
                row.get("commentary"),
                row.get("source"),
                row.get("source_url"),
                row.get("license"),
            ),
        )
        count += 1
    conn.commit()
    return count
