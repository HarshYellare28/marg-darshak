from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.db import connect, init_db
from app.notification_service import build_message, send_notification
from app.quote_service import get_or_create_quote_of_day


def main() -> None:
    today = dt.date.today().isoformat()
    with connect() as conn:
        init_db(conn)
        verse = get_or_create_quote_of_day(conn, today)
        users = conn.execute(
            "SELECT id, email, timezone, language FROM users WHERE notifications_enabled = 1"
        ).fetchall()
        if not users:
            print("No users with notifications enabled.")
            return

        message = build_message(dict(verse))
        cursor = conn.cursor()
        for user in users:
            try:
                send_notification(user, message)
                cursor.execute(
                    """
                    INSERT INTO notifications (user_id, quote_date, status, sent_at)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                    """,
                    (user["id"], today, "sent"),
                )
            except Exception as exc:  # pylint: disable=broad-except
                cursor.execute(
                    """
                    INSERT INTO notifications (user_id, quote_date, status, error)
                    VALUES (?, ?, ?, ?)
                    """,
                    (user["id"], today, "error", str(exc)),
                )
        conn.commit()


if __name__ == "__main__":
    main()
