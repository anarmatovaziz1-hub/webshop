import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

os.environ.setdefault("DB_HOST", "localhost")
os.environ.setdefault("POSTGRES_DB", "shop_test")
os.environ.setdefault("POSTGRES_USER", "shop")
os.environ.setdefault("POSTGRES_PASSWORD", "shop")

from app import create_app, get_conn  # noqa: E402


@pytest.fixture(autouse=True)
def clean_db():
    conn = get_conn()
    with conn, conn.cursor() as cur:
        cur.execute(
            "DROP TABLE IF EXISTS order_items, orders, cart_items, products CASCADE"
        )
        cur.execute((ROOT / "app" / "init.sql").read_text(encoding="utf-8"))
        cur.execute("DELETE FROM products")  # тесттер өз деректерін жасайды
    conn.close()
    yield


@pytest.fixture
def client():
    return create_app().test_client()
