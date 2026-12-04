"""Интернет-дүкен API: каталог, себет, тапсырыс (СӨЖ №15, 4-нұсқа)."""
import logging
import os

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("webshop")


def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "shop"),
        user=os.getenv("POSTGRES_USER", "shop"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
        connect_timeout=3,
    )


def create_app():
    app = Flask(__name__)

    def query(sql, params=(), one=False):
        conn = get_conn()
        try:
            with conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                if cur.description is None:
                    return None
                return cur.fetchone() if one else cur.fetchall()
        finally:
            conn.close()

    @app.get("/health")
    def health():
        try:
            query("SELECT 1")
            return jsonify(status="ok", db="up"), 200
        except Exception as exc:  # noqa: BLE001
            log.error("health check failed: %s", exc)
            return jsonify(status="error", db="down"), 503

    @app.get("/products")
    def list_products():
        q = request.args.get("q", "").strip()
        if q:
            rows = query(
                "SELECT id, name, price::float8 AS price, stock FROM products "
                "WHERE name ILIKE %s ORDER BY id",
                (f"%{q}%",),
            )
        else:
            rows = query(
                "SELECT id, name, price::float8 AS price, stock FROM products ORDER BY id"
            )
        return jsonify(rows)

    @app.get("/products/<int:pid>")
    def get_product(pid):
        row = query(
            "SELECT id, name, price::float8 AS price, stock FROM products WHERE id=%s",
            (pid,),
            one=True,
        )
        if row is None:
            return jsonify(error="product not found"), 404
        return jsonify(row)

    @app.post("/products")
    def create_product():
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        try:
            price = float(data.get("price"))
            stock = int(data.get("stock", 0))
        except (TypeError, ValueError):
            return jsonify(error="price and stock must be numbers"), 400
        if not name or price <= 0 or stock < 0:
            return jsonify(error="invalid product data"), 400
        row = query(
            "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s) "
            "RETURNING id, name, price::float8 AS price, stock",
            (name, price, stock),
            one=True,
        )
        log.info("product created id=%s", row["id"])
        return jsonify(row), 201

    @app.post("/cart/<user>/items")
    def add_to_cart(user):
        data = request.get_json(silent=True) or {}
        try:
            pid = int(data.get("product_id"))
            qty = int(data.get("qty", 1))
        except (TypeError, ValueError):
            return jsonify(error="product_id and qty must be integers"), 400
        if qty <= 0:
            return jsonify(error="qty must be positive"), 400
        if query("SELECT 1 AS x FROM products WHERE id=%s", (pid,), one=True) is None:
            return jsonify(error="product not found"), 404
        query(
            "INSERT INTO cart_items (user_name, product_id, qty) VALUES (%s, %s, %s) "
            "ON CONFLICT (user_name, product_id) "
            "DO UPDATE SET qty = cart_items.qty + EXCLUDED.qty",
            (user, pid, qty),
        )
        return jsonify(status="added"), 201

    @app.get("/cart/<user>")
    def get_cart(user):
        rows = query(
            "SELECT p.id AS product_id, p.name, c.qty, p.price::float8 AS price, "
            "(p.price * c.qty)::float8 AS subtotal "
            "FROM cart_items c JOIN products p ON p.id = c.product_id "
            "WHERE c.user_name=%s ORDER BY p.id",
            (user,),
        )
        total = round(sum(r["subtotal"] for r in rows), 2)
        return jsonify(items=rows, total=total)

    @app.post("/orders")
    def create_order():
        data = request.get_json(silent=True) or {}
        user = str(data.get("user", "")).strip()
        if not user:
            return jsonify(error="user is required"), 400
        conn = get_conn()
        try:
            with conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    "SELECT p.id, p.name, p.price, p.stock, c.qty "
                    "FROM cart_items c JOIN products p ON p.id = c.product_id "
                    "WHERE c.user_name=%s ORDER BY p.id FOR UPDATE OF p",
                    (user,),
                )
                items = cur.fetchall()
                if not items:
                    return jsonify(error="cart is empty"), 400
                for it in items:
                    if it["stock"] < it["qty"]:
                        return (
                            jsonify(error="insufficient stock", product=it["name"]),
                            409,
                        )
                total = sum(it["price"] * it["qty"] for it in items)
                cur.execute(
                    "INSERT INTO orders (user_name, total) VALUES (%s, %s) RETURNING id",
                    (user, total),
                )
                oid = cur.fetchone()["id"]
                for it in items:
                    cur.execute(
                        "INSERT INTO order_items (order_id, product_id, qty, price) "
                        "VALUES (%s, %s, %s, %s)",
                        (oid, it["id"], it["qty"], it["price"]),
                    )
                    cur.execute(
                        "UPDATE products SET stock = stock - %s WHERE id=%s",
                        (it["qty"], it["id"]),
                    )
                cur.execute("DELETE FROM cart_items WHERE user_name=%s", (user,))
            log.info("order created id=%s user=%s total=%s", oid, user, total)
            return jsonify(order_id=oid, total=float(total), status="new"), 201
        finally:
            conn.close()

    @app.get("/orders/<int:oid>")
    def get_order(oid):
        order = query(
            "SELECT id, user_name, total::float8 AS total, status FROM orders WHERE id=%s",
            (oid,),
            one=True,
        )
        if order is None:
            return jsonify(error="order not found"), 404
        order["items"] = query(
            "SELECT product_id, qty, price::float8 AS price FROM order_items "
            "WHERE order_id=%s ORDER BY product_id",
            (oid,),
        )
        return jsonify(order)

    return app


app = create_app()
