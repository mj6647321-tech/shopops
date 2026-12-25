import os

import requests
from flask import Flask, jsonify, request
from sqlalchemy import String, select
from sqlalchemy.orm import Mapped, mapped_column

import metrics
from db import Base, Session, init_db

USER_URL = os.getenv("USER_SERVICE_URL", "http://user-service:5000")
PRODUCT_URL = os.getenv("PRODUCT_SERVICE_URL", "http://product-service:5000")


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int]
    user_name: Mapped[str] = mapped_column(String(80))
    product_id: Mapped[int]
    product_name: Mapped[str] = mapped_column(String(80))
    quantity: Mapped[int]
    total: Mapped[int]

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


app = Flask(__name__)
metrics.register(app, "order-service")
init_db()


@app.get("/orders")
def list_orders():
    with Session() as s:
        return jsonify([o.to_dict() for o in s.scalars(select(Order).order_by(Order.id.desc()).limit(20))])


@app.post("/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    user_id, product_id, quantity = (data.get(k) for k in ("user_id", "product_id", "quantity"))
    if any(type(v) is not int or v < 1 for v in (user_id, product_id, quantity)):
        return jsonify(error="user_id, product_id and quantity must be positive whole numbers"), 400
    try:
        user = requests.get(f"{USER_URL}/users/{user_id}", timeout=5)
        if user.status_code == 404:
            return jsonify(error="user not found"), 404
        user.raise_for_status()
        reserved = requests.post(f"{PRODUCT_URL}/products/{product_id}/reserve",
                                 json={"quantity": quantity}, timeout=5)
        if reserved.status_code in (400, 404, 409):
            return jsonify(reserved.json()), reserved.status_code
        reserved.raise_for_status()
    except requests.RequestException:
        return jsonify(error="a dependent service is unavailable"), 503
    product = reserved.json()
    with Session() as s:
        order = Order(user_id=user_id, user_name=user.json()["name"], product_id=product_id,
                      product_name=product["name"], quantity=quantity,
                      total=product["price"] * quantity)
        s.add(order)
        s.commit()
        return jsonify(order.to_dict()), 201
