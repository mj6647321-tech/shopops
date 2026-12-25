from flask import Flask, jsonify, request
from sqlalchemy import String, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

import metrics
from db import Base, Session, init_db


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(120), unique=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}


app = Flask(__name__)
metrics.register(app, "user-service")
init_db()


@app.get("/users")
def list_users():
    with Session() as s:
        return jsonify([u.to_dict() for u in s.scalars(select(User).order_by(User.id.desc()).limit(50))])


@app.get("/users/<int:user_id>")
def get_user(user_id):
    with Session() as s:
        user = s.get(User, user_id)
        return jsonify(user.to_dict()) if user else (jsonify(error="user not found"), 404)


@app.post("/users")
def create_user():
    data = request.get_json(silent=True) or {}
    name, email = str(data.get("name", "")).strip(), str(data.get("email", "")).strip().lower()
    if not name or "@" not in email or len(name) > 80 or len(email) > 120:
        return jsonify(error="a name and a valid email are required"), 400
    with Session() as s:
        user = User(name=name, email=email)
        s.add(user)
        try:
            s.commit()
        except IntegrityError:
            return jsonify(error="email already registered"), 409
        return jsonify(user.to_dict()), 201
