import json
import os
import sqlite3
import tempfile

import pytest

from webhook_listener.db import init_db, insert_event


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test_events.db")


class TestInitDb:
    def test_creates_new_database(self, db_path):
        assert not os.path.exists(db_path)
        init_db(db_path)
        assert os.path.exists(db_path)

        conn = sqlite3.connect(db_path)
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='events'"
        )
        assert cursor.fetchone() is not None
        conn.close()

    def test_existing_database_not_modified(self, db_path):
        init_db(db_path)
        insert_event(db_path, {"eventType": "test", "createdDate": "2026-01-01"})

        # Re-init should not destroy data
        init_db(db_path)

        conn = sqlite3.connect(db_path)
        rows = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        conn.close()
        assert rows == 1


class TestInsertEvent:
    def test_full_payload(self, db_path):
        init_db(db_path)
        event = {
            "eventType": "workitem.updated",
            "resource": {"type": "workitem", "id": 42},
            "createdDate": "2026-03-13T10:00:00Z",
        }
        row_id = insert_event(db_path, event)
        assert row_id is not None

        conn = sqlite3.connect(db_path)
        row = conn.execute("SELECT * FROM events WHERE id = ?", (row_id,)).fetchone()
        conn.close()

        assert row[1] == "workitem.updated"  # event_type
        assert row[2] == "workitem"  # resource_type
        assert row[3] == "2026-03-13T10:00:00Z"  # created_date
        assert row[4] is not None  # received_at
        assert json.loads(row[5]) == event  # payload

    def test_missing_optional_fields(self, db_path):
        init_db(db_path)
        event = {"eventType": "build.complete"}
        row_id = insert_event(db_path, event)

        conn = sqlite3.connect(db_path)
        row = conn.execute("SELECT * FROM events WHERE id = ?", (row_id,)).fetchone()
        conn.close()

        assert row[1] == "build.complete"  # event_type
        assert row[2] is None  # resource_type
        assert row[3] is None  # created_date

    def test_completely_empty_payload(self, db_path):
        init_db(db_path)
        row_id = insert_event(db_path, {})

        conn = sqlite3.connect(db_path)
        row = conn.execute("SELECT * FROM events WHERE id = ?", (row_id,)).fetchone()
        conn.close()

        assert row[1] is None  # event_type
        assert row[5] == "{}"  # payload
