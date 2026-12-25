import pytest
from app import app


@pytest.fixture
def client():
    return app.test_client()


def test_health(client):
    assert client.get("/health").get_json()["status"] == "ok"


def test_create_and_get_user(client):
    r = client.post("/users", json={"name": "Ayesha", "email": "ayesha@example.com"})
    assert r.status_code == 201
    assert client.get(f"/users/{r.get_json()['id']}").get_json()["name"] == "Ayesha"


@pytest.mark.parametrize("body", [{}, {"name": "x"}, {"name": "x", "email": "bad"}])
def test_invalid_user_rejected(client, body):
    assert client.post("/users", json=body).status_code == 400


def test_duplicate_email_rejected(client):
    body = {"name": "Ali", "email": "ali@example.com"}
    assert client.post("/users", json=body).status_code == 201
    assert client.post("/users", json=body).status_code == 409


def test_unknown_user(client):
    assert client.get("/users/99999").status_code == 404


def test_metrics_exposed(client):
    client.get("/users")
    assert b"http_requests_total" in client.get("/metrics").data
