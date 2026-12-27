import sqlite3
from pathlib import Path

from flask import current_app, g

from .services.sample_data import seed_database


SCHEMA_PATH = Path(__file__).resolve().parents[2] / "database" / "schema.sql"


def get_db():
    if "db" not in g:
        database_path = Path(current_app.config["DATABASE_PATH"])
        database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(str(database_path))
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    connection = get_db()
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    product_count = connection.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    customer_count = connection.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    sale_count = connection.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    if product_count == 0 and customer_count == 0 and sale_count == 0:
        seed_database(connection)
    connection.commit()
