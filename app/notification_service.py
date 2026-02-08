from __future__ import annotations

import datetime as dt
import sqlite3


def build_message(verse: dict) -> str:
    lines = [
        f"Bhagavad Gita Quote of the Day ({dt.date.today().isoformat()}):",
        f"Chapter {verse['chapter']}, Verse {verse['verse']}",
        verse.get("translation") or "",
        verse.get("commentary") or "",
    ]
    return "\n".join(line for line in lines if line)


def send_notification(user: sqlite3.Row, message: str) -> None:
    # TODO: Integrate your provider here (email, SMS, push).
    # For now, we log to stdout to keep the flow testable.
    print(f"[notify] user={user['email']} message={message[:120]}...")
