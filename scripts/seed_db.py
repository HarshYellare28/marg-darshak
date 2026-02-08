from __future__ import annotations

import argparse
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.config import GITA_JSON_PATH
from app.db import connect, init_db
from app.ingest import load_json, upsert_verses


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the Gita database from JSON.")
    parser.add_argument(
        "--path",
        type=str,
        default=str(GITA_JSON_PATH),
        help="Path to JSON file containing verses.",
    )
    args = parser.parse_args()

    with connect() as conn:
        init_db(conn)
        rows = load_json(path=Path(args.path))
        count = upsert_verses(conn, rows)
    print(f"Loaded {count} verses.")


if __name__ == "__main__":
    main()
