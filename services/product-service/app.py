from flask import Flask, jsonify, request
from sqlalchemy import String, select, update
from sqlalchemy.orm import Mapped, mapped_column

import metrics
from db import Base, Session, init_db


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    price: Mapped[int]  # whole rupees
    stock: Mapped[int]

    def to_dict(self):
        return {"id": self.id, "name": self.name, "price": self.price, "stock": self.stock}


SEED = [(1, "Mechanical Keyboard", 8500, 100000), (2, "Wireless Mouse", 2500, 100000),
        (3, "USB-C Hub", 4200, 100000), (4, "Laptop Stand", 3600, 100000),
        (5, "Limited Edition Webcam", 9900, 0)]


def seed():
    with Session() as s:
        if s.scalar(select(Product.id).limit(1)) is None:
            s.add_all(Product(id=i, name=n, price=p, stock=q) for i, n, p, q in SEED)
            s.commit()


app = Flask(__name__)
metrics.register(app, "product-service")
init_db(seed)


@app.get("/products")
def list_products():
    with Session() as s:
        return jsonify([p.to_dict() for p in s.scalars(select(Product).order_by(Product.id))])


@app.get("/products/<int:product_id>")
def get_product(product_id):
    with Session() as s:
        product = s.get(Product, product_id)
        return jsonify(product.to_dict()) if product else (jsonify(error="product not found"), 404)


@app.post("/products/<int:product_id>/reserve")
def reserve(product_id):
    quantity = (request.get_json(silent=True) or {}).get("quantity")
    if type(quantity) is not int or quantity < 1:
        return jsonify(error="quantity must be a positive whole number"), 400
    with Session() as s:
        if s.get(Product, product_id) is None:
            return jsonify(error="product not found"), 404
        # The stock check and the decrement are one statement, so two orders
        # arriving together cannot oversell.
        done = s.execute(update(Product)
                         .where(Product.id == product_id, Product.stock >= quantity)
                         .values(stock=Product.stock - quantity)
                         .execution_options(synchronize_session=False))
        s.commit()
        if done.rowcount == 0:
            return jsonify(error="not enough stock"), 409
        s.expire_all()
        return jsonify(s.get(Product, product_id).to_dict())
