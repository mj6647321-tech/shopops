import app as module
import pytest
import requests


class Reply:
    def __init__(self, status, body):
        self.status_code, self.body = status, body

    def json(self):
        return self.body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError()


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(module.requests, "get", lambda *a, **k: Reply(200, {"name": "Ayesha"}))
    monkeypatch.setattr(module.requests, "post",
                        lambda *a, **k: Reply(200, {"name": "Mouse", "price": 2500}))
    return module.app.test_client()


ORDER = {"user_id": 1, "product_id": 2, "quantity": 3}


def test_order_total(client):
    r = client.post("/orders", json=ORDER)
    assert r.status_code == 201
    assert r.get_json()["total"] == 7500
    assert client.get("/orders").get_json()[0]["user_name"] == "Ayesha"


def test_invalid_order(client):
    assert client.post("/orders", json={**ORDER, "quantity": 0}).status_code == 400


def test_unknown_user(client, monkeypatch):
    monkeypatch.setattr(module.requests, "get", lambda *a, **k: Reply(404, {}))
    assert client.post("/orders", json=ORDER).status_code == 404


def test_out_of_stock(client, monkeypatch):
    monkeypatch.setattr(module.requests, "post", lambda *a, **k: Reply(409, {"error": "not enough stock"}))
    assert client.post("/orders", json=ORDER).status_code == 409


def test_dependency_down(client, monkeypatch):
    def fail(*a, **k):
        raise requests.ConnectionError()
    monkeypatch.setattr(module.requests, "get", fail)
    assert client.post("/orders", json=ORDER).status_code == 503
