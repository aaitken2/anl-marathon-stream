import json
import sqlite3
from datetime import datetime, timezone


def init_db(db_path: str) -> None:
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT,
            resource_type TEXT,
            created_date TEXT,
            received_at TEXT NOT NULL,
            payload TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def insert_event(db_path: str, event_data: dict) -> int:
    received_at = datetime.now(timezone.utc).isoformat()
    event_type = event_data.get("eventType")
    resource = event_data.get("resource") or {}
    resource_type = resource.get("type") if isinstance(resource, dict) else None
    created_date = event_data.get("createdDate")
    payload = json.dumps(event_data)

    conn = sqlite3.connect(db_path)
    cursor = conn.execute(
        """
        INSERT INTO events (event_type, resource_type, created_date, received_at, payload)
        VALUES (?, ?, ?, ?, ?)
        """,
        (event_type, resource_type, created_date, received_at, payload),
    )
    row_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return row_id
