import app as module
import requests


def test_home_page():
    r = module.app.test_client().get("/")
    assert r.status_code == 200
    assert b"ShopOps Store" in r.data


def test_unknown_resource():
    assert module.app.test_client().get("/api/secrets").status_code == 404


def test_backend_down(monkeypatch):
    def fail(*a, **k):
        raise requests.ConnectionError()
    monkeypatch.setattr(module.requests, "request", fail)
    assert module.app.test_client().get("/api/users").status_code == 503
