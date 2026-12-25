"""Database engine and start-up initialisation with retries."""
import os
import time

from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

URL = os.getenv("DATABASE_URL", "sqlite://")
if URL == "sqlite://":
    engine = create_engine(URL, poolclass=StaticPool,
                           connect_args={"check_same_thread": False})
else:
    engine = create_engine(URL, pool_pre_ping=True, pool_size=5, max_overflow=5)
Session = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


def init_db(seed=None, attempts=30):
    """Create tables. Retries while the database starts or another replica is
    creating the same tables."""
    for attempt in range(attempts):
        try:
            Base.metadata.create_all(engine)
            if seed:
                seed()
            return
        except SQLAlchemyError:
            if attempt == attempts - 1:
                raise
            time.sleep(2)
