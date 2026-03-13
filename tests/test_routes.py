import json
import sqlite3

import pytest

from webhook_listener.app import create_app


@pytest.fixture
def client(tmp_path):
    db_path = str(tmp_path / "test.db")
    app = create_app(db_path=db_path)
    app.config["TESTING"] = True
    with app.test_client() as client:
        client._db_path = db_path
        yield client


class TestWebhookEndpoint:
    def test_valid_payload_returns_200(self, client):
        payload = {
            "eventType": "workitem.created",
            "resource": {"type": "workitem"},
            "createdDate": "2026-03-13T12:00:00Z",
        }
        resp = client.post("/webhook", json=payload)
        assert resp.status_code == 200
        assert resp.get_json() == {"status": "ok"}

    def test_valid_payload_persisted(self, client):
        payload = {"eventType": "workitem.updated"}
        client.post("/webhook", json=payload)

        conn = sqlite3.connect(client._db_path)
        rows = conn.execute("SELECT event_type FROM events").fetchall()
        conn.close()
        assert len(rows) == 1
        assert rows[0][0] == "workitem.updated"

    def test_invalid_json_returns_400(self, client):
        resp = client.post(
            "/webhook", data="not json", content_type="application/json"
        )
        assert resp.status_code == 400
        assert resp.get_json() == {"error": "invalid JSON"}

    def test_empty_body_returns_400(self, client):
        resp = client.post("/webhook", data="", content_type="application/json")
        assert resp.status_code == 400
        assert resp.get_json() == {"error": "invalid JSON"}

    def test_get_returns_405(self, client):
        resp = client.get("/webhook")
        assert resp.status_code == 405


class TestHealthEndpoint:
    def test_health_returns_200(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.get_json() == {"status": "healthy"}
