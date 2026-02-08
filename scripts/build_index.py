from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.db import connect, init_db
from app.vector_store import upsert_verses


def main() -> None:
    with connect() as conn:
        init_db(conn)
        rows = conn.execute(
            """
            SELECT chapter, verse, sanskrit, translation, commentary, source, source_url, license
            FROM verses
            """
        ).fetchall()
        count = upsert_verses([dict(row) for row in rows])
    print(f"Indexed {count} passages into Chroma.")


if __name__ == "__main__":
    main()
