from datetime import datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert body["project"] == "403"
    assert body["status"] == "running"


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["service"] == "403-cloud-api"
    assert datetime.fromisoformat(body["timestamp_utc"]).utcoffset() == timedelta(0)


def test_post_test_success():
    r = client.post(
        "/api/v1/test", json={"message": "Hello 403", "client_id": "week1-demo"}
    )
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert body["project"] == "403"
    assert body["received_message"] == "Hello 403"
    assert body["message"] == "Server received: Hello 403"
    assert body["received_client_id"] == "week1-demo"
    UUID(body["request_id"])  # raises if not a valid UUID
    ts = datetime.fromisoformat(body["server_time_utc"])
    assert ts.utcoffset() == timedelta(0)


def test_post_test_uses_default_message_and_null_client():
    r = client.post("/api/v1/test", json={})
    assert r.status_code == 200
    body = r.json()
    assert body["received_message"] == "Hello from 403"
    assert body["received_client_id"] is None


def test_request_ids_are_unique():
    ids = {client.post("/api/v1/test", json={"message": "x"}).json()["request_id"] for _ in range(3)}
    assert len(ids) == 3


@pytest.mark.parametrize(
    "payload",
    [
        {"message": ""},  # too short
        {"message": "   "},  # whitespace only
        {"message": "a" * 201},  # too long
        {"message": 123},  # wrong type
        {"message": "ok", "client_id": "c" * 101},  # client_id too long
    ],
)
def test_post_test_invalid_input_returns_422(payload):
    r = client.post("/api/v1/test", json=payload)
    assert r.status_code == 422


def test_post_test_malformed_json_returns_422():
    r = client.post(
        "/api/v1/test", content="{not json", headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 422


def test_wrong_method_returns_405():
    assert client.get("/api/v1/test").status_code == 405


def test_unknown_route_returns_404():
    assert client.get("/nope").status_code == 404
