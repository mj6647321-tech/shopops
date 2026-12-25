import pytest
from app import app


@pytest.fixture
def client():
    return app.test_client()


def test_health(client):
    assert client.get("/health").status_code == 200


def test_products_are_seeded(client):
    assert len(client.get("/products").get_json()) == 5


def test_reserve_reduces_stock(client):
    before = client.get("/products/1").get_json()["stock"]
    r = client.post("/products/1/reserve", json={"quantity": 3})
    assert r.status_code == 200
    assert r.get_json()["stock"] == before - 3


def test_out_of_stock(client):
    assert client.post("/products/5/reserve", json={"quantity": 1}).status_code == 409


@pytest.mark.parametrize("quantity", [0, -1, "2", None, True])
def test_invalid_quantity(client, quantity):
    assert client.post("/products/1/reserve", json={"quantity": quantity}).status_code == 400


def test_unknown_product(client):
    assert client.get("/products/999").status_code == 404
    assert client.post("/products/999/reserve", json={"quantity": 1}).status_code == 404
